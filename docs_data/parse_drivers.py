"""Read the drivers' history (as text, from docx2txt.py) into drivers.json.

    python docx2txt.py "source/Formula XS - drivers' history.docx" drivers_history.txt
    python parse_drivers.py [drivers_history.txt] [drivers.json]

The roster's own header names its columns in an order its rows do not
follow. Checked against the retirement stories (John Macak: 12 super wins,
44 wins, 99 podiums, 32 fastest laps; review finding R15, 2026-11-15), the
rows carry, after podiums: licence points from Formula S, the licence
total, fastest laps, retirements. The keys below follow the rows.
"""
import io, re, json, sys
sys.stdout.reconfigure(encoding='utf-8')
SRC = sys.argv[1] if len(sys.argv) > 1 else 'drivers_history.txt'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'drivers.json'
txt = io.open(SRC, encoding='utf-8').read()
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
    # Two rows lost a space beside a separator: Samuel Dan's "15- 1st x32"
    # and Eric Villenueve's "0 -15". A hyphen with no space on either side
    # ("S2-S4") is a range and is left alone.
    s = re.sub(r'(\d)- ', r'\1 - ', s)
    s = re.sub(r' -(\d)', r' - \1', s)
    if ' - ' not in s: continue
    p = [x.strip() for x in s.split(' - ')]
    if len(p) < 12: continue
    if not re.match(r'^#\d+$', p[3]): continue
    roster.append({'name':p[0],'sex':p[1],'nat':p[2],'num':int(p[3][1:]),
                   'best_champ':p[4],'superwins':p[5],'best_race':p[6],'podiums':p[7],
                   'slp_fs':p[8],'slp_total':p[9],'fastest_laps':p[10],'dnf':p[11],
                   'raced':p[12] if len(p)>12 else ''})
json.dump({'pairings':pair,'roster':roster}, io.open(OUT,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('seasons:', len(pair), 'roster:', len(roster))
