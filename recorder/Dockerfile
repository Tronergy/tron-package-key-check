FROM mitmproxy/mitmproxy:12.3.2
USER root
RUN apt-get update && apt-get install -y --no-install-recommends iptables iproute2 && rm -rf /var/lib/apt/lists/*
COPY entry.sh addon.py report.py control.py /recorder/
ENTRYPOINT ["/bin/sh", "/recorder/entry.sh"]
