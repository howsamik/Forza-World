import io, re, json, sys
sys.stdout.reconfigure(encoding='utf-8')
lines = io.open('teams_compact.txt', encoding='utf-8').read().split('\n')

FIELDS = {
 'Team CEO': 'ceo', 'Head of Engineering': 'hoe', 'Drivers': 'drivers',
 'Engine supplier': 'engine_supplier', 'Engine model': 'engine_model',
 'Car model name': 'car_model', 'Wins scored': 'wins',
 'Podiums scored': 'podiums', 'Points scored': 'points',
 'Team Principal': 'ceo',
}
hdr = re.compile(r'^(.+?)\s*[-–—]\s*Season\s+(\d+)\s*[-–—]\s*(.+?):?\s*$')
entries = []
cur = None
for i, raw in enumerate(lines):
    l = raw.strip()
    m = hdr.match(l)
    if m and len(m.group(1)) < 60:
        cur = {'line': i+1, 'team_name': m.group(1).strip(), 'season': int(m.group(2)), 'wcc': m.group(3).strip()}
        entries.append(cur)
        continue
    if cur is not None and ':' in l:
        k, _, v = l.partition(':')
        k = k.strip()
        if k in FIELDS:
            cur[FIELDS[k]] = v.strip()
io.open('teams_seasons.json','w',encoding='utf-8').write(json.dumps(entries, ensure_ascii=False, indent=1))
print(len(entries), 'entries')
# distinct field coverage
import collections
cnt = collections.Counter()
for e in entries:
    for f in set(FIELDS.values()):
        if e.get(f): cnt[f]+=1
print(cnt)
