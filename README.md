# Docker DTV AIO Server (WIP)

Docker を使用した日本のデジタルテレビ放送受信・録画・ストリーミングのオールインワンソリューションです。

## 概要

このプロジェクトは、複数の DTV 関連ソフトウェアを Docker コンテナで統合し、簡単にセットアップ・管理できる環境を提供します。

## 設計思想

- `docker compose` で全て完結するセキュアで簡単なセットアップを目指します。
- 宣言的に環境構築を行い、手続き的に設定変更を行えます。
- コンテナ間のネットワーク分離を行い、セキュリティを強化します。
- 特権モードを使用せずに、必要なデバイスとリソースのみをコンテナに提供します。
- ホストマシンへのリソースの露出を最小限に抑えます。

## セットアップ

### 1. 前提条件

- Docker と Docker Compose がインストールされていることを確認してください。
- NVidia GPU を使用する場合、NVIDIA Container Toolkit がインストールされていることを確認してください。
- Intel GPU を使用する場合、Intel GPU ドライバがホストにインストールされていることを確認してください。
- TV チューナーがホストマシンに接続されていることを確認してください。
- TV チューナーに対応するドライバがホストマシンにインストールされていることを確認してください。
- カードリーダーがホストマシンに接続されていることを確認してください。

### 2. セットアップ

```bash
git clone --recursive https://github.com/fa0311/docker-dtv-aio-server.git
cd docker-dtv-aio-server
docker compose build && docker compose up -d --wait && docker compose rm -f
sudo chown -R $UID:$GID .
```

初回起動はビルドに 10 分、チャンネルスキャンに 5 分、EPG 取得に 40 分程度かかります。

#### アクセス方法

起動後、以下の URL でアクセスできます。

ホストマシンの IP アドレスが `192.168.1.1` の場合の例を示します。

- **KonomiTV**: `https://192-168-1-1.local.konomi.tv:7000/`
- **Mirakurun**: `http://192.168.1.1:40772`
- **EDCB Material WebUI**: `http://192.168.1.1:5510`
- **Amatsukaze**: `http://192.168.1.1:32768`
- **Web Server**: `http://192.168.1.1:8080`
- **NFS**: `192.168.1.1` `nfsvers=4`
- **SMB**: `\\192.168.1.1\shares` `admin:password`

### 3. 設定のカスタマイズ

あなたがもし以下に該当する場合は、`src/*` を編集します。該当しない場合は `config/*` を編集します。

- カスタマイズした設定を GitHub などで再共有したい場合
- 宣言的に環境を構築したい場合

`src/*` には `config/*` のデフォルト設定が含まれています。`config/*` は初回起動時に `src/*` からコピーされます。
`config/.done` ファイルが存在しない場合に、`config/*` が `src/*` からコピーされます。
一般的に、`src/*` の編集は高度なユーザー向けです。

#### DTCP-IP 対応 STB (HUMAX WA-7600) をチューナーにする

WA-7600 の DTCP-IP 配信を Mirakurun のチューナーとして登録できます。
Mirakurun が STB と同じ L2 にいる必要があるため、`wa7600` コンテナは host ネットワークで動きます。

1. DTCP-IP の証明書ペアを `config/WA7600/credentials.env` に置きます (`config/` は git 管理外です)。

```dotenv
PYDTCPIP_CERTIFICATE=<証明書の hex>
PYDTCPIP_PRIVATE_KEY=<秘密鍵の hex>
```

2. STB の IP が `192.168.0.96` でない場合は `WA7600_HOST` を設定します。

3. `docker compose up -d --build`

起動時に `wa7600-scan` が STB のチャンネルを `channels.yml` に足し、`wa7600` が復号した TS を配信します。Mirakurun はそれをチューナーコマンド経由で受け取ります。
地上波/衛星チューナーと取り合わないよう、STB のチャンネルは Mirakurun 上では種別 `SKY` として登録されます。

KonomiTV (EDCB バックエンド) に BS / CATV のチャンネルを出すため、`wa7600` は配信して分かったサービスを `config/Scanned/WA7600/services.yml` に残し、次の `docker compose up -d` で EDCB の `ChSet5.txt` と衛星用 BonDriver の `ChSet4.txt` に足します。Mirakurun のサービススキャンが一巡してから、もう一度 `docker compose up -d` と `docker compose restart edcb` を実行してください。視聴は Mirakurun 経由 (`always_receive_tv_from_mirakurun: true`) で、EDCB からの録画はできません。

STB は番組表を配信しないので、`wa7600-epg` が J:COM の番組表サイトから BS / CATV の 8 日分を 6 時間おきに取り、EDCB の `EpgData` に書いて読み直させます。

映らないチャンネルは Mirakurun がスキャンを繰り返すので、`config/WA7600/excluded-channels.yml` に HCHANNEL の ID のリストを書くと外せます。

制限があります。

- STB は 2 本まで同時に張れますが、繰り返すと不安定です。既定は 1 本 (`WA7600_TUNERS`) です。切断後しばらく次の配信を受け付けないため、`WA7600_COOLDOWN`（既定 20 秒）で間隔を空けています
- Mirakurun のサービススキャンのタイムアウトは 20 秒では足りないので、フォーク側で 90 秒に延ばしています
- 番組表は番組名・番組記述・ジャンルだけです。J:COM の番組表サイトに無いサブチャンネルと、STB 経由の地上波には付きません

詳細は [wa7600-dtcp](https://github.com/fa0311/wa7600-dtcp) を参照してください。

#### NVidia GPU を使用する場合

デフォルトでは Intel GPU 用の設定になっています。NVidia GPU を使用する場合、`docker-compose.yml` を 2 箇所修正してください。

```diff yaml
- devices:
-   - /dev/dri/:/dev/dri/
+  deploy:
+    resources:
+      reservations:
+        devices:
+          - driver: nvidia
+            count: all
+            capabilities: [compute, utility, video]
```

`src/ConfigSetup/KonomiTV/config.yaml` を開き、`encoder` の値を `NVEncC` に変更してください。

```diff
- encoder: "QSVEncC"
+ encoder: "NVEncC"
```

#### セキュリティを強化する

デフォルトでは、一部のコンテナが特権モードで起動します。セキュリティを強化したい場合、`docker-compose.yml` を 3 箇所修正してください。
お使いのチューナーやカードリーダーに応じて、必要なデバイスのみをマッピングしてください。

```diff yaml
- privileged: true
+ devices:
+   - /dev/bus:/dev/bus
+   - /dev/px4video0:/dev/px4video0
+   - /dev/px4video1:/dev/px4video1
+   - /dev/px4video2:/dev/px4video2
+   - /dev/px4video3:/dev/px4video3
```

## チートシート

- 停止: `docker compose down`
- 起動: `docker compose up -d --wait`
- 再起動: `docker compose restart`
- ログ確認: `docker compose logs -f`
- 状態確認: `docker compose ps`
- 滅びの呪文: `docker compose down --rmi all --volumes --remove-orphans && git clean -xdf`
- 未使用データ一括削除: `docker system prune`
- 再スキャン: `rm config/Scanned/.done && rm config/.done`
- 設定リセット: `rm config/.done`

### 謝辞

このプロジェクトは他にも以下のプロジェクトを参考にしています：

- [nunawa/docker-dtv-server](https://github.com/nunawa/docker-dtv-server) - [LICENSE](https://github.com/nunawa/docker-dtv-server/blob/main/LICENSE)
- [tsukumijima/EDCB-Wine](https://github.com/tsukumijima/EDCB-Wine) - [LICENSE](https://github.com/tsukumijima/EDCB-Wine/blob/master/License.txt)
