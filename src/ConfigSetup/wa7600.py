from pathlib import Path

from ruamel.yaml import YAML

source = Path('./config/Scanned/Mirakurun')
merged = Path('./config/Scanned/MirakurunMerged')

yaml = YAML()
channels = yaml.load(source / 'channels.yml') or []
tuners = yaml.load(source / 'tuners.yml') or []

# 映らないチャンネルは Mirakurun がスキャンを繰り返すので、利用者が挙げたものを外す
excluded_path = Path('./config/WA7600/excluded-channels.yml')
excluded = set(yaml.load(excluded_path) or []) if excluded_path.is_file() else set()

# 地上波/衛星チューナーと取り合わないよう、WA-7600 のチャンネルは SKY として分ける
for channel in yaml.load(Path('./config/Scanned/WA7600/channels.yml')) or []:
    if channel['channel'] in excluded:
        continue
    channel['type'] = 'SKY'
    channels.append(channel)
tuners.append({
    'name': 'WA-7600',
    'types': ['SKY'],
    'command': 'curl -sfN http://host.docker.internal:47622/<channel>.ts',
    'isDisabled': False,
})

yaml.dump(channels, merged / 'channels.yml')
yaml.dump(tuners, merged / 'tuners.yml')

# KonomiTV が EDCB からチャンネルを拾えるよう、wa7600 が配信して分かったサービスを EDCB のチャンネルファイルに足す
# EDCB は ChSet4.txt (チューナー) に無いサービスを ChSet5.txt から捨てるので、両方に足す
# 地上波は既存のチューナーで受けるので足さない
services_path = Path('./config/Scanned/WA7600/services.yml')
if services_path.is_file():
    # BonDriver_LinuxMirakc は Mirakurun のチャンネルを並び順のまま種別ごとの空間に分ける
    types = list(dict.fromkeys(channel['type'] for channel in channels))
    positions = {
        channel['channel']: (types.index('SKY'), index)
        for index, channel in enumerate(channel for channel in channels if channel['type'] == 'SKY')
    }
    edcb = Path('./config/Scanned/EDCB')
    with (
        (edcb / 'BonDriver_LinuxMirakc_S(LinuxMirakc).ChSet4.txt').open('a', encoding='utf-8') as chset4,
        (edcb / 'ChSet5.txt').open('a', encoding='utf-8') as chset5,
    ):
        for service in yaml.load(services_path) or []:
            if service['type'] == 'GR' or service['channel'] in excluded:
                continue
            name = service['name']
            ids = (service['network_id'], service['transport_stream_id'], service['service_id'])
            # サービス種別 1 (テレビ)、ワンセグでない、視聴に使う、リモコン番号なし
            chset4.write('\t'.join(map(str, (name, name, 'WA-7600', *positions[service['channel']], *ids, 1, 0, 1, 0))) + '\r\n')
            # サービス種別 1 (テレビ)、ワンセグでない、EPG 取得の対象外、検索の対象
            chset5.write('\t'.join(map(str, (name, 'WA-7600', *ids, 1, 0, 0, 1))) + '\r\n')
