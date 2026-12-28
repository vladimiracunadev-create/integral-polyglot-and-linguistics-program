import json
from pathlib import Path
r=Path(__file__).resolve().parents[1]
blocks=json.loads((r/'catalog/blocks.json').read_text())
rows=json.loads((r/'catalog/curriculum.json').read_text())
ids=[x['id'] for x in rows]; assert len(ids)==len(set(ids))
for b in blocks:
 rr=[x for x in rows if x['block']==b['id']]
 assert len(rr)==b['count']
 assert [x['number'] for x in rr]==list(range(1,len(rr)+1))
 for x in rr: assert (r/'curriculum'/x['track']/x['block']/f"{x['number']:03}.md").is_file()
assert sum(b['count'] for b in blocks)==len(rows)
print(f'{len(blocks)} bloques, {len(rows)} fichas: estructura válida')
