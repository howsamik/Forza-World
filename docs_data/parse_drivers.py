import io, re, json, sys
sys.stdout.reconfigure(encoding='utf-8')
txt = io.open('drivers_history.txt', encoding='utf-8').read()
head, _, tail = txt.partition('*drivers with ??')

# --- pairings ---
pair = {}
season = None
for l in head.split('\n'):
    s = l.strip()
    m = re.match(r'^Season (\d+)$', s)
    if m: season = int(m.group(1)); pair[season] = []; continue
    if season and '—' in s:
        team, _, drv = s.partition('—')
        d = [x.strip() for x in drv.split('/')]
        pair[season].append({'team': team.strip(), 'drivers': d})

# --- roster ---
roster = []
for l in tail.split('\n'):
    s = re.sub(r'\s+', ' ', l.replace('\t',' ')).strip()
    if ' - ' not in s: continue
    p = [x.strip() for x in s.split(' - ')]
    if len(p) < 12: continue
    if not re.match(r'^#\d+$', p[3]): continue
    roster.append({'name':p[0],'sex':p[1],'nat':p[2],'num':int(p[3][1:]),
                   'best_champ':p[4],'superwins':p[5],'best_race':p[6],'podiums':p[7],
                   'fastest_laps':p[8],'slp_fs':p[9],'slp_total':p[10],'dnf':p[11],
                   'raced':p[12] if len(p)>12 else ''})
json.dump({'pairings':pair,'roster':roster}, io.open('drivers.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('seasons:', len(pair), 'roster:', len(roster))
