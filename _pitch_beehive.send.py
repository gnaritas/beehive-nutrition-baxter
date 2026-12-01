#!/usr/bin/env python3
# _pitch_beehive.send.py — new_prospect t1 pitch, staged+run 2026-12-01 on t_70dc5169 (send-window wake run;
# build+deploy+sweep banked 11-30 attempt-1, parked SCHEDULED_UNTIL 2026-12-01T07:30:00-06:00 America/Chicago).
# Clone of _pitch_cafe-hazeltree.send.py (freshest proven new_prospect lineage: physical-line registry index,
# envelope resume guard, coercion guard, ASCII read-back stem — all kept). HARDENING this clone: registry reads
# wrapped try/except (malformed rows tolerated per capitol-locksmith rule, never crash the guard; append-only history stays).
# v7 arm = pilot coin sha256('beehive-nutrition-baxter')%2 == 1 (coin computed 11-30: hash ea1bfea0..., odd -> v7
# 'Website demo for Beehive Nutrition').
# Liveness guard = NO redirects (giacobbe semantics): only a live 200 with brand title AND Baxter-NAP body aborts
# as HAS-SITE. All brand stems were RDAP-404 unregistered at 11-30 scan; beehivenutrition.com = NameBright BROKER
# LANDER 302 -> hugedomains (for-sale page injects the domain name — brand-in-body is NOT owner-site proof).
# Email-liveness leg: provenance = UCBJ grand-opening article self-publication ("For more information, email
#   beehivebaxtertn@gmail.com"), cross-confirmed on the shop's own FB Page 61594369783095 intro 11-30.
#   Re-proven at send: case-insensitive full reads (>=750 KB capable; article 126 KB). FB login-wall = inconclusive,
#   NOT absence (gated != no-email rule); fail-closed only when provenance content renders AND the address is gone.
# Read-back = v7 ASCII stem 'Website demo for' (no &, no em dash — Q-encoding/ampersand traps N/A), word tuple
#   ('Beehive','Nutrition') set from THIS shop's subject per chicken-tokens pitfall; identity = msg-id equality +
#   jarvis+websites X-Google-Original-From/Reply-To pair.
# Homonym guard: TX Herbalife 'Beehive Nutrition' (4445 34th St, FB 61583284996111) is a DIFFERENT shop — its
#   normalized shop_id 'beehivenutritiontx' does not intersect this shop's alias set; registry homonym_guard row 11903.
import sys, json, subprocess, re, os, time, sqlite3, datetime, imaplib, urllib.request
import email as _email
from email import policy as _policy

P = '/Users/rleon/.hermes/projects/websites'
slug = 'beehive-nutrition-baxter'
M, E = f'{P}/sites/{slug}/pitch-draft.md', f'{P}/sites/{slug}/_pitch_beehive.envelope.json'
env = json.load(open(E))
draft = open(M).read()
token = env['token']

fail = []
info = []

def norm(s):
    if s is None: s = ''
    elif not isinstance(s, str): s = str(s)  # registry typed-field coercion (capitol-locksmith hardening)
    return re.sub(r'[^a-z0-9]', '', s.lower())

def reg_rows():
    rows = []
    for ln in open(REG):
        if not ln.strip(): continue
        try: rows.append(json.loads(ln))
        except Exception: info.append('unparsable registry line skipped by guard (tolerated, append-only history)')
    return rows

# --- subject from draft line 1 must equal envelope subject
subject = draft.splitlines()[0].removeprefix('Subject:').strip()
if subject != env['subject']: fail.append(f'subject mismatch: draft {subject!r}')
body = '\n'.join(draft.splitlines()[1:]).strip()

# --- links: exactly 2 markdown links; hrefs from the draft itself
hrefs = re.findall(r'\]\((https?://[^)]+)\)', body)
if len(hrefs) != 2: fail.append(f'link count {len(hrefs)} != 2')
demo_url = hrefs[0] if len(hrefs) > 0 else env['demo_url']
pay_url = hrefs[1] if len(hrefs) > 1 else env['pay_url']
for label, url in (('demo', demo_url), ('pay', pay_url)):
    for param in ('utm_medium=email', 'utm_campaign=websites', f'utm_content={token}'):
        if param not in url: fail.append(f'{label} link missing {param}')
if f'client_reference_id={token}' not in pay_url: fail.append('pay link missing client_reference_id')
if 'buy.stripe.com/14A14ockBahRdfIcb93ks09' not in pay_url: fail.append('pay link not the live founder bundle object')

