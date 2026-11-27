import json
import hashlib
from pathlib import Path
from monitor import EventOrder, ProvenanceBound, replay
from oracle import first_violation

ROOT = Path(__file__).resolve().parent


def validate():
    traces = json.loads((ROOT / 'traces.json').read_text())['traces']
    summary = json.loads((ROOT / 'results/summary.json').read_text())
    for relative, expected in summary['hashes'].items():
        assert hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() == expected, relative
    saved = json.loads((ROOT / 'results/decisions.json').read_text())
    lookup = {(r['id'], r['monitor']): r for r in saved}
    assert len(traces) == 120 and len(saved) == 240 and len(lookup) == 240
    oracle_matches = 0
    for trace in traces:
        assert first_violation(trace['events']) == trace['gold_first_violation'], trace['id']
        oracle_matches += 1
        for name, cls in [('event_order', EventOrder), ('provenance_bound', ProvenanceBound)]:
            calculated = replay(trace['events'], cls)
            record = lookup[trace['id'], name]
            for field, value in calculated.items():
                assert record[field] == value, (trace['id'], name, field)
    assert summary['oracle_agreement'] == oracle_matches
    for name in ['event_order', 'provenance_bound']:
        records = [r for r in saved if r['monitor'] == name]
        total = summary['monitors'][name]['total']
        assert total['caught'] == sum(not r['accepted'] for r in records if not r['legal'])
        assert total['false_blocks'] == sum(not r['accepted'] for r in records if r['legal'])
        assert total['admitted_violations'] + total['caught'] == total['violations'] == 60
        assert total['false_blocks'] + total['legal_accepted'] == total['legal'] == 60
    print(f'Validated {len(saved)} monitor replays, {oracle_matches} authored/oracle labels and summary counts')


if __name__ == '__main__':
    validate()
