FROM php:8.4-cli
RUN apt-get update && apt-get install -y --no-install-recommends libgmp-dev && docker-php-ext-install -j2 gmp bcmath && rm -rf /var/lib/apt/lists/*
RUN echo 'curl.cainfo=/ca/mitmproxy-ca-cert.pem' > /usr/local/etc/php/conf.d/ca.ini && echo 'openssl.cafile=/ca/mitmproxy-ca-cert.pem' >> /usr/local/etc/php/conf.d/ca.ini