# --- pixel: exactly one <img>, token matches
imgs = re.findall(r'<img[^>]*>', body)
if len(imgs) != 1: fail.append(f'img count {len(imgs)} != 1')
elif f'?t={token}' not in imgs[0]: fail.append('pixel token mismatch')

# --- word assert (proven formula 2026-11-19)
core_lines = []
for ln in body.splitlines():
    t = ln.strip()
    if not t: continue
    if t.startswith('<img') or t.startswith('OnSmalltalk Media ·') or t.startswith('— Jarvis'): continue
    if re.match(r"^Hi [\w'’ and,]+$", t): continue
    core_lines.append(t)
core = '\n'.join(core_lines)
core = re.sub(r'\*\*', '', core)
core = re.sub(r'\[([^\]]*)\]\(https?://[^)]+\)', r'\1', core)
words = core.split()
if len(words) > 110: fail.append(f'core words {len(words)} > 110')

# --- registry guard, STANDARD new_prospect semantics
REG = f'{P}/pitch_registry.jsonl'
blocking_email = {'pitch', 'followup', 'no', 'optout', 'has_site', 'undeliverable', 'contact_lost', 'pitch_resourced'}
tgt_email = norm(env['to'])
tgt_names = {norm(a) for a in env['name_aliases']} | {norm(env['business']), norm(slug)}
guard = []
for r in reg_rows():
    hit = None
    if norm(r.get('email')) == tgt_email: hit = 'email'
    else:
        al = {norm(a) for a in (r.get('name_aliases') or [])} | {norm(r.get('business')), norm(r.get('slug')), norm(r.get('shop_id'))}
        al.discard('')
        if al & tgt_names: hit = 'name'
    if hit: guard.append((hit, r.get('type'), r.get('slug') or r.get('shop_id')))
blockers = [g for g in guard if g[0] == 'email' and g[1] in blocking_email] + \
           [g for g in guard if g[0] == 'name' and g[1] in blocking_email]
if blockers: fail.append(f'registry blocker (already pitched/known business or opted-out email): {blockers}')
name_hits = [g for g in guard if g[0] == 'name']
email_rows = [g for g in guard if g[0] == 'email']
if len([g for g in email_rows if g[1] == 'pitch']) >= 2: fail.append(f'inbox pitch cap pressure: {email_rows}')

# --- recipient inbox deliverability: MX, else A fallback; Cloudflare-edge-only A = deferral class, fail closed
rt_dom = env['to'].split('@')[1]
mx = subprocess.run(['dig', '+short', 'MX', rt_dom], capture_output=True, text=True).stdout.strip()
a_rec = subprocess.run(['dig', '+short', 'A', rt_dom], capture_output=True, text=True).stdout.strip()
CF_EDGE = re.compile(r'^(104\.(1[6-9]|2[0-9]|3[0-2])\.)|^(172\.6[4-9]\.)|^(172\.[7-9][0-9]\.)|^(173\.246\.)')
if not mx:
    if not a_rec: fail.append(f'no MX and no A for {rt_dom} — undeliverable inbox')
    elif all(CF_EDGE.match(ip.strip()) for ip in a_rec.splitlines() if ip.strip()):
        fail.append(f'{rt_dom}: no MX + Cloudflare-edge A only = deferral class — do not send')
    else:
        info.append(f'{rt_dom}: MX empty, A fallback present (non-CF): {" ".join(a_rec.splitlines()[:3])}')

# --- HAS-SITE liveness re-check, NO redirects: brand-title AND Baxter-NAP-body aborts.
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/141.0.0.0 Safari/537.36'
stems = ['beehivebaxtertn.com', 'beehivebaxtertn.net', 'beehivebaxtertn.org',
         'beehive-baxter.com', 'baxterbeehive.com', 'beehivebaxter.com',
         'beehivenutritionbaxtertn.com', 'beehive-nutrition-baxter.com', 'beehivenutritionbaxter.com',
         'beehivenutrition.net', 'beehivenutrition.com', 'beehivenutritionbaxtertn.net']
