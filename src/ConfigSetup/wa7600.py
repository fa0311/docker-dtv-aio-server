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
