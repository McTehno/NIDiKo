"""Oceni dogovorjeno časovno metriko iz zaključenega zagona Locust."""

import argparse
import json
import math
from pathlib import Path


def assess(run: Path) -> dict:
    """Preveri veljavnost zagona Locust in izračuna delež pravočasnih oddaj v stabilni fazi."""
    manifest = json.loads((run / 'manifest.json').read_text(encoding='utf-8'))
    summary = json.loads((run / 'summary.json').read_text(encoding='utf-8'))
    profile = manifest['profile']

    # Preverimo, da je bil zagon izveden z natanko dogovorjenim profilom presoje.
    expected_profile = (100, 1, 300, 1200, 400, 0.99)
    actual_profile = (
        profile['users'],
        profile['spawn_rate'],
        profile['warmup_seconds'],
        profile['steady_seconds'],
        profile['ordinary_ms'],
        profile['ordinary_fast_fraction'],
    )
    if actual_profile != expected_profile:
        raise ValueError(
            'Zagon mora uporabiti profil presoje (100 mest, spawn_rate 1, 5 min ogrevanja, 20 min stabilne faze, meja 400 ms / 99 %).'
        )

    # Preverimo celovitost zagona; manjkajoče pomožne skupine (npr. voice_cached) ne blokirajo ocene ordinary/evaluate.
    missing_groups = summary.get('missing_groups') or []
    if (
        not manifest['command_completed']
        or not summary['full_duration']
        or not summary['population_ok']
        or summary['fatal']
        or summary['truncated_events']
        or 'ordinary/evaluate' in missing_groups
    ):
        raise ValueError('Zagon nima popolnega in veljavnega zapisnika zahtevane obremenitve za ordinary/evaluate.')

    with (run / 'events.jsonl').open(encoding='utf-8') as stream:
        events = (json.loads(line) for line in stream)
        samples = [
            event
            for event in events
            if event['kind'] == 'request'
            and event['phase'] == 'steady'
            and event['group'] == 'ordinary/evaluate'
        ]

    if not samples or any(type(event['ok']) is not bool or not math.isfinite(event['ms']) or event['ms'] < 0 for event in samples):
        raise ValueError('V zapisniku ni veljavnih časov oddaje.')

    total = len(samples)
    timely = sum(event['ok'] and event['ms'] <= 400 for event in samples)
    return {
        'oddaje': total,
        'tehnicno_uspesne': sum(event['ok'] for event in samples),
        'uspesne_v_400_ms': timely,
        'delez_odstotkov': 100 * timely / total,
        'meja_odstotkov': 99,
        'opozorila_manjkajoce_skupine': [group for group in missing_groups if group != 'ordinary/evaluate'],
        'izpolnjeno': 100 * timely >= 99 * total,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path, help='Mapa zaključenega zagona Locust')
    result = assess(parser.parse_args().run)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    raise SystemExit(0 if result['izpolnjeno'] else 1)