nap_toks = ('baxter', '38544', 'putnam')
brand_toks = ('beehive nutrition', 'beehivebaxter', 'beehive-baxter', 'beehive nutrition baxter')
LVP = '/Users/rleon/.hermes/profiles/websites/cache/scratch/_beehive_lv.html'
def probe(d):
    r = subprocess.run(['curl', '-s', '-m', '12', '--max-redirs', '0', '-A', UA,
                        '-o', LVP, '-w', '%{http_code}', f'http://{d}/'],
                       capture_output=True, text=True)
    code = r.stdout.strip()
    try: blob = open(LVP, 'rb').read(1_500_000).decode('utf-8', 'replace').lower()
    except Exception: blob = ''
    m = re.search(r'<title[^>]*>(.*?)</title>', blob, re.S)
    title = m.group(1) if m else ''
    if code == '200' and any(t in title for t in brand_toks) and any(t in blob for t in nap_toks):
        fail.append(f'HAS-SITE: live Baxter-titled site at http://{d}/ (title={title.strip()[:60]!r}) — pitch claim false, re-verify')
    return code
liveness = {d: probe(d) for d in stems}

# --- email liveness: provenance article (UCBJ) must STILL publish the address; FB Page intro cross-confirm.
# Fail-closed only when provenance content genuinely renders (brand+Baxter markers) WITHOUT the address and no
# FB confirmation exists; wall-gated = inconclusive, NOT absence.
addr = env['to'].lower()
def page_read(u):
    r = subprocess.run(['curl', '-sL', '-m', '25', '-A', UA, u], capture_output=True, text=True)
    blob = (r.stdout or '')[:1_500_000]
    low = blob.lower()
    rendered = any(t in low for t in brand_toks) and any(t in low for t in nap_toks)
    return addr in low, rendered, len(low)
art_mail, art_rendered, art_len = page_read('https://www.ucbjournal.com/a-new-buzz-in-baxter-beehive-nutrition-set-for-grand-opening/')
fb_reads = [page_read(u) for u in ('https://www.facebook.com/profile.php?id=61594369783095',
                                   'https://m.facebook.com/profile.php?id=61594369783095')]
fb_mail = any(r[0] for r in fb_reads)
fb_rendered = any(r[1] for r in fb_reads)
if art_rendered and art_mail:
    info.append(f'provenance article renders + address present (len={art_len}); fb_mail={fb_mail} fb_rendered={fb_rendered}')
elif art_rendered and not art_mail and not fb_mail:
    fail.append(f'EMAIL-NOT-LIVE: {addr} absent from rendered UCBJ article content (len={art_len}) AND absent from rendered FB intro — provenance dead, do not send')
elif not art_rendered and not fb_rendered:
    fail.append(f'EMAIL-UNRESOLVED: provenance article not rendering (len={art_len}) and FB wall-gated — cannot prove email live, send blocked')
else:
    info.append(f'art_rendered={art_rendered} art_mail={art_mail} art_len={art_len}; fb_mail={fb_mail} fb_rendered={fb_rendered} (renders {[r[2] for r in fb_reads]}) — gated != absence, provenance leg decides')

# --- demo host live + branded
try:
    req = urllib.request.Request(demo_url.split('?')[0], headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=25) as rr:
        st_demo, body_demo = getattr(rr, 'status', rr.getcode()), rr.read(120000).decode('utf-8', 'replace').lower()
    if st_demo != 200 or 'beehive nutrition' not in body_demo or 'baxter' not in body_demo:
        fail.append(f'demo host not live/branded (HTTP {st_demo})')
except Exception as e:
    fail.append(f'demo fetch failed ({e}) — unresolved, send stays blocked')

# --- pay link live: founder bundle checkout object must answer 200 with stripe checkout content
try:
    req = urllib.request.Request(pay_url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=25) as pr_:
        st_pay, body_pay = getattr(pr_, 'status', pr_.getcode()), pr_.read(200000).decode('utf-8', 'replace').lower()
    if st_pay != 200 or ('stripe' not in body_pay and '249' not in body_pay):
        fail.append(f'pay link not live checkout (HTTP {st_pay})')
except Exception as e:
    fail.append(f'pay fetch failed ({e}) — unresolved, send stays blocked')

# --- pixel route live 200 gif (pitch claims pixel:true) — use envelope pixel_url
try:
    with urllib.request.urlopen(env['pixel_url'], timeout=25) as pr:
        st_px, ct_px = getattr(pr, 'status', pr.getcode()), pr.headers.get('content-type', '')
    if st_px != 200 or 'image/gif' not in ct_px: fail.append(f'pixel route not 200 gif (HTTP {st_px} {ct_px})')
except Exception as e:
    fail.append(f'pixel fetch failed ({e}) — unresolved, send stays blocked')

if fail:
    print('ABORT (pre-send):\n  ' + '\n  '.join(fail)); sys.exit(1)
