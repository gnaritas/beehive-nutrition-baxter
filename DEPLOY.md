# DEPLOY — Beehive Nutrition (Baxter TN) — beehive-nutrition-baxter

Live since 2026-12-01 (07:00Z). Facts-only launch-week site; owner pitch held to recipient window (see pitch pack below).

| Item | Value |
|---|---|
| Preview | https://beehive-nutrition-baxter-demo.up.railway.app (noindex meta every page) |
| Railway | co-hosted service `adac0631-b681-4c8c-8e3a-bdb5ddea3029` inside dead-shell project honeyspell-cafe `5be9a2cb-4597-48ed-9368-e8fb587aa71b`, env production `f96cf84f-dc58-422f-af76-fa6d5e9e79e1` (account project cap; teardown = serviceDelete ONLY) |
| Domain | `2d4b2557-8f0f-4421-83ec-36f6b75d362e` → renamed `beehive-nutrition-baxter-demo` (canonical/OG/sitemap pre-pinned to -demo; no re-pin needed) |
| Deploy | deployment `637a971f-b105-47f0-bda5-c91044a8c924` SUCCESS (railway up -d -y -s, RAILPACK per railway.json) |
| Git | github.com/gnaritas/beehive-nutrition-baxter (PUBLIC), branch main |
| Healthz | /healthz 200 body `beehive-nutrition-baxter site listening on :8080` |
| Form relay | POST /contact → 303 /thanks; Brevo v3 HTTP relay (`htmlContent`), BREVO_API_KEY set via --stdin substring-extract (xkeysib..); log proof `CONTACT "141b 4th Ave S, Baxter, TN 38544" ok:1 mail_status:queued` (messageId `2e787857-b600-4b4f-a5e6-0227e06e116e`, 2026-12-01 probe) |
| Funnel | /open pixel 200 image/gif 43B (sha-identical fleet pixel); OPEN line proven `OPEN beehive-nutrition-baxter {"t":"probe"...}`; utm_-carrying GETs log CLICK (URLSearchParams parse — no req.query) |
| Parity | live==local sha256 MATCH on all 10 pages + style.css + og.png (12 checks, 2026-12-01) |
| Gates | check_facts OK (13 files, zero tel links — shop publishes NO phone), OG OK (ink 0.160, h1 104px), _verify.py PASS fail=[] warn=[]; render sweep 10 pages × 2 viewports: DOM gates RESULT PASS fails=[]; vision battery (OpenRouter gemini-flash, 20 shots): 14 sheet claims ALL died under live-DOM measurement (nav overlap 0 pairs, cy spread 0 desktop, 2-row wrap by design at 390, buttons equal 56px/13px/2px-solid, menu dividers equal-width, story timeline no clip, footer ink inside viewport, 404 h1 centered) + 6 MAP-BLANK = proven harness artifact (embed chain 200 → google.com/maps/embed pb=`141b+4th+Ave+S,+Baxter,+TN+38544`, containers 565/340/1030px, eager, title attr set) — RENDER-SWEEP PASS |
| Copy | facts-only: grand opening Wed Dec 9 2026 2:00–2:30 pm Chamber ribbon-cutting, loaded teas / beauty teas / protein shakes / seasonal rotation, family story (11 Oak + Cookeville Nutrition), email-only contact beehivebaxtertn@gmail.com; NO phone/hours/prices published → none on site; zero builder tokens; zero external resource loads except map iframe |
| Env | shop America/Chicago (seeded lane.db shop_tz, source 141b 4th Ave S Baxter TN 38544) |
| Pitch | pitch-draft.md = v7 arm (`Website demo for Beehive Nutrition`), arm_slot sha256(slug)=ea1bfea0…→1→v7, brand_new age tag (license press-proxy 2026-10-05). Send script `_pitch_beehive.send.py` + `_pitch_beehive.envelope.json` staged; founder bundle $249+$39/mo (31d trial) link 14A14ockBahRdfIcb93ks09; utm/pixel token beehive-nutrition-baxter-t1. t1 send fires in recipient window (scheduled park carries SCHEDULED_UNTIL) — registry append at send time, t2 seat + pilot row at send close-out. |

## Repin rule
Pages bake canonical/og:url/sitemap to `beehive-nutrition-baxter-demo.up.railway.app` — a future service-domain rename must re-pin public/ + generator, re-verify, redeploy.

## Sources (facts on site)
ucbjournal.com grand-opening article (owner/manager/menu/address/opening event/email), herald-citizen.com license listing (LLC/owner/published 2026-10-05), FB Page 61594369783095 (category/followers/email/coming-soon), IG @beehivebaxtertn (handle live), Nominatim (geo 36.1542188,-85.6391609), Verisign RDAP + HTTP sweep (no-site evidence, broker-lander ruling on beehivenutrition.com).
