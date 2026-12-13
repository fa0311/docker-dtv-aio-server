from pathlib import Path

from ruamel.yaml import YAML

source = Path('./config/Scanned/Mirakurun')
merged = Path('./config/Scanned/MirakurunMerged')

yaml = YAML()
channels = yaml.load(source / 'channels.yml') or []
tuners = yaml.load(source / 'tuners.yml') or []

# 地上波/衛星チューナーと取り合わないよう、WA-7600 のチャンネルは SKY として分ける
for channel in yaml.load(Path('./config/Scanned/WA7600/channels.yml')) or []:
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

# KonomiTV が EDCB の ChSet5.txt からチャンネルを拾えるよう、wa7600 が配信して分かったサービスを足す
# 地上波は既存のチューナーで受けるので足さない
services_path = Path('./config/Scanned/WA7600/services.yml')
if services_path.is_file():
    with Path('./config/Scanned/EDCB/ChSet5.txt').open('a', encoding='utf-8') as chset5:
        for service in yaml.load(services_path) or []:
            if service['type'] == 'GR':
                continue
            ids = (service['network_id'], service['transport_stream_id'], service['service_id'])
            # サービス種別 1 (テレビ)、ワンセグでない、EPG 取得の対象外、検索の対象
            chset5.write('\t'.join(map(str, (service['name'], 'WA-7600', *ids, 1, 0, 0, 1))) + '\r\n')
