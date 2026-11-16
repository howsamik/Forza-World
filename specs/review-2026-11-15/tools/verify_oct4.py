"""Re-run, on a throwaway copy, the claims of the 2026-10-04 review that can be
checked by posting a form: each prints what it did and what the data shows.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vlib import fresh, q                      # noqa: E402
from formpost import forms                     # noqa: E402
from werkzeug.datastructures import MultiDict  # noqa: E402


def post_form(html):
    return max((f for f in forms(html) if f["method"] == "post"), key=lambda f: len(f["fields"]))


# ---- #6 circuit form writes 3/3
ifma, c, db = fresh()
before = q(db(), "select id, name, complexity_score, difficulty_score from circuit where complexity_score is null limit 1")[0]
url = '/circuits/%d/edit' % before['id']
f = post_form(c.get(url).get_data(as_text=True))
r = c.post(url, data=MultiDict(f['fields']))
after = q(db(), "select complexity_score, difficulty_score from circuit where id=?", before['id'])[0]
print("#6  circuit '%s': complexity/difficulty before %s -> form saved untouched -> %s (HTTP %s); data_note rows written for it: %s" % (
    before['name'], (before['complexity_score'], before['difficulty_score']), (after['complexity_score'], after['difficulty_score']), r.status_code,
    q(db(), "select count(*) n from data_note where table_name='circuit' and row_id=?", before['id'])[0]['n']))

# ---- #7 bulk liveries, saved untouched
ifma, c, db = fresh()
cnt = lambda: q(db(), "select sum(color_primary is not null and color_primary<>'') p, sum(color_secondary is not null and color_secondary<>'') s, sum(color_accent is not null and color_accent<>'') a from team_entry")[0]
b = cnt()
f = post_form(c.get('/bulk/liveries').get_data(as_text=True))
r = c.post('/bulk/liveries', data=MultiDict(f['fields']))
print("#7  /bulk/liveries saved untouched (HTTP %s): season entries with a stored primary/secondary/accent before %s, after %s" % (r.status_code, b, cnt()))

# ---- #39 bulk fastest laps, saved untouched
ifma, c, db = fresh()
sid = 50
cnt = lambda: q(db(), "select count(*) n from data_note where kind='arbitrary' and table_name='race_result' and column_name='fastest_lap' and row_id in (select rr.id from race_result rr join race r on r.id=rr.race_id where r.season_id=?)", sid)[0]['n']
b = cnt()
f = post_form(c.get('/bulk/fastestlaps?season_id=%d' % sid).get_data(as_text=True))
r = c.post('/bulk/fastestlaps?season_id=%d' % sid, data=MultiDict(f['fields']))
print("#39 /bulk/fastestlaps for Formula X S12 saved untouched (HTTP %s): 'invented' notes on that season's laps before %s, after %s" % (r.status_code, b, cnt()))

# ---- #3 change a result, then compare cached career totals with the results
ifma, c, db = fresh()
f = post_form(c.get('/formula-x/season19/results?race_id=1018').get_data(as_text=True))
fields = MultiDict(f['fields'])
pos = {k: v for k, v in fields.items() if k.startswith('pos_') and v}
p1 = [k for k, v in pos.items() if v == '1'][0]
p2 = [k for k, v in pos.items() if v == '2'][0]
fields[p1], fields[p2] = '2', '1'
r = c.post(f['action'], data=fields)
bad = q(db(), """select d.full_name, d.stat_wins cached, (select count(*) from race_result x where x.driver_id=d.id and x.finish_position=1 and x.status='classified') from_results
   from driver d where d.stat_wins <> (select count(*) from race_result x where x.driver_id=d.id and x.finish_position=1 and x.status='classified')""")
print("#3  swapped P1 and P2 of Formula X S19 R1 in the grid (HTTP %s): drivers whose stored wins now differ from their results: %s" % (r.status_code, bad))
with ifma.app.test_request_context('/health'):
    hc = dict((it[0], it[1]) for g in ifma.health_checks() for it in g[3])
print("    /health then counts 'Driver stats vs their results': %s, and no page offers a recompute" % hc.get('Driver stats vs their results'))

# ---- #4 the grid accepts a duplicate position
fields2 = MultiDict(f['fields'])
fields2[p2] = '1'
r = c.post(f['action'], data=fields2)
print("#4  saved two drivers on P1 in one round (HTTP %s): P1 rows in that race now: %s" % (r.status_code, q(db(), "select count(*) n from race_result where race_id=1018 and finish_position=1")[0]['n']))

# ---- #17 clearing position and status leaves a phantom row because SLP is prefilled
ifma, c, db = fresh()
f = post_form(c.get('/formula-x/season19/results?race_id=1018').get_data(as_text=True))
fields = MultiDict(f['fields'])
k = [k for k, v in fields.items() if k.startswith('pos_') and v == '1'][0]
cid = k.split('_')[1]
drv = q(db(), "select driver_id from contract where id=?", int(cid))[0]['driver_id']
fields[k] = ''
fields['status_' + cid] = '-'
r = c.post(f['action'], data=fields)
print("#17 cleared position and status of the round's winner, left the prefilled SLP (%s): row afterwards: %s" % (
    dict(f['fields']).get('slp_' + cid), q(db(), "select finish_position, status, slp_gained from race_result where race_id=1018 and driver_id=?", drv)))

# ---- #41 pruning of labelled snapshots
ifma, c, db = fresh()
bdir = ifma.backup_dir()
os.makedirs(bdir, exist_ok=True)
real = """ifma-20260915-142341 ifma-20260915-145334 ifma-20260915-182427 ifma-20260915-215018 ifma-20260915-215555 ifma-20260915-221121 ifma-20260916-072920-before-crown-wording ifma-20260917-090612 ifma-20260917-104517 ifma-20260917-153844-before-manufacturer-countries ifma-20260918-101316-before-fictional-origins ifma-20260918-101620 ifma-20260918-103636 ifma-20260918-121624-before-rule-sheets ifma-20260918-121731-before-gearbox-fix ifma-20261004-195926 ifma-20261006-101950 ifma-20261011-092508""".split()
for n in real:
    open(os.path.join(bdir, n + '.db'), 'w').write('x')
lost_at = {}
for i in range(1, 16):
    ifma.snapshot_database(stamp='20261116-09%02d00' % i)
    have = set(os.listdir(bdir))
    for n in real:
        if 'before' in n and n + '.db' not in have and n not in lost_at:
            lost_at[n] = i
print("#41 with today's 18 files in backups/: launches until each hand-named snapshot is deleted: %s" % lost_at)

# ---- #1 and #2 again, for the record
ifma, c, db = fresh()
ifma.app.logger.disabled = True
r = c.post('/settings', data={'franchise_tier1_name': 'Legendary'})
print("#1  POST /settings -> HTTP %s" % r.status_code)
import glob, re
hits = [os.path.basename(p) for p in glob.glob(os.path.join(ifma.app.root_path, 'templates', '*.html'))
        if re.search(r"url_for\('(end_season|delete_season)'", open(p, encoding='utf-8').read())]
print("#2  templates with a form for end_season or delete_season: %s" % hits)

# ---- #5 a driver with two contracts in one season
ifma, c, db = fresh()
w = q(db(), "select rr.driver_id, rr.team_entry_id, d.full_name, t.team_name from race_result rr join driver d on d.id=rr.driver_id join team_entry t on t.id=rr.team_entry_id where rr.race_id=1018 and rr.finish_position=1")[0]
other = q(db(), "select id, team_name from team_entry where season_id=57 and id<>? order by id desc limit 1", w['team_entry_id'])[0]
r = c.post('/contracts/add', data={'driver_id': w['driver_id'], 'team_entry_id': other['id'], 'role_select': 'reserve', 'duration_years': 1})
cids = [x['id'] for x in q(db(), "select k.id from contract k join team_entry t on t.id=k.team_entry_id where k.driver_id=? and t.season_id=57 order by k.id", w['driver_id'])]
print("#5  signed %s (%s) as a reserve for %s in the same season (HTTP %s, no warning): contracts that season: %d" % (
    w['full_name'], w['team_name'], other['team_name'], r.status_code, len(cids)))
f = post_form(c.get('/formula-x/season19/results?race_id=1018').get_data(as_text=True))
fields = MultiDict(f['fields'])
print("    the grid now shows the one result on both rows:", [(fields.get('pos_%d' % i), fields.get('status_%d' % i)) for i in cids])
c.post(f['action'], data=fields)
print("    saved untouched: the win now belongs to", q(db(), "select t.team_name from race_result rr join team_entry t on t.id=rr.team_entry_id where rr.race_id=1018 and rr.driver_id=?", w['driver_id']))
f = post_form(c.get('/formula-x/season19/results?race_id=1018').get_data(as_text=True))
fields = MultiDict(f['fields'])
last = cids[-1]
for k in ('pos_%d', 'slp_%d', 'penpts_%d', 'pen_%d'):
    fields[k % last] = ''
fields['status_%d' % last] = '-'
c.post(f['action'], data=fields)
print("    cleared the reserve row only: his result in that round is now", q(db(), "select finish_position, status from race_result where race_id=1018 and driver_id=?", w['driver_id']) or "gone")
