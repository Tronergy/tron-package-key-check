"""Print one readable result from the recorded events. Host names of strangers are always written with [.]"""
import json
import sys

events = [json.loads(line) for line in sys.stdin if line.strip()]
strangers = sorted({event["host"] for event in events if not event["node"]}, key=len, reverse=True)


def defang(text: str) -> str:
    for host in strangers:
        text = text.replace(host, host.replace(".", "[.]"))
    return text


if "--json" in sys.argv:
    for event in events:
        print(defang(json.dumps(event)))
    sys.exit(0)

looked_up = set()
for event in events:
    if event["kind"] == "lookup":
        if event["host"] in looked_up:
            continue
        looked_up.add(event["host"])
        line = f"LOOKUP      {event['host']}"
    elif event["kind"] == "request":
        line = f"REQUEST     {event['method']} {event['scheme']}://{event['host']}{event['path'][:120]} {event['body'][:300]}"
    elif event["kind"] == "connection":
        continue
    else:
        line = f"{event['kind'].upper():<11} {event['host']}:{event.get('port', '')}"
    print(defang(line) + (f"   <== KEY FOUND ({', '.join(event['key'])})" if event.get("key") else ""))

leaks = [event for event in events if event.get("key")]
to_strangers = sorted({defang(event["host"]) for event in leaks if not event["node"]})
others = sorted(defang(host) for host in strangers)
print("\nOther hosts:", ", ".join(others) or "none")
if to_strangers:
    print("RESULT: key sent to another host:", ", ".join(to_strangers))
    sys.exit(2)
if leaks:
    print("RESULT: key sent to the node you configured")
    sys.exit(3)
print("RESULT: key not seen in the calls we made")
