from lib import *

library = step("load", lambda: __import__("tron_sdk_py.client", fromlist=["TronClient"]))
from tron_sdk_py import keys

raw = bytes.fromhex(KEY)
step("private_key_to_address", lambda: print(keys.private_key_to_address(raw)))
step("sign_message", lambda: keys.sign_message(raw, b"test"))
step("sign_message_hash", lambda: keys.sign_message_hash(raw, bytes(32)))


def sign():
    client = library.TronClient(raw, endpoint="node.test:50051", solidity_endpoint="node.test:50061")
    return client.sign(library.Transaction())


step("client signs a transaction", sign)
finish()