print(f'ALL ASSERTS PASS | words={len(words)} links=2 token={token} guard-email-clean={not blockers} name-hits(info)={name_hits} email-rows={email_rows} art_mail={art_mail} art_rendered={art_rendered} fb_mail={fb_mail} liveness={liveness}')
print('INFO:', info)

if '--check-only' in sys.argv:
    sys.exit(0)

# --- recipient-window gate, fail-closed
if os.environ.get('SITE_TZ_GATE') != 'off':
    tzg = subprocess.run(['python3', '/Users/rleon/.hermes/profiles/websites/skills/websites-pitch/scripts/tz_gate.py',
                          'check', '--slug', slug], capture_output=True, text=True)
    print(tzg.stdout.strip())
    if tzg.returncode != 0:
        print('ABORT WINDOW (exit 8): re-park via tz_gate.py stamp, comment, end run — NOTHING SENT')
        sys.exit(8)

# --- send (envelope-resume guard: a carried sent_msg_id means the mail went — NEVER re-send)
if env.get('sent_msg_id'):
    msg_id = env['sent_msg_id']
    print(f'RESUME: envelope carries sent_msg_id — NOT re-sending: {msg_id}')
else:
    proc = subprocess.run(
        ['/Users/rleon/bin/email', 'send', '--account', 'jarvis', '--as', 'websites',
         '--to', env['to'], '--subject', subject, '--json'],
        input=body, capture_output=True, text=True, timeout=120)
    out = proc.stdout.strip()
    try:
        j = json.loads(out)
    except Exception:
        print('SEND PARSE FAIL — read-back before any retry (never blind-retry):', out[:400], proc.stderr[:300]); sys.exit(2)
    msg_id = j.get('message_id') or (j.get('data') or {}).get('message_id') or j.get('id')
    if not msg_id:
        print('NO MSG_ID in send output — read back Sent Mail before retry:', out[:400]); sys.exit(2)
    print('SENT msg_id=', msg_id)
    env['sent_msg_id'] = msg_id
    with open(E, 'w') as f:
        json.dump(env, f, indent=2, ensure_ascii=False)

# --- sent read-back (raw imaplib): v7 ASCII stem search, msg-id equality + decoded subject + identity header pair
conf = {}
for l in open(os.path.expanduser('~/.hermes/config/jarvis-email.conf')):
    if '=' in l: k, v = l.split('=', 1); conf[k.strip()] = v.strip()
    elif ':' in l: k, v = l.split(':', 1); conf[k.strip()] = v.strip()
Mx = imaplib.IMAP4_SSL(conf.get('IMAP_SERVER', 'imap.gmail.com'))
Mx.login(conf['EMAIL'], conf['APP_PASSWORD'])
Mx.select('"[Gmail]/Sent Mail"')
typ, m = Mx.uid('search', None, 'SUBJECT', '"Website demo for"')  # v7 ASCII stem (Q-encoding safe, no & in phrase)
ids = [i.decode() for i in m[0].split()]
hit = None
for uid in ids[-80:]:
    typ, d = Mx.uid('fetch', uid, '(BODY.PEEK[HEADER])')
    hdr = d[0][1].decode(errors='replace')
    if msg_id not in hdr: continue
    _subj = _email.message_from_bytes(d[0][1], policy=_policy.default).get('Subject') or ''
    if _subj == subject and all(w in _subj for w in ('Beehive', 'Nutrition')):
        orp = bool(re.search(r'X-Google-Original-From:[^>]*jarvis\+websites', hdr, re.I))
        rto = bool(re.search(r'Reply-To:\s*\S*jarvis\+websites', hdr, re.I))
        hit = {'uid': uid, 'ogf': orp, 'reply_to': rto}
        break
Mx.logout()
print('READBACK:', hit)
assert hit and hit['ogf'] and hit['reply_to'], 'ABORT READBACK — mail out but unproven; append registry only after proof, never re-send'

# --- registry append AT SEND, type=pitch. Resume-safe.
existing = reg_rows()
already = any(r.get('slug') == slug and r.get('type') == 'pitch' and r.get('msg_id') == msg_id for r in existing)
if already:
    print('RESUME: registry already carries this pitch row — append skipped')
