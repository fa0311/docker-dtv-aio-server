ARG ARCH=
FROM ${ARCH}node:26.14.0-bookworm AS build
WORKDIR /app
ENV DOCKER=YES NODE_ENV=production
ADD ./Mirakurun .
RUN apt-get update && \
    apt-get upgrade -y && \
    apt-get install -y --no-install-recommends build-essential && \
    npm ci --include=dev && \
    npm run build && \
    npm ci --omit=dev

FROM ${ARCH}node:26.14.0-bookworm-slim
WORKDIR /app
RUN apt-get update && \
    apt-get upgrade -y && \
    apt-get install -y --no-install-recommends \
    ca-certificates \
    make \
    gcc \
    g++ \
    pkg-config \
    pcscd \
    libpcsclite-dev \
    libccid \
    libdvbv5-dev \
    pcsc-tools \
    dvb-tools \
    curl \
    && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*
COPY --from=build /app /app

RUN curl -fsSLO https://github.com/kazuki0824/recisdb-rs/releases/download/1.3.2/recisdb_1.3.2-1_amd64.deb && \
    curl -fsSL -o libcobaltcas.deb https://raw.githubusercontent.com/CobaltCas/CobaltCas/master/dist/libcobaltcas_1.0.0_amd64.deb && \
    apt-get update && \
    apt-get install -y --no-install-recommends ./recisdb_1.3.2-1_amd64.deb ./libcobaltcas.deb && \
    rm ./recisdb_1.3.2-1_amd64.deb ./libcobaltcas.deb && \
    rm -rf /var/lib/apt/lists/*

CMD ["./docker/container-init.sh"]
EXPOSE 40772 9229
