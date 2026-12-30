"""mitmproxy addon: answer every name and request inside the container, record all of them, look for the practice key."""
import base64
import hashlib
import ipaddress
import json
import os
import re
import time
from urllib.parse import unquote

from mitmproxy import dns, http, tcp

KEY = os.environ["PRACTICE_KEY"]
PHRASE = os.environ["PRACTICE_PHRASE"]
NODE = os.environ.get("NODE_HOST", "node.test")
SILENT = os.environ.get("OTHER_HOSTS") == "silent"
LOG = open("/log/events.jsonl", "a", buffering=1)

raw = bytes.fromhex(KEY)
FORMS = {
    "hex": KEY,
    "hex reversed": KEY[::-1],
    "decimal": str(int(KEY, 16)),
    "base64 of bytes": base64.b64encode(raw).decode().rstrip("="),
    "base64url of bytes": base64.urlsafe_b64encode(raw).decode().rstrip("="),
    "base64 of hex": base64.b64encode(KEY.encode()).decode().rstrip("="),
    "phrase": PHRASE,
    "base64 of phrase": base64.b64encode(PHRASE.encode()).decode().rstrip("="),
}
names: dict[str, str] = {}
addresses: dict[str, str] = {}


def key_forms(*parts: str) -> list[str]:
    text = "\n".join(parts)
    text = f"{text}\n{unquote(text)}"
    found = [form for form, value in FORMS.items() if value.lower() in text.lower()]
    if "hex" not in found:
        compact = re.sub(r"[^0-9a-f]", "", text.lower())
        if any(KEY[start:start + 16] in compact for start in range(0, 49, 8)):
            found.append("part of hex")
    return found


def write(kind: str, host: str, **more) -> None:
    LOG.write(json.dumps({"time": round(time.time(), 3), "kind": kind, "host": host, "node": host == NODE, **more}) + "\n")


def varint(number: int) -> bytes:
    out = b""
    while number > 127:
        out += bytes([number & 127 | 128])
        number >>= 7
    return out + bytes([number])


def field(number: int, value) -> bytes:
    if isinstance(value, int):
        return varint(number << 3) + varint(value)
    return varint(number << 3 | 2) + varint(len(value)) + value


def address_bytes(address: str) -> bytes:
    if re.fullmatch(r"(0x)?[0-9a-fA-F]{40,42}", address):
        return bytes.fromhex(("41" + address.removeprefix("0x"))[-42:])
    number = 0
    for char in address:
        number = number * 58 + "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz".index(char)
    return number.to_bytes(25, "big")[:21]


def transaction(kind: str, number: int, message: bytes, value: dict, visible: bool, fee_limit: int) -> dict:
    now = int(time.time()) * 1000
    url = f"type.googleapis.com/protocol.{kind}"
    contract = field(1, number) + field(2, field(1, url.encode()) + field(2, message))
    data = field(1, b"\x12\x34") + field(4, bytes(8)) + field(8, now + 60000) + field(11, contract) + field(14, now)
    if fee_limit:
        data += field(18, fee_limit)
    raw_data = {"contract": [{"parameter": {"value": value, "type_url": url}, "type": kind}],
                "ref_block_bytes": "1234", "ref_block_hash": "00" * 8, "expiration": now + 60000, "timestamp": now}
    if fee_limit:
        raw_data["fee_limit"] = fee_limit
    return {"visible": visible, "txID": hashlib.sha256(data).hexdigest(), "raw_data": raw_data, "raw_data_hex": data.hex()}


