from pathlib import Path
import json,csv,re
p=Path('docs')
data=json.loads(Path('data.json').read_text(encoding='utf8'))
assert len(data['records'])==227 and len(data['citations'])==389
assert len(data['tables'])==43
for t in data['tables']:
 assert len(t['rows'])>1 and len(set(map(len,t['rows'])))==1,t['title']
records=list(csv.DictReader((p/'studies.csv').open(encoding='utf-8-sig')))
assert sum(int(r['citation_groups'])>0 for r in records)==43
edges=list(csv.DictReader((p/'edges.csv').open()))
assert len(edges)==131 and sum(int(r['degree']) for r in records)==2*len(edges)
pages=json.loads((p/'search.js').read_text(encoding='utf8')[12:])
assert len(pages)==547
seen=set();todo=['index.html']
while todo:
 f=todo.pop()
 if f in seen:continue
 seen.add(f)
 src=(p/f).read_text(encoding='utf8')
 assert r'\citep' not in src
 for link in re.findall(r'(?:href|src)="([^"]+)"',src):
  if link.startswith(('https://','#')):continue
  name=link.split('?')[0]
  assert (p/name).is_file(),(f,name)
  if name.endswith('.html'):todo.append(name)
assert all(u+'.html' in seen for u in pages),[u for u in pages if u+'.html' not in seen]
print(len(seen),'reachable pages. All local links and corpus checks passed.')
