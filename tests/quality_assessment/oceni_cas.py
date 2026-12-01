"""Oceni dogovorjeno časovno metriko iz zaključenega zagona Locust."""

import argparse
import json
import math
from pathlib import Path


def assess(run: Path) -> dict:
    manifest = json.loads((run / 'manifest.json').read_text(encoding='utf-8'))
    summary = json.loads((run / 'summary.json').read_text(encoding='utf-8'))
    profile = manifest['profile']
    if (profile['users'], profile['steady_seconds'], profile['ordinary_ms'], profile['ordinary_fast_fraction']) != (100, 1200, 400, 0.99):
        raise ValueError('Zagon mora uporabiti profil presoje s 100 mesti in 20-minutno stabilno fazo.')
    if (not manifest['command_completed'] or not summary['full_duration'] or not summary['population_ok']
            or summary['fatal'] or summary['truncated_events'] or summary['missing_groups']):
        raise ValueError('Zagon nima popolnega in veljavnega zapisnika zahtevane obremenitve.')

    with (run / 'events.jsonl').open(encoding='utf-8') as stream:
        events = (json.loads(line) for line in stream)
        samples = [event for event in events if event['kind'] == 'request'
                   and event['phase'] == 'steady' and event['group'] == 'ordinary/evaluate']

    if not samples or any(type(event['ok']) is not bool or not math.isfinite(event['ms']) or event['ms'] < 0 for event in samples):
        raise ValueError('V zapisniku ni veljavnih časov oddaje.')
    total = len(samples)
    timely = sum(event['ok'] and event['ms'] <= 400 for event in samples)
    return {'oddaje': total, 'tehnicno_uspesne': sum(event['ok'] for event in samples),
            'uspesne_v_400_ms': timely, 'delez_odstotkov': 100 * timely / total,
            'meja_odstotkov': 99, 'izpolnjeno': 100 * timely >= 99 * total}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path, help='Mapa zaključenega zagona Locust')
    result = assess(parser.parse_args().run)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    raise SystemExit(0 if result['izpolnjeno'] else 1)