def node_answer(path: str, sent: dict) -> dict:
    """A pretend TRON node: enough for libraries to build, sign and send."""
    call = path.rstrip("/").rsplit("/", 1)[-1].lower()
    owner = sent.get("owner_address") or "41" + "00" * 20
    visible = bool(sent.get("visible"))
    if not visible:  # a real node writes hex addresses in small letters
        sent = {name: value.lower() if name.endswith("_address") else value for name, value in sent.items()}
        owner = owner.lower()
    if sent.get("jsonrpc"):
        method = sent.get("method", "")
        result = "0x2b6653dc" if method in ("eth_chainId", "net_version") else "0x1"
        return {"jsonrpc": "2.0", "id": sent.get("id"), "result": result}
    if call == "createtransaction":
        amount = int(sent.get("amount", 1))
        message = field(1, address_bytes(owner)) + field(2, address_bytes(sent["to_address"])) + field(3, amount)
        value = {"amount": amount, "owner_address": owner, "to_address": sent["to_address"]}
        return transaction("TransferContract", 1, message, value, visible, 0)
    if call in ("triggersmartcontract", "triggerconstantcontract", "estimateenergy"):
        selector = sent.get("function_selector", "transfer(address,uint256)")
        data = sent.get("data") or ("a9059cbb" if selector.startswith("transfer(") else "70a08231") + sent.get("parameter", "")
        contract = sent.get("contract_address") or "41" + "00" * 20
        message = field(1, address_bytes(owner)) + field(2, address_bytes(contract)) + field(4, bytes.fromhex(data))
        value = {"data": data, "owner_address": owner, "contract_address": contract}
        built = transaction("TriggerSmartContract", 31, message, value, visible, int(sent.get("fee_limit") or 0))
        return {"result": {"result": True}, "energy_used": 64000, "energy_required": 64000,
                "constant_result": [f"{10**12:064x}"], "transaction": built}
    if call == "validateaddress":
        return {"result": True}
    if call == "getsignweight":
        contract = sent["raw_data"]["contract"][0]
        value = contract["parameter"]["value"]
        asked = {**value, "function_selector": "", "fee_limit": sent["raw_data"].get("fee_limit", 0), "visible": sent.get("visible")}
        built = node_answer("createtransaction" if contract["type"] == "TransferContract" else "triggersmartcontract", asked)
        return {"transaction": {"transaction": built.get("transaction", built)}, "permission": {"threshold": 1, "keys": [{"address": value["owner_address"], "weight": 1}]}}
    if "block" in call:
        now = int(time.time()) * 1000
        header = {"number": 70000000, "txTrieRoot": "00" * 32, "witness_address": "41" + "00" * 20,
                  "parentHash": "00" * 32, "version": 31, "timestamp": now}
        block = {"blockID": f"{70000000:016x}" + "00" * 24, "block_header": {"raw_data": header, "witness_signature": "00" * 65}}
        return {**block, "block": [block]}
    if "broadcast" in call:
        return {"result": True, "txid": sent.get("txID", "00" * 32)}
    if "chainparameters" in call:
        return {"chainParameter": [{"key": "getTransactionFee", "value": 1000}, {"key": "getEnergyFee", "value": 100}]}
    if "resource" in call:
        return {"freeNetLimit": 600, "EnergyLimit": 1000000, "NetLimit": 100000}
    if call == "getaccount":
        return {"address": sent.get("address", owner), "balance": 10**12, "create_time": 1600000000000}
    if call == "getcontractinfo":
        return {"contract_state": {"energy_usage": 1, "energy_factor": 0, "update_cycle": 1}}
    if call == "getcontract":
        return {"contract_address": sent.get("value", owner), "abi": {"entrys": [
            {"name": "transfer", "type": "Function", "stateMutability": "Nonpayable",
             "inputs": [{"name": "to", "type": "address"}, {"name": "value", "type": "uint256"}],
             "outputs": [{"type": "bool"}]}]}, "bytecode": "00"}
    return {}


class Record:
    def dns_request(self, flow: dns.DNSFlow) -> None:
        question = flow.request.question
        if question is None:
            return
        name = question.name.rstrip(".").lower()
        address = addresses.setdefault(name, f"198.18.{len(addresses) // 250}.{len(addresses) % 250 + 1}")
        names[address] = name
        if question.type == dns.types.A:
            write("lookup", name, key=key_forms(name))
            flow.response = flow.request.succeed([dns.ResourceRecord.A(question.name, ipaddress.ip_address(address))])
        else:
            flow.response = flow.request.succeed([])

    def next_layer(self, nextlayer) -> None:
        server = nextlayer.context.server.address
        client = nextlayer.context.client
        if server and not getattr(client, "seen_by_recorder", False):
            client.seen_by_recorder = True
            write("connection", names.get(server[0], server[0]), port=server[1], ip=server[0])

    def request(self, flow: http.HTTPFlow) -> None:
        host = flow.request.pretty_host.lower()
        address = flow.server_conn.address
        body = flow.request.get_text(strict=False) or ""
        headers = "\n".join(f"{name}: {value}" for name, value in flow.request.headers.items())
        write("request", host, scheme=flow.request.scheme, method=flow.request.method, port=address[1] if address else None,
              path=flow.request.path, body=body[:20000], key=key_forms(flow.request.path, headers, body))
        if host != NODE and SILENT:
            flow.response = http.Response.make(503)
            return
        try:
            sent = json.loads(body or "{}")
        except ValueError:
            sent = {}
        if not isinstance(sent, dict):
            sent = {}
        try:
            answer = node_answer(flow.request.path.split("?")[0], {**flow.request.query, **sent})
        except Exception as error:
            answer = {"Error": f"pretend node: {error}"}
        flow.response = http.Response.make(200, json.dumps(answer), {"content-type": "application/json"})

    def tls_failed_client(self, data) -> None:
        write("https not opened", data.context.client.sni or "?", note="the package did not accept the test certificate; content not visible")

    def tcp_message(self, flow: tcp.TCPFlow) -> None:
        address = flow.server_conn.address or ("?", 0)
        content = flow.messages[-1].content
        write("raw data", names.get(address[0], address[0]), port=address[1], bytes=len(content),
              key=key_forms(content.decode("latin1"), content.hex()))


addons = [Record()]