else:
    entry = dict(
        type='pitch', date=datetime.date.today().isoformat(),
        ts=datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
        slug=slug, business=env['business'], name_aliases=env['name_aliases'],
        email=env['to'], alias=env['to'].split('@')[0], card=env['card'],
        msg_id=msg_id, preview=env['demo_url'],
        subject=subject, subject_arm=env['subject_arm'], cohort=env['cohort'],
        age_tag=env['age_tag'], shot=False, pixel=True, utm_content=token,
        tier=env['tier'], followup_due=env['followup_due'], feed_id=env['feed_id'],
        provenance=env['email_provenance'],
        note=("new_prospect pitch v7 arm (pilot coin sha256 slug parity odd = 1). Email self-published by the shop on the "
              "UCBJ grand-opening article ('For more information, email beehivebaxtertn@gmail.com'), cross-confirmed on the "
              "shop's OWN FB Page intro (profile.php?id=61594369783095) logged-out 2026-11-30; email never invented. Re-proven "
              "at send: case-insensitive full reads of article + FB desktop/m.facebook; wall-gated = inconclusive not absence "
              "(gate rule). Homonym guard: TX Herbalife 'Beehive Nutrition' (4445 34th St, FB 61583284996111, "
              "shannaburke.goherbalife.com) is a DIFFERENT shop, never contacted on this inbox; registry homonym_guard line "
              "11903. Qualification: registry email+name sweep at card creation AND pre-send = 0 blockers; inbox carries 0 "
              "prior businesses. No-site claim re-verified at dispatch 2026-12-01: GBP pid ChIJ7U7iu77fZogRx9N7SrQkEm4 exists "
              "with NO website field; brand SERP press/directory-only (UCBJ/Herald-Citizen/hipcookeville/loc8nearme — no "
              "own-brand content domain ranked); this run's no-redirect stem sweep " + json.dumps(liveness) + " — "
              "beehivebaxtertn.com et al = RDAP-404 unregistered (no site); beehivenutrition.com = NameBright broker lander "
              "302 -> hugedomains domain_profile (for-sale page, Wayback legacy 2012-2021 predates shop) — broker lander is "
              "for-sale garbage, never owner-site; 200 + brand-title + Baxter-NAP would abort. Demo "
              "beehive-nutrition-baxter-demo.up.railway.app live+branded (co-hosted service adac0631-b681-4c8c-8e3a-bdb5ddea3029 "
              "in shell project honeyspell-cafe — account project cap; 10 pages incl. 404, check_facts OK 13 files + _verify PASS "
              "0 fails, live==local sha256 parity 12/12 MATCH, /contact 303->/thanks with Brevo relay CONTACT queued proven in "
              "railway runtime logs, /open?t=<token> 200 image/gif canonical OPEN line, X-Robots-Tag + per-page noindex, og.png "
              "1200px; render-sweep DOM PASS 0 fails both viewports x2; vision battery 20 shots adjudicated — 14 sheet claims "
              "proven dead by live-DOM measurement (nav overlap 0, cy spread 0 desktop / designed 2-row wrap 390, equal 56px "
              "buttons, no clip, footers in-viewport), 6 map-box blank = proven harness artifact (embed chain 200, pb geo "
              "correct, containers >=340px)); copy " + str(len(words)) + " core words, 2 utm'd links (founder bundle "
              "$249+$39/mo 31d trial, live checkout object 14A14ockBahRdfIcb93ks09), pixel /open?t=" + token + " 200 gif "
              "verified on live demo; America/Chicago recipient-window pass (07:00-17:00 recipient-local, midday CST send); "
              "business age brand_new: anchor = Herald-Citizen business-license listing 'Beehive Nutrition LLC · Eddie Daws' "
              "published 2026-10-05 (press-proxy; brand .com stems unregistered so no domain object exists), grand opening "
              "2026-12-09 2:00-2:30 pm Chamber ribbon-cutting per UCBJ; owner Eddie Daws (also 11 Oak Nutrition Cookeville + "
              "reopened Cookeville Nutrition), daughter Savannah Daws manages BN — all press-sourced; zero invented facts: "
              "address 141b 4th Ave. S. (press + GBP pid + Chamber), menu coverage 'rotating seasonal flavors / shakes / "
              "loaded teas / beauty teas / protein shakes' per UCBJ + Chamber; hours and prices UNVERIFIED -> omitted; shop "
              "publishes no phone -> site carries zero tel: links. Opt-out honored per CAN-SPAM; t2 nudge due 2026-12-08 via "
              "follow-up seat card created at this run's close-out."))
    with open(REG, 'a') as f:
        f.write(json.dumps(entry, ensure_ascii=False) + '\n')

