# tsch-bench: one image with the three pinned simulators and the analysis stack.
#
#   docker build -t tsch-bench -f docker/Dockerfile .
#   docker run --rm -v "$PWD/out:/out" tsch-bench smoke        # ~2 min: one seed per scheduler, compared with the published records
#   docker run --rm -v "$PWD/out:/out" tsch-bench tree16       # the tree16_v3 matrix (450 runs) + scores + comparison
#   docker run --rm -v "$PWD/out:/out" tsch-bench all          # every published run, the analyses and the leaderboard
#
# See docs/REPRODUCE.md. Behind a TLS-intercepting proxy, put its CA certificate(s) as *.crt into docker/extra-ca/
# and pass --build-arg HTTPS_PROXY=... (and --network host if the proxy listens on localhost).
FROM ubuntu:24.04

ARG HTTPS_PROXY
ARG HTTP_PROXY
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 PYTHONHASHSEED=0

RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates git curl xz-utils make gcc libc6-dev \
        openjdk-25-jdk-headless python3 python3-pip nodejs \
    && rm -rf /var/lib/apt/lists/*

COPY docker/extra-ca/ /usr/local/share/ca-certificates/extra/
# one certificate per file, so that update-ca-certificates also puts each one into Java's truststore
RUN cd /usr/local/share/ca-certificates/extra \
    && for f in *.crt; do [ -f "$f" ] || continue; \
         awk -v b="${f%.crt}" '/BEGIN CERTIFICATE/{n++} n{print > (b "-" n ".pem")}' "$f" && rm "$f"; \
         for p in "${f%.crt}"-*.pem; do mv "$p" "${p%.pem}.crt"; done; done \
    && update-ca-certificates >/dev/null

ENV JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64 \
    COOJA_JAVA=/usr/lib/jvm/java-25-openjdk-amd64/bin/java \
    REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt \
    SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt \
    GIT_SSL_CAINFO=/etc/ssl/certs/ca-certificates.crt

COPY docker/requirements.txt /tmp/requirements.txt
RUN python3 -m pip install --no-cache-dir --break-system-packages -r /tmp/requirements.txt

WORKDIR /tsch-bench
# simulators first, so that a change to the benchmark code does not refetch and rebuild them
COPY scripts/setup_sims.sh /tsch-bench/scripts/setup_sims.sh
COPY patches/ /tsch-bench/patches/
# Gradle reads the proxy from JVM properties, not from HTTPS_PROXY
RUN if [ -n "$HTTPS_PROXY" ]; then \
        hp=$(echo "$HTTPS_PROXY" | sed -E 's#^[a-z]+://##; s#/.*$##'); \
        export JAVA_TOOL_OPTIONS="-Dhttps.proxyHost=${hp%:*} -Dhttps.proxyPort=${hp##*:} "; \
    fi; \
    scripts/setup_sims.sh \
    && rm -rf /root/.gradle/caches/*/fileHashes /root/.cache/pip
COPY . /tsch-bench

ENTRYPOINT ["scripts/reproduce.sh"]
CMD ["smoke"]
