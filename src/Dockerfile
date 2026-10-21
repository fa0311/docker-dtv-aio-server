FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Tokyo

# 基本パッケージとPythonのインストール
RUN apt-get update && \
    apt-get install -y \
    wget \
    curl \
    ca-certificates \
    python3 \
    python3-venv \
    && rm -rf /var/lib/apt/lists/*

# 仮想環境とpoetryのインストール
RUN python3 -m venv /opt/venv
ENV PATH=/opt/venv/bin:$PATH
RUN pip install poetry==2.5.1

# recisdbのインストール（x86_64版）
RUN wget https://github.com/kazuki0824/recisdb-rs/releases/download/1.3.0/recisdb_1.3.0-1_amd64.deb && \
    apt-get update && \
    apt-get install -y ./recisdb_1.3.0-1_amd64.deb && \
    rm recisdb_1.3.0-1_amd64.deb && \
    rm -rf /var/lib/apt/lists/*

# 作業ディレクトリの設定
WORKDIR /app/ISDBScanner

# poetryの設定（仮想環境を作成しない）
ENV POETRY_VIRTUALENVS_CREATE=false

# プロジェクトファイルのコピー
COPY ISDBScanner/ISDBScanner/pyproject.toml ISDBScanner/ISDBScanner/poetry.lock ISDBScanner/ISDBScanner/poetry.toml ./

# 依存関係のインストール
RUN poetry install --no-root --only main

# アプリケーションコードのコピー
COPY ISDBScanner/ISDBScanner/isdb_scanner ./isdb_scanner
COPY ISDBScanner/ISDBScanner/Readme.md ISDBScanner/ISDBScanner/License.txt ./

# poetryでプロジェクトをインストール
RUN poetry build
RUN pip install dist/*.whl

# 作業ディレクトリの設定
WORKDIR /app

# コピー
COPY ConfigSetup ./ConfigSetup
COPY Amatsukaze/Amatsukaze ./Amatsukaze
COPY ConfigSetup/main.py ./main.py

ENTRYPOINT ["/bin/bash", "/app/ConfigSetup/entrypoint.sh"]