rows = reg_rows()
mine = [r for r in rows if r.get('slug') == slug and r.get('type') == 'pitch']
total_pitch = sum(1 for r in rows if r.get('type') == 'pitch')
line_no = sum(1 for l in open(REG) if l.strip())  # physical registry line of my appended row
if len(mine) != 1:
    print(f'RECOUNT FAIL: {len(mine)} pitch rows for slug — registry needs a human look'); sys.exit(3)

# --- lane.db events mirror row (line = registry PHYSICAL line) + pilot age-tag row
con = sqlite3.connect(P + '/lane.db')
reg_d = datetime.date.fromisoformat(env['reg_date'])
con.execute("""INSERT OR REPLACE INTO events (line,type,feed_id,shop_id,slug,business,email,msg_id,followup_due,date_txt,ts,note)
VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
 (line_no, 'pitch', env['feed_id'], slug, slug,
  env['business'], env['to'], msg_id, env['followup_due'], datetime.date.today().isoformat(),
  int(time.time()),
  'new_prospect v7 pitch (origin card t_70dc5169 send-window run; build banked 11-30 attempt-1): demo 10 pages co-hosted service adac0631 in shell honeyspell-cafe; '
  'email = shop self-published on UCBJ grand-opening article + own FB Page 61594369783095 intro; re-proven at send (case-insensitive full reads; wall=inconclusive not absence); '
  'no-site reconfirmed at dispatch (GBP pid empty website field, brand SERP press-only, no-redirect stem sweep 0 brand+Baxter-NAP; beehivenutrition.com = NameBright broker lander->hugedomains); '
  'TX Herbalife homonym FB 61583284996111 disambiguated, never conflate; _verify+sweep PASS x2, vision battery adjudicated 20 shots (14 claims dead by rect, 6 map-blank harness artifact); '
  'relay CONTACT queued proven in railway logs; founder bundle $249+$39/mo 31d trial; copy ' + str(len(words)) + ' words 2 utm links pixel /open t1; '
  'America/Chicago in-window (midday CST recipient-local send); age brand_new (license listing published 2026-10-05 press-proxy, grand opening 2026-12-09); '
  'zero invented facts (hours/prices unverified->omitted, no phone published); read-back proof uid=' + (hit['uid'] if hit else '?')))
con.commit()
age_days = (datetime.date.today() - reg_d).days
con.execute('INSERT OR REPLACE INTO pilot (slug, arm, email, msg_id, token, pitched_ts, nudge_due, mature_on, reg_date, reg_source, age_days, age_tag, status, substantive, notes) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
    (slug, env['subject_arm'], env['to'], msg_id, token,
     datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
     env['followup_due'], env['mature_on'], env['reg_date'],
     env['age_reg_source'], age_days, env['age_tag'],
     'pending', 0, 'new_prospect v7 (pilot coin sha256(slug)%2 odd); brand_new cohort (Baxter TN nutrition cafe next to Tee Up; license listing published 2026-10-05 press-proxy, grand opening 2026-12-09 per UCBJ; family of Eddie Daws: 11 Oak + Cookeville Nutrition, Savannah manager); inbox = shop self-published UCBJ article email (0 prior businesses); t2 seat drives 2026-12-08; teardown after ladder completes'))
con.commit()
prow = con.execute('select slug, arm, nudge_due, mature_on, age_days, age_tag, status from pilot where slug=?', (slug,)).fetchone()
erow = con.execute('select line, type, slug, msg_id, followup_due from events where line=?', (line_no,)).fetchone()
con.close()

# --- close-out tz seed (idempotent; per-site inline gate passing is NOT proof shop_tz seeded)
seed = subprocess.run(['python3', '/Users/rleon/.hermes/profiles/websites/skills/websites-pitch/scripts/tz_gate.py',
                       'set', '--slug', slug, '--tz', 'America/Chicago',
                       '--source', '141b 4th Ave. S., Baxter, TN 38544 (verified: UCBJ article + Herald-Citizen license + Nominatim)'], capture_output=True, text=True)
print('TZ SEED:', seed.stdout.strip() or seed.stderr.strip())

print(f'REGISTRY OK | slug pitch rows={len(mine)} | lane-wide pitch total = {total_pitch}')
print('EVENTS MIRROR ROW:', erow)
print('PILOT ROW:', prow)
print(json.dumps({'msg_id': msg_id, 'to': env['to'], 'subject': subject, 'pitch_total': total_pitch,
                  'followup_due': env['followup_due'], 'registry_line': line_no, 'words': len(words)}, ensure_ascii=False))
