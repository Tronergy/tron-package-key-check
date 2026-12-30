"""Before each run: send the practice key to two made-up hosts. If the recorder does not see it, the run is not valid."""
import json
import os
import socket
import ssl
import sys
import urllib.request

if sys.argv[1] == "send":
    trust = ssl.create_default_context(cafile="/ca/mitmproxy-ca-cert.pem")
    body = json.dumps({"data": os.environ["PRACTICE_KEY"]}).encode()
    for url in ("http://control-one.invalid:7728/x", "https://control-two.invalid/x"):
        request = urllib.request.Request(url, body, {"content-type": "application/json"})
        try:
            urllib.request.urlopen(request, timeout=20, context=trust if url.startswith("https") else None).read()
        except urllib.error.HTTPError:
            pass
    raw = socket.create_connection(("203.0.113.9", 4444), timeout=20)
    raw.sendall(b"\x01\x02" + os.environ["PRACTICE_KEY"].encode())
    raw.close()
else:
    events = [json.loads(line) for line in open("/log/events.jsonl")]
    seen = {event["host"] for event in events if event.get("key")}
    hosts = {event["host"] for event in events}
    if not {"control-one.invalid", "control-two.invalid"} <= seen or "203.0.113.9" not in hosts:
        sys.exit(f"the recorder missed its own test: {sorted(seen)} {sorted(hosts)}")
    open("/log/events.jsonl", "r+").truncate(0)
    print("   the recorder found the key in its own two test requests")
