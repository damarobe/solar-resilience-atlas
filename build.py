from pathlib import Path
import json,re,html,unicodedata,itertools,collections,math,csv
out=Path('docs');out.mkdir(exist_ok=True)
D=json.loads(Path('data.json').read_text(encoding='utf8'))
B,T,S,C,M=[D[x] for x in ('records','tables','sections','citations','topics')]
E=html.escape
def slug(x):return re.sub('[^a-z0-9]+','-',unicodedata.normalize('NFKD',x).encode('ascii','ignore').decode().lower()).strip('-')
def a(url,title,cls=''):return f'<a class="{cls}" href="{url}.html">{E(title)}</a>'
def st(k):return 'study-'+slug(k)
def tp(m):return 'topic-'+slug(m['name'])
def tb(i):return 'table-'+str(i+1)
def sec(i):return 'section-'+str(i+1)
def cite(k):return a(st(k),k,'chip')
def link(x):return re.sub(r'\\citep{([^}]+)}',lambda z:' '.join(cite(k.strip()) for k in z[1].split(',')),E(x))
def cites(x):return set(k.strip() for z in re.findall(r'\\citep{([^}]+)}',x) for k in z.split(','))
def chips(ms):return ''.join(a(tp(m),m['name'],'chip') for m in ms)
def h(x):return '<h2>'+E(x)+'</h2>'
def p(x):return '<p>'+x+'</p>'
def box(x):return '<div class="box">'+x+'</div>'
def tiles(items):return '<div class="grid">'+''.join(f'<a class="tile" href="{u}.html"><small>{E(l)} ↗</small><strong>{E(t)}</strong>{d}</a>' for u,l,t,d in items)+'</div>'
def flow(xs):return '<div class="flow">'+''.join(f'<div><small>{i:02}</small>{E(x)}</div>' for i,x in enumerate(xs,1))+'</div>'
def table(rows):return '<div class="scroll"><table>'+''.join('<tr>'+''.join(f'<{tag}>{v}</{tag}>' for v in r)+ '</tr>' for i,r in enumerate(rows) for tag in ['td' if i else 'th'])+'</table></div>'
def filterbar(label,extra=''):return f'<div class="controls"><input type="search" id="filter" placeholder="{label}" aria-label="{label}">{extra}<span id="count"></span></div>'
nav=dict(index='Overview',studies='Studies',network='Network',compare='Compare',taxonomy='Taxonomy',review='Review',glossary='Glossary',about='Sources')
index={}
def page(url,active,kind,title,body,subtitle='',extra=''):
 assert url not in index,url
 index[url]=[title,kind,extra]
 links=''.join(a(u,t,'on' if active==u else '') for u,t in nav.items())
 head='' if url=='index' else f'<div class="intro"><small>{a(active,nav[active])}　 /　 {E(kind)}</small><h1>{E(title)}</h1><p>{E(subtitle)}</p></div>'
 (out/(url+'.html')).write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)} · Solar Resilience Atlas</title><link rel="stylesheet" href="style.css"><link rel="icon" href="sun.svg"><header><div class="wrap bar"><a href="index.html" class="brand"><img src="sun.svg" width="32" height="32" alt="">Solar Atlas</a><nav>{links}</nav><button id="find">Search　/</button></div></header><main class="wrap">{head}{body}</main><footer><div class="wrap">Solar Resilience Atlas　 /　 Review companion　 ·　 {a('about','Data & limitations')}　 ·　 <a href="#">Back to top ↑</a></div></footer><dialog><form method="dialog"><button>Close ×</button></form><input type="search" id="query" placeholder="Search pages, authors, DOI or keywords" aria-label="Search atlas"><div id="results"></div></dialog><script src="search.js"></script><script src="app.js"></script></html>''',encoding='utf8')
K=sorted({k for _,_,g in C for k in g} & B.keys())
missing=sorted({k for _,_,g in C for k in g}-B.keys())
pairs=collections.Counter(tuple(sorted(z)) for _,_,g in C for z in itertools.combinations(dict.fromkeys(k for k in g if k in K),2))
def peers(k):return sorted([(w,y if k==x else x) for (x,y),w in pairs.items() if k in (x,y)],reverse=True)
def nrefs(k):return sum(k in g for _,_,g in C)
def record(k):
 d=B[k]
 return f'''<a class="record item" data-type="{'Cited' if k in K else 'Additional'}" data-year="{d['year']}" href="{st(k)}.html"><small>{d['year']} · {k}</small><div><b>{E(d['title'])}</b><br>{E(d['journal'])}<span hidden>{E(d['author'])} {E(d.get('doi',''))}</span></div><small>{'Cited' if k in K else 'Additional'} ↗</small></a>'''
def records(ks):return ''.join(record(k) for k in sorted(ks,key=lambda k:(k not in K,-int(B[k]['year']),k)))
def select(id,options):return f'<select id="{id}" aria-label="{id}">'+''.join('<option>'+x+'</option>' for x in options)+'</select>'
years=sorted(set(d['year'] for d in B.values()))
page('studies','studies','Bibliography','Study library',filterbar('Title, journal, author or DOI',select('type',['All records','Cited','Additional'])+select('year',['All years']+years))+records(B),'43 cited articles and 184 additional records from the supplied bibliography. Select a title for its evidence links and citation.')
groups=list(dict.fromkeys(m['group'] for m in M))
tasks=['Trace a hazard','Choose a configuration','Localize weather','Estimate impact','Assess reliability','Plan interventions','Protect modules','Maintain assets','Check readiness','Select indicators','Explore uncertainty','Detect faults','Control output','Model hazard impacts']
groups=list(dict.fromkeys(m['group'] for m in M))
print(groups)
def info(m):
 if m['desc']:return m['desc']
 i,j=m['rows'][0]
 return re.sub(r'\\citep{.*?}','',T[i]['rows'][j][1]).strip()
def groupblock(g):
 return '<section class="block">'+h(tasks[groups.index(g)]+' · '+g)+'<div class="grid">'+''.join(f'<a class="tile item" href="{tp(m)}.html"><strong>{E(m["name"])} ↗</strong>{E(info(m))}</a>' for m in M if m['group']==g)+'</div></section>'
page('taxonomy','taxonomy','Task index','Tasks, models & architectures',filterbar('Filter topics')+''.join(groupblock(g) for g in groups),'Follow a decision from climate inputs to service continuity. Each entry connects to its evidence and related tools.')
for i,t in enumerate(T):
 rows=[]
 for j,r in enumerate(t['rows']):
  m=next((m for m in M if [i,j] in m['rows']),None)
  rows.append([a(tp(m),r[0]) if m else link(r[0])]+list(map(link,r[1:])))
 page(tb(i),'review',f'Table {i+1:02}',t['title'],p(a(sec(t['section']),S[t['section']]['title']))+table(rows)+p(a(tb((i+1)%len(T)),'Next table →')),extra=' '.join(r[0] for r in t['rows']))
for i,s in enumerate(S):
 body=''.join(p(link(x)) for x in s['paras'])
 sub=[]
 for j in range(i+1,len(S)):
  if S[j]['level']<=s['level']:break
  if S[j]['level']==s['level']+1:sub.append(j)
 body+=tiles([(tb(j),'Table '+str(j+1),t['title'],'') for j,t in enumerate(T) if t['section']==i]+[(sec(j),'Read section',S[j]['title'],'') for j in sub])
 refs=sorted({k for si,_,g in C if si==i for k in g})
 if refs:body+=h('Section references')+''.join(map(cite,refs))
 if i+1<len(S):body+=p(a(sec(i+1),'Continue → '+S[i+1]['title']))
 page(sec(i),'review',f'Selected text · line {s["line"]}',s['title'],body)
page('review','review','Contents','Review & evidence tables',flow([r[0] for r in T[3]['rows'][1:]])+h('Review chapters')+tiles([(sec(i),'Chapter '+str(j),s['title'],'') for j,(i,s) in enumerate([(i,s) for i,s in enumerate(S) if not s['level']],1)])+h('All 43 tables')+filterbar('Filter tables')+''.join(f'<a class="row item" href="{tb(i)}.html"><small>{i+1:02}</small> {E(t["title"])} ↗</a>' for i,t in enumerate(T)),'Selected passages from the manuscript accompany the tables. Equations, external illustrations and some surrounding prose are omitted.')
for m in M:
 g=m['group'];body='';refs=set()
 for i,j in m['rows']:
  r=T[i]['rows'][j];refs.update(cites(str(' '.join(r))))
  body+=box(''.join(f'<h3>{E(l)}</h3>{p(link(x))}' for l,x in zip(T[i]['rows'][1-1][1:],r[1:]))+a(tb(i),'Compare in table '+str(i+1)+' →'))
 if g=='Risk pathways':
  body+=h('Models for this risk')+chips(x for x in M if m['rows'][0][1] in x.get('risks',[]))
 for risk in m.get('risks',[]):
  body+=h('Risk pathway')+chips([M[risk-1]])+p(link(T[38]['rows'][risk][2]))+p(a(tb(38),'Risk matrix →')+' '+link(T[38]['rows'][risk][4]))
 if not m['rows'] and g!='Risk assessment':
  si={'Climate inputs':60,'Learning and diagnostics':62,'Performance and control':63,'System architectures':50,'Uncertainty and design':67}.get(g,65)
  if 'twin' in m['name'].lower():si=92
  if m['name'] in ['Chapman–Kolmogorov equations','Probabilistic adequacy assessment']:si=65
  body+=p(a(sec(si),'Review context · '+S[si]['title']))
 body=flow([tasks[groups.index(g)],m['name'],str(len(set(m['matches'])|refs))+' linked records'])+body
 if m['matches']:body+=h('Title or abstract matches')+p('Text matches indicate a mention, which may refer to a comparator or background method.')+records(m['matches'])
 related=[x for x in M if x!=m and (x['group']==g or set(x['matches']) & set(m['matches']))]
 related.sort(key=lambda x:len(set(x['matches'])&set(m['matches'])),reverse=True)
 body+=h('Related topics')+chips(related[:10])
 page(tp(m),'taxonomy',g,m['name'],body,info(m),tasks[groups.index(g)])
for k in list(B)+missing:
 sections=collections.Counter(i for i,_,g in C if k in g)
 if k not in B:
  page(st(k),'about','Unresolved citation',k,p('No exact BibTeX key was supplied. '+('Possible records are '+cite('Hameed2024a')+' and '+cite('Hameed2024b')+'.' if k=='Hameed2024' else ''))+''.join(p(a(sec(i),S[i]['title'])) for i in sections));continue
 d=B[k];doi=d.get('doi','')
 body=box(p(E(d['author'].replace(' and ',' • ')))+p('<b>'+E(d['journal'])+'</b> · '+', '.join(E(d[x]) for x in ['year','volume','number','pages'] if d.get(x)))+(f'<a href="https://doi.org/{E(doi)}">DOI · {E(doi)} ↗</a>' if doi else 'DOI absent from bibliography')+f'　<a href="references.bib" download>Export bibliography ↓</a>')
 if k in K:body+=h('Study finding')+p(E(d['note']))+flow([str(nrefs(k))+' citation groups',str(len(sections))+' sections',str(len(peers(k)))+' co-cited studies'])+p(a('network','Explore the network')+f' · <a href="network.html?study={k}">Focus on {k} ↗</a>')
 ms=[m for m in M if k in m['matches']]
 if ms:body+=h('Title & abstract matches')+chips(ms)
 direct=[m for m in M if any(k in cites(' '.join(T[i]['rows'][j])) for i,j in m['rows'])]
 if direct:body+=h('Cited in these topic rows')+chips(direct)
 if sections:
  body+=h('Where the review cites this study')+''.join(f'<a class="row" href="{sec(i)}.html"><span class="meter" style="width:{n/max(sections.values())*100:.2f}%"></span><small>{n}×</small> {E(S[i]["title"])}</a>' for i,n in sections.most_common())
  sources=[(i,r) for i,t in enumerate(T) for r in t['rows'][1:] if k in cites(' '.join(r))]
  if sources:body+=h('Evidence in tables')+''.join(a(tb(i),str(i+1)+' · '+r[0],'chip') for i,r in sources)
  body+=h('Co-cited studies')+''.join(a(st(y),f'{y} · {w}×','chip') for w,y in peers(k))
 else:
  similar=sorted((x for x in B if x!=k),key=lambda x:len(set(re.findall(r'\w{5,}',d['title'].lower()))&set(re.findall(r'\w{5,}',B[x]['title'].lower()))),reverse=True)[:3]
  body+=h('Similar titles')+records(similar)
 body+='<details><summary>BibTeX</summary><pre>'+E('@article{'+k+',\n'+',\n'.join('  '+x+' = {'+v+'}' for x,v in d.items() if v and x!='note')+'\n}')+'</pre></details>'
 page(st(k),'studies',k+' · '+d['year'],d['title'],body,'Cited in the review' if k in K else 'Additional bibliography record · no exact citation in the manuscript',d['author']+' '+doi+' '+d['journal'])
gloss="""AI|Artificial intelligence. Here it includes prediction, diagnostics and control based on learned patterns.|34
BESS|Battery energy storage system. Stores electrical energy for later delivery.|33
BIPV|Building-integrated photovoltaics. PV elements also serve as parts of the building envelope.|15
BOS|Balance of system. Supporting equipment such as wiring, mounts and power conversion hardware.|12
CSP|Concentrated solar power. Mirrors concentrate direct sunlight onto a receiver to supply heat.|17
DNI|Direct normal irradiance. Beam power per unit area perpendicular to the sun’s rays.|19
EENS|Expected energy not supplied. Average unmet demand integrated over time across scenarios.|39
FPV|Floating photovoltaics. Modules supported by platforms on water bodies.|15
GHI|Global horizontal irradiance. Direct sunlight projected onto a horizontal surface plus diffuse sky irradiance.|19
IGBT|Insulated-gate bipolar transistor. A semiconductor switch whose temperature cycles matter for inverter lifetime.|21
LCOE|Levelized cost of energy. Discounted lifetime costs divided by discounted energy production.|37
LOLE|Loss of load expectation. Expected duration or number of periods with inadequate available supply.|39
LOLP|Loss of load probability. Probability that available supply cannot meet demand in a given period.|39
LPSP|Loss of power supply probability. An unmet supply measure whose time or energy basis must be checked in each study.|39
MPPT|Maximum power point tracking. Adjusting the electrical operating point to extract available PV power.|14
MTBF|Mean time between failures of a repairable system.|21
MTTF|Mean time to failure. Expected operating time until failure.|21
NPC|Net present cost. Total discounted costs after accounting for applicable residual value.|37
NPV|Net present value. Discounted net cash flows including initial investment.|37
O&M|Operation and maintenance. Monitoring, servicing and restoring assets during use.|30
POA|Plane-of-array irradiance. Radiation received on the actual module plane.|19
PV|Photovoltaics. Direct conversion of light to electrical energy by semiconductor cells.|12
SAIDI|System average interruption duration index. Total customer interruption time divided by customers served.|39
SAIFI|System average interruption frequency index. Customer interruptions divided by customers served.|39
STC|Standard test conditions. The reference irradiance, cell temperature and spectrum for rating PV modules.|14
Soiling|Accumulation of dust or other deposits that reduce the light reaching an active surface.|27
Non-stationarity|Change in the statistical behaviour of a process over time. Historical weather may cease to represent future exposure.|24
Compound hazard|Two or more interacting stressors, such as a dust event coinciding with restricted cleaning water.|11
Derating|Intentional reduction of operating power to respect equipment limits under stress.|30
Island operation|Supplying local loads without support from the main grid.|33
PRISMA|Preferred Reporting Items for Systematic Reviews and Meta-Analyses. A reporting framework for documenting study selection and synthesis.|6
UV|Ultraviolet radiation. A driver of polymer ageing in exposed modules.|12
Warranted power|The output level guaranteed under the conditions and time horizon of a module warranty.|14"""
defs={x:(y,int(z)) for x,y,z in (line.split('|') for line in gloss.splitlines())}
for i in [0,3]:
 for r in T[i]['rows'][1:]:defs[r[0]]=(r[1]+'. '+r[2],i)
page('glossary','glossary','Reference',f'Glossary of {len(defs)} terms',filterbar('Term or definition')+'<div class="grid">'+''.join(f'<a href="{tb(i)}.html" class="tile item"><strong>{E(k)}</strong>{E(x)}<small>Table {i+1} ↗</small></a>' for k,(x,i) in sorted(defs.items(),key=lambda x:x[0].lower()))+'</div>',extra=' '.join(defs))
with (out/'edges.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['source','target','shared_groups']);w.writerows((x,y,n) for (x,y),n in sorted(pairs.items()))
with (out/'studies.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['key','title','author','year','journal','doi','citation_groups','degree']);w.writerows([k]+[d.get(x,'') for x in ('title','author','year','journal','doi')]+[nrefs(k),len(peers(k))] for k,d in B.items())
(out/'references.bib').write_text('\n\n'.join('@article{'+k+',\n'+',\n'.join('  '+x+' = {'+v.replace('&',r'\&').replace('%',r'\%')+'}' for x,v in d.items() if v and x!='note')+'\n}' for k,d in B.items()),encoding='utf8')
nodes={k:[B[k]['title'],B[k]['year'],nrefs(k),st(k),peers(k)] for k in sorted(K,key=lambda x:(B[x]['year'],x))}
page('network','network','Co-citation map','Which studies appear together?',f'''<div class="controls">{select('focus',['All studies']+K)}<label>Minimum shared groups <input id="weight" type="range" min="1" max="{max(pairs.values())}" value="1"><b id="threshold">1</b></label><button id="reset">Reset</button></div><div class="split"><div class="plot"><svg id="map" viewBox="0 0 640 640" aria-label="Co-citation network arranged by publication year"></svg></div><div class="box" id="detail"></div></div><script>const nodes={json.dumps(nodes,ensure_ascii=False)}</script>'''+h('Most frequent pairs')+table([['Study','Study','Shared groups']]+[[cite(x),cite(y),str(w)] for (x,y),w in pairs.most_common(12)])+p('<a href="edges.csv" download>Download weighted edges ↓</a>'),f'{len(K)} papers · {len(pairs)} pairs. Each edge counts joint appearances in a single citation group in the review. Node size reflects citation groups. Select a node to isolate its neighbours.')
page('about','about','Provenance','Sources & coverage',h('Climate-Resilient Solar Energy Systems: A Review of Climate Risks, Modelling Approaches, and Adaptation Strategies')+p('Source files · cas-sc-template.tex and cas-refs (3).bib. The Scopus export is dated 30 June 2026. Author fields in the manuscript are blank. This atlas presents the supplied review and metadata without independent verification of the primary papers.')+h('What the counts mean')+p('The manuscript contains 389 citation groups and 47 distinct keys. Exact matching identifies 43 of 227 records. The remaining 184 are included for discovery. The screening flow contains placeholders, so these numbers cannot establish the size of the final screened sample. The network measures editorial co-citation within this review. Repeated groups, including those in tables, each count once. Edges do not indicate citations between papers or evidence quality.')+h('Unresolved keys')+''.join(map(cite,missing))+p('Neither Hameed entry was silently substituted. One record has no DOI in the export. '+cite('Lousuwankun2022435'))+h('Reading the atlas')+p('The review pages reproduce selected text and comparison tables. One truncated duplicate temperature-model row in table 24 was removed. Study findings are paraphrases of supplied abstracts. Topic pages combine review rows with explanatory notes. Title and abstract matches are keyword associations and may miss synonyms. Similar titles use shared words. The source studies use different settings and outcomes, so the atlas does not pool performance estimates.')+h('Data downloads')+p('<a href="studies.csv" download>Study metadata ↓</a>　<a href="edges.csv" download>Network ↓</a>　<a href="references.bib" download>BibTeX ↓</a>'))
def bars():
 r=''
 for y in years:
  total=sum(v['year']==y for v in B.values());c=sum(B[k]['year']==y for k in K)
  r+=f'<div class="bars"><b>{y}</b><div style="width:{total/80*100}%"><i style="width:{100*c/total}%"></i></div><b>{c} / {total}</b></div>'
 return r
home='''<div class="hero"><div><small>Research atlas　 /　 Solar energy</small><h1>Climate-resilient<br>solar systems</h1><p>Explore how heat, dust and extreme weather affect solar power, from individual cells to the communities they serve.</p><a class="cta" href="taxonomy.html">Explore the taxonomy　↗</a> <a class="ghost" href="network.html">Study network →</a></div></div>'''
home+='<div class="stats">'+''.join(f'<a href="{u}.html"><b>{n}</b>{t}</a>' for u,n,t in [('studies',43,'Cited studies'),('taxonomy',len(M),'Topic pages'),('review',43,'Review tables'),('studies',227,'Bibliography records')])+'</div>'
home+=h('From exposure to action')+tiles([('topic-heat-stress','01　Heat stress','Why can a sunny day lower output?','Hot cells lose conversion efficiency. Repeated thermal cycles can also shorten inverter life.'),('topic-dust-and-soiling','02　Dust & drought','When is cleaning worth the water?','Compare recovered yield with water demand, surface wear and the cost of dry cleaning.'),('topic-compound-hazards','03　Compound hazards','Can critical loads stay online?','Smoke can reduce generation just as a grid outage increases dependence on stored power.')])
home+='<div class="split">'+box('<small>Publication years</small>'+h('Evidence by year')+bars()+p('Dark teal shows cited papers within each year’s full bibliography count. The 2026 export ends in June.'))+box('<small>Comparative synthesis</small>'+h('Read the findings')+''.join(a(tb(i),l+'　↗','row') for i,l in [(38,'Risks and responses'),(33,'Technology vulnerabilities'),(34,'Modelling trade-offs'),(36,'Technology readiness'),(42,'Research priorities')]))+'</div>'
home+=h('Explore the risk matrix')+chips(M[:11])+p('The review’s final screening count is unspecified. '+a('about','See how records were classified →'))
def compare(i):
 rows=T[i]['rows']
 return '<section class="compare"><label>Compare <select aria-label="Comparison topic">' + ''.join(f'<option value="{j}">{E(r[0])}</option>' for j,r in enumerate(rows[1:]))+'</select></label>'+''.join('<article class="box" '+('hidden' if j else '')+'>'+''.join('<h3>'+E(l)+'</h3>'+p(link(v)) for l,v in zip(rows[0][1:],r[1:]))+'</article>' for j,r in enumerate(rows[1:]))+'</section>'
page('compare','review','Interactive comparison','Compare risks and responses',p('Choose one entry in each column. Each comparison preserves the review’s wording and references.')+''.join(h(l)+'<div class="split equal">'+compare(i)+compare(i)+'</div>'+p(a(tb(i),'Full table →')) for i,l in [(38,'Risk pathways'),(33,'Solar configurations'),(34,'Modelling approaches'),(37,'Adaptation trade-offs')]))
home=home.replace('Explore the risk matrix','Explore the risk matrix')+p(a('compare','Compare hazards, technologies and models side by side →','cta'))
home=home.replace('<small>Comparative synthesis</small>','<small>Comparative synthesis</small>').replace('Read the findings</h2>','Read the findings</h2>'+a('compare','Interactive comparison　↗','row'))

page('index','index','Atlas','Climate-resilient solar systems',home)
(out/'search.js').write_text('const pages='+json.dumps(index,ensure_ascii=False),encoding='utf8')
(out/'.nojekyll').touch()
(out/'404.html').write_text('<meta charset="utf-8"><title>Page unavailable</title><h1>Solar Resilience Atlas</h1><p>Page unavailable. Return to the atlas home page from the repository’s Pages link.</p>',encoding='utf8')
print(len(index),len(pairs),len(defs),collections.Counter(x['year'] for x in B.values()))
