set -eu
interfaces=$(ip -o link show up | awk -F': ' '{print $2}' | cut -d@ -f1 | sort | tr '\n' ' ')
[ "$interfaces" = "lo " ] || { echo "refusing to start: this container has a network: $interfaces" >&2; exit 1; }
ip route add local 0.0.0.0/0 dev lo
iptables -t nat -A OUTPUT -p tcp -m owner ! --uid-owner 1000 -j REDIRECT --to-ports 8080
iptables -t nat -A OUTPUT -p udp --dport 53 -j REDIRECT --to-ports 8053
iptables -t nat -A OUTPUT -p udp -m comment --comment other-udp
iptables -t nat -A POSTROUTING -p udp --dport 8053 -j SNAT --to-source 127.0.0.1
mkdir -p /ca /log && chown 1000:1000 /ca /log
exec gosu 1000:1000 mitmdump --quiet --set confdir=/ca --set connection_strategy=lazy \
  --mode transparent@8080 --mode dns@8053 --scripts /recorder/addon.py
