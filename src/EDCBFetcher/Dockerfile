FROM ubuntu:26.04

# タイムゾーンの設定（対話を避けるため）
ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Tokyo

# 基本パッケージとPythonのインストール
RUN apt-get update && \
    apt-get install -y \
    ca-certificates \
    python3 \
    python3-venv \
    && rm -rf /var/lib/apt/lists/*

RUN python3 -m venv /opt/venv
ENV PATH=/opt/venv/bin:$PATH

# 作業ディレクトリの設定
WORKDIR /app/EDCBFetcher

# プロジェクトファイルのコピー
COPY EDCBFetcher/pyproject.toml ./

# アプリケーションコードのコピー
COPY EDCBFetcher/edcb_fetcher ./edcb_fetcher
COPY EDCBFetcher/README.md ./

# インストール
RUN pip install ./

WORKDIR /app

ENTRYPOINT ["python3", "-m", "edcb_fetcher"]
