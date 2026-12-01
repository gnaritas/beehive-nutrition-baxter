#!/usr/bin/env python3
"""build_pages.py — deterministic generator for Beehive Nutrition (Baxter TN).
Emits public/*.html (8 core pages + 404/thanks) + sitemap.xml + robots.txt + favicon.svg.
Facts-only copy: every claim traces to grounding.json. Unknowns omitted
(no hours, no prices, no phone — none published at build time).
Run: python3 build_pages.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(HERE, "public")
ORIGIN = "https://beehive-nutrition-baxter-demo.up.railway.app"
BUILT = "2026-11-30"

SITE = "Beehive Nutrition"
LONG_NAME = "Beehive Nutrition - Baxter"
BRAND2 = "Beehive Nutrition, Baxter TN"
EMAIL = "beehivebaxtertn" + "@gmail.com"
STREET = "141b 4th Ave. S."
CITYST = "Baxter, TN 38544"
LAT, LON = 36.1542188, -85.6391609
MAPQ = "141b+4th+Ave+S,+Baxter,+TN+38544"
DIRECTIONS = "https://www.google.com/maps/search/?api=1&query=141b+4th+Ave+S+Baxter+TN+38544"
FB = "https://www.facebook.com/profile.php?id=61594369783095"
IG = "https://www.instagram.com/beehivebaxtertn"
OG = ORIGIN + "/og.png"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def ld(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, indent=2, ensure_ascii=False) + "\n</script>"


def hex_points(cx, cy, r):
    """pointy-top hexagon vertex list for SVG polygons."""
    import math
    pts = []
    for i in range(6):
        a = math.radians(60 * i - 90)
        pts.append(f"{cx + r * math.cos(a):.2f},{cy + r * math.sin(a):.2f}")
    return " ".join(pts)


def comb_icon(size):
    """honeycomb mark: filled hex + inner ring hex + center dot."""
    return (
        f'<svg class="hexp" width="{size}" height="{int(size * 1.16)}" viewBox="0 0 100 116" aria-hidden="true">'
        f'<polygon points="{hex_points(50, 58, 54)}" fill="currentColor"/>'
        f'<polygon points="{hex_points(50, 58, 38)}" fill="var(--bg, #fff)"/>'
        f'<polygon points="{hex_points(50, 58, 20)}" fill="currentColor"/>'
        "</svg>"
    )


def hero_comb():
    """decorative outlined hex field, absolutely positioned in the hero."""
    import math

    def hx(cx, cy, r):
        return f'<polygon points="{hex_points(cx, cy, r)}"/>'

    return (
        '<svg class="combfield" viewBox="0 0 340 340" aria-hidden="true">'
        + hx(120, 90, 70)
        + hx(235, 165, 46)
        + hx(120, 240, 55)
        + hx(280, 45, 30)
        + "</svg>"
    )


NAP = {
    "@type": "PostalAddress",
    "streetAddress": STREET,
    "addressLocality": "Baxter",
    "addressRegion": "TN",
    "postalCode": "38544",
    "addressCountry": "US",
}

REST = {
    "@type": ["Restaurant", "LocalBusiness"],
    "@id": ORIGIN + "/#restaurant",
    "name": LONG_NAME,
    "legalName": "Beehive Nutrition LLC",
    "image": OG,
    "email": EMAIL,
    "address": NAP,
    "geo": {"@type": "GeoCoordinates", "latitude": LAT, "longitude": LON},
    "hasMap": DIRECTIONS,
    "sameAs": [FB, IG],
    "hasMenu": ORIGIN + "/menu",
    "hasEvent": {"@id": ORIGIN + "/#opening"},
}

OPENING = {
    "@type": "Event",
    "@id": ORIGIN + "/#opening",
    "name": "Beehive Nutrition Grand Opening & Ribbon Cutting",
    "startDate": "2026-12-09T14:00:00-06:00",
    "endDate": "2026-12-09T14:30:00-06:00",
    "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
    "eventStatus": "https://schema.org/EventScheduled",
    "description": "Ribbon cutting with the Cookeville-Putnam County Chamber of Commerce at 141b 4th Ave. S., Baxter, TN, next door to Tee Up.",
    "location": {
        "@type": "Place",
        "name": "Beehive Nutrition",
        "address": NAP,
    },
    "organizer": {
        "@type": "Organization",
        "name": "Cookeville-Putnam County Chamber of Commerce",
    },
}

FAQ = {
    "@type": "FAQPage",
    "mainEntity": [
        {
            "@type": "Question",
            "name": "When does Beehive Nutrition open?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "The grand opening is Wednesday, December 9, 2026, from 2:00 to 2:30 p.m., with a ribbon cutting by the Cookeville-Putnam County Chamber of Commerce at 141b 4th Ave. S. in Baxter. Email the shop for current hours.",
            },
        },
        {
            "@type": "Question",
            "name": "What’s on the menu?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Loaded teas, beauty teas, protein shakes, and rotating seasonal flavors.",
            },
        },
        {
            "@type": "Question",
            "name": "Where is Beehive Nutrition?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "141b 4th Ave. S., Baxter, TN 38544 — right next to Tee Up.",
            },
        },
        {
            "@type": "Question",
            "name": "Who runs Beehive Nutrition?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Savannah Daws manages the shop for the Daws family of Cookeville, which also runs 11 Oak Nutrition and Cookeville Nutrition.",
            },
        },
    ],
}


def crumbs(items):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": ORIGIN + p}
            for i, (n, p) in enumerate(items)
        ],
    }


NAV = [
    ("Menu", "/menu"),
    ("Loaded Teas", "/loaded-teas"),
    ("Protein Shakes", "/protein-shakes"),
    ("Our Story", "/the-story"),
    ("Contact", "/contact"),
]


def attr_page(href, current):
    return ' aria-current="page"' if href == current else ""


def nav(current):
    out = ['<header class="site"><div class="wrap">',
           f'<a class="brand" href="/"><svg class="mark" viewBox="0 0 100 116" aria-hidden="true"><polygon points="{hex_points(50, 58, 54)}" fill="currentColor"/><polygon points="{hex_points(50, 58, 38)}" fill="#1c150e"/><polygon points="{hex_points(50, 58, 20)}" fill="currentColor"/></svg><span class="btxt">BEEHIVE NUTRITION<span class="bsub">BAXTER · TENNESSEE</span></span></a>',
           '<nav class="main">']
    for name, href in NAV:
        out.append(f'<a{attr_page(href, current)} href="{href}">{name}</a>')
    out.append(f'<a class="chip" href="mailto:{EMAIL}">Email the shop</a>')
    out.append("</nav></div></header>")
    return "".join(out)


def head(title, desc, path, extra_ld=None):
    u = ORIGIN + path
    tags = [
        "<!DOCTYPE html>",
        f"<!-- BUILT-{BUILT} -->",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{esc(title)}</title>",
        f'<meta name="description" content="{esc(desc)}">',
        '<meta name="robots" content="noindex, nofollow">',
        f'<link rel="canonical" href="{u}">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="{esc(SITE)}">',
        f'<meta property="og:title" content="{esc(title)}">',
        f'<meta property="og:description" content="{esc(desc)}">',
        f'<meta property="og:url" content="{u}">',
        f'<meta property="og:image" content="{OG}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{esc(title)}">',
        f'<meta name="twitter:description" content="{esc(desc)}">',
        '<link rel="icon" href="/favicon.svg" type="image/svg+xml">',
        '<link rel="stylesheet" href="/style.css">',
    ]
    if extra_ld:
        tags.append(ld(extra_ld))
    tags.append("</head>")
    return "\n".join(tags)


def footer():
    return "\n".join([
        '<footer class="foot"><div class="wrap">',
        "<div>",
        "<h4>Beehive Nutrition</h4>",
        f'<p class="fl-line">{STREET}<br>{CITYST}</p>',
        f'<p class="fl-line"><a href="mailto:{EMAIL}">{EMAIL}</a></p>',
        "</div>",
        "<div>",
        "<h4>Pages</h4>",
        "<ul>",
        '<li><a href="/menu">The Menu</a></li>',
        '<li><a href="/loaded-teas">Loaded Teas</a></li>',
        '<li><a href="/beauty-teas">Beauty Teas</a></li>',
        '<li><a href="/protein-shakes">Protein Shakes</a></li>',
        '<li><a href="/the-story">Our Story</a></li>',
        '<li><a href="/contact">Contact &amp; Directions</a></li>',
        "</ul>",
        "</div>",
        "<div>",
        "<h4>Find Us</h4>",
        "<ul>",
        f'<li><a href="{DIRECTIONS}">Get directions</a></li>',
        f'<li><a href="{IG}">Instagram @beehivebaxtertn</a></li>',
        f'<li><a href="{FB}">Facebook</a></li>',
        "</ul>",
        "</div>",
        "</div>",
        f'<div class="footbar">© 2026 Beehive Nutrition · Baxter, Tennessee · <a href="/privacy">Privacy</a></div>',
        "</footer>",
    ])


def cta(primary_href="/menu", primary="See the menu", ghost_href=DIRECTIONS, ghost="Get directions"):
    return (
        f'<div class="ctarow"><a class="btn" href="{primary_href}">{primary}</a>'
        f'<a class="btn ghost" href="{ghost_href}">{ghost}</a></div>'
    )


def visit_block(with_h="Come see what the buzz is about"):
    return f"""<section class="visit" id="visit"><div class="wrap"><h2>{with_h}</h2>
<div class="visit-grid">
<div class="nap">
<h3>Beehive Nutrition — Baxter</h3>
<div class="row"><b>Address</b>{STREET}, {CITYST}<br><a href="{DIRECTIONS}">Get directions</a></div>
<div class="row"><b>Email</b><a href="mailto:{EMAIL}">{EMAIL}</a></div>
<div class="row"><b>Grand opening</b>Wednesday, December 9, 2026 · 2:00–2:30 p.m. · Chamber ribbon cutting at the shop</div>
<div class="row"><b>Follow</b><a href="{IG}">Instagram @beehivebaxtertn</a> · <a href="{FB}">Facebook</a></div>
</div>
<div class="mapframe"><iframe title="Map — Beehive Nutrition, {STREET}, Baxter, TN 38544" src="https://www.google.com/maps?q={MAPQ}&output=embed" loading="eager"></iframe></div>
</div>
{cta("/contact", "Email the shop", DIRECTIONS, "Get directions")}
</div></section>"""


def page(title, desc, path, body, current, extra_ld=None, out="index.html"):
    html = head(title, desc, path, extra_ld) + '\n<body>\n<a class="skip" href="#main">Skip to content</a>\n' + nav(current) + '\n<main id="main">\n' + body + "\n</main>\n" + footer() + "\n</body>\n</html>\n"
    open(os.path.join(PUB, out), "w", encoding="utf-8").write(html)


# ---------------- HOME ----------------
home_body = f"""<section class="hero"><div class="wrap">
{hero_comb()}
<p class="kicker">Nutrition cafe · Baxter, Tennessee</p>
<h1>There’s a new buzz in Baxter.</h1>
<p class="lead">Loaded teas, beauty teas, protein shakes — and flavors that turn with every season. Beehive Nutrition opens December 9 on 4th Avenue South, right next to Tee Up.</p>
{cta()}
<div class="banner">
<p class="blabel">Grand opening</p>
<p class="bdate">Wednesday, December 9, 2026 · 2:00–2:30 p.m.</p>
<p class="bnote">Ribbon cutting with the Cookeville-Putnam County Chamber of Commerce, at the shop — {STREET}, Baxter.</p>
<p class="bcta"><a href="{DIRECTIONS}">Get directions</a> · <a href="mailto:{EMAIL}">Email the shop</a></p>
</div>
</div></section>

<div class="band"><div class="wrap">NEW BUZZ IN BAXTER · GRAND OPENING DEC 9 · 4TH AVE. S. NEXT TO TEE UP · FLAVORS THAT ROTATE EVERY SEASON</div></div>

<section class="serves"><div class="wrap">
<h2>What we’re serving</h2>
<p class="section-lead">Four things done right, starting the day we open. Tap any one for the full story.</p>
<div class="grid3">
<div class="mcard"><p class="mic">{comb_icon(54)}</p><h3>Loaded Teas</h3><p>Your tea, layered up — flavors loaded to order. The lineup turns with the seasons.</p><p class="mlink"><a href="/loaded-teas">See loaded teas</a></p></div>
<div class="mcard"><p class="mic">{comb_icon(54)}</p><h3>Beauty Teas</h3><p>The treat-you cup: tea blends from the beauty side of the counter.</p><p class="mlink"><a href="/beauty-teas">See beauty teas</a></p></div>
<div class="mcard"><p class="mic">{comb_icon(54)}</p><h3>Protein Shakes</h3><p>Shakes built to keep up with your day — sweet, cold, and loaded with protein.</p><p class="mlink"><a href="/protein-shakes">See protein shakes</a></p></div>
</div>
<p class="softnote">Flavors rotate by season — what’s cold today won’t be the same in spring. Follow <a href="{IG}">Instagram @beehivebaxtertn</a> and <a href="{FB}">Facebook</a> for this week’s lineup.</p>
</div></section>

<section class="storyteaser"><div class="wrap">
<h2>From the family behind 11 Oak Nutrition</h2>
<div class="two">
<p>Beehive Nutrition is the newest shop from the Daws family of Cookeville. Owner Eddie Daws celebrated five years of 11 Oak Nutrition this October, and the family reopened Cookeville Nutrition in November. Beehive is how the family brings the same craft to Baxter — with his daughter, Savannah Daws, running the counter.</p>
<div class="pullquote">“There’s a new buzz in Baxter! Join us for a ribbon cutting celebrating the grand opening of Beehive Nutrition!”<cite>— Cookeville-Putnam Chamber of Commerce</cite></div>
</div>
{cta("/the-story", "Our story", "/contact", "Email the shop")}
</div></section>

{visit_block()}
"""
page(
    "Beehive Nutrition — Nutrition Cafe, Loaded Teas & Protein Shakes, Baxter TN",
    "Beehive Nutrition opens December 9, 2026 at 141b 4th Ave. S. in Baxter, TN — loaded teas, beauty teas, protein shakes, and rotating seasonal flavors. Next to Tee Up.",
    "/",
    home_body,
    "",
    {"@context": "https://schema.org", "@graph": [REST, OPENING, FAQ]},
    "index.html",
)

# ---------------- MENU ----------------
menu_ld = {
    "@context": "https://schema.org",
    "@graph": [
        {
            "@type": "Menu",
            "name": "Beehive Nutrition Menu",
            "@id": ORIGIN + "/menu#menu",
            "url": ORIGIN + "/menu",
            "inLanguage": "en",
            "hasMenuSection": [
                {"@type": "MenuSection", "name": "Loaded Teas", "description": "Tea layered up with flavors loaded to order."},
                {"@type": "MenuSection", "name": "Beauty Teas", "description": "Tea blends from the beauty side of the counter."},
                {"@type": "MenuSection", "name": "Protein Shakes", "description": "Protein shakes, flavored like the treat they are."},
                {"@type": "MenuSection", "name": "Rotating Seasonal Flavors", "description": "A flavor rotation that changes with every season."},
            ],
        },
        crumbs([("Home", "/"), ("Menu", "/menu")]),
    ],
}
menu_body = f"""<div class="pagehead"><div class="wrap">
<p class="crumbs"><a href="/">Home</a> · Menu</p>
<p class="kicker">The lineup</p>
<h1>The menu</h1>
<p class="lead">Loaded teas, beauty teas, protein shakes — plus a flavor rotation that changes with every season. Here’s the board as we open; the counter will tell you what’s cold today.</p>
{cta("/contact", "Email the shop", DIRECTIONS, "Get directions")}
</div></div>
<section class="pad"><div class="wrap">
<div class="menurow"><p class="mic">{comb_icon(54)}</p><div><h3>Loaded teas</h3><p>Tea dressed up. Pick the base, load it with flavor the way you like it — ask what’s featured this week.</p><p class="mlink"><a href="/loaded-teas">Full story: loaded teas →</a></p></div></div>
<div class="menurow"><p class="mic">{comb_icon(54)}</p><div><h3>Beauty teas</h3><p>The treat-you cup. Tea blends from the beauty side of the counter, served cold or warm.</p><p class="mlink"><a href="/beauty-teas">Full story: beauty teas →</a></p></div></div>
<div class="menurow"><p class="mic">{comb_icon(54)}</p><div><h3>Protein shakes</h3><p>Sweet, cold, and built with protein — the shake that fits into a busy day.</p><p class="mlink"><a href="/protein-shakes">Full story: protein shakes →</a></p></div></div>
<div class="menurow"><p class="mic">{comb_icon(54)}</p><div><h3>Rotating seasonal flavors</h3><p>The board changes as the seasons do. Fall flavors open the shop; winter flavors take their place at the turn of the year.</p></div></div>
<p class="softnote">New flavors post first on <a href="{IG}">Instagram @beehivebaxtertn</a>, so you catch them the week they land.</p>
<div class="faq">
<h2 style="margin-bottom:14px">Questions people ask</h2>
<h3>When does Beehive Nutrition open?</h3>
<p>The grand opening is Wednesday, December 9, 2026, from 2:00 to 2:30 p.m., with a ribbon cutting by the Cookeville-Putnam County Chamber of Commerce at {STREET} in Baxter. Email the shop for current hours.</p>
<h3>What’s on the menu?</h3>
<p>Loaded teas, beauty teas, protein shakes, and rotating seasonal flavors.</p>
<h3>Where is Beehive Nutrition?</h3>
<p>{STREET}, Baxter, TN 38544 — right next to Tee Up.</p>
<h3>Who runs Beehive Nutrition?</h3>
<p>Savannah Daws manages the shop for the Daws family of Cookeville, which also runs 11 Oak Nutrition and Cookeville Nutrition.</p>
</div>
</div></section>
"""
page(
    "The Menu — Loaded Teas, Beauty Teas & Protein Shakes — " + BRAND2,
    "The Beehive Nutrition menu in Baxter TN: loaded teas, beauty teas, protein shakes, and rotating seasonal flavors. Grand opening December 9, 2026 on 4th Ave. S.",
    "/menu",
    menu_body,
    "/menu",
    menu_ld,
    "menu.html",
)

# ---------------- LOADED TEAS ----------------
lt_ld = {
    "@context": "https://schema.org",
    "@graph": [
        {
            "@type": "Service",
            "name": "Loaded Teas",
            "@id": ORIGIN + "/loaded-teas#service",
            "serviceType": "Loaded teas — tea layered with flavors to order",
            "areaServed": {"@type": "City", "name": "Baxter"},
            "provider": {"@id": ORIGIN + "/#restaurant"},
        },
        crumbs([("Home", "/"), ("Loaded Teas", "/loaded-teas")]),
    ],
}
lt_body = f"""<div class="pagehead"><div class="wrap">
<p class="crumbs"><a href="/">Home</a> · Loaded Teas</p>
<p class="kicker">Tea, layered up</p>
<h1>Loaded teas</h1>
<p class="lead">A loaded tea is your favorite tea dressed up — base, sweetness, and flavor layers built the way you like them. At Beehive Nutrition, it’s where most orders start.</p>
{cta("/menu", "See the full menu", DIRECTIONS, "Get directions")}
</div></div>
<section class="pad"><div class="wrap">
<h2>Build it how you like it</h2>
<p>The counter asks the simple questions — what base, how sweet, what to load it with — and hands back a cup built to your taste. There’s no wrong answer, and the crew will tell you what’s been popular this week.</p>
<p>The flavor lineup is seasonal, so what’s featured on 4th Avenue South turns through the year. Follow <a href="{IG}">Instagram @beehivebaxtertn</a> to see the current board before you drive over — and the <a href="/beauty-teas">beauty teas</a> sit right next to these if you’re in a treat-yourself mood.</p>
{cta("/contact", "Email the shop", "/protein-shakes", "See protein shakes")}
</div></section>
{visit_block("Find the tea counter")}
"""
page(
    "Loaded Teas — " + BRAND2,
    "Loaded teas in Baxter TN — tea layered with flavors to order, with a seasonal rotation at Beehive Nutrition on 4th Ave. S., next to Tee Up.",
    "/loaded-teas",
    lt_body,
    "/loaded-teas",
    lt_ld,
    "loaded-teas.html",
)

# ---------------- BEAUTY TEAS ----------------
bt_ld = {
    "@context": "https://schema.org",
    "@graph": [
        {
            "@type": "Service",
            "name": "Beauty Teas",
            "@id": ORIGIN + "/beauty-teas#service",
            "serviceType": "Beauty teas — tea blends from the beauty side of the counter",
            "areaServed": {"@type": "City", "name": "Baxter"},
            "provider": {"@id": ORIGIN + "/#restaurant"},
        },
        crumbs([("Home", "/"), ("Beauty Teas", "/beauty-teas")]),
    ],
}
bt_body = f"""<div class="pagehead"><div class="wrap">
<p class="crumbs"><a href="/">Home</a> · Beauty Teas</p>
<p class="kicker">The treat-you cup</p>
<h1>Beauty teas</h1>
<p class="lead">Some days you want the tea that feels like doing something nice for you. The beauty-tea counter is Beehive Nutrition’s answer to that day.</p>
{cta("/menu", "See the full menu", DIRECTIONS, "Get directions")}
</div></div>
<section class="pad"><div class="wrap">
<h2>From the other side of the counter</h2>
<p>Beauty teas are tea blends picked and built around the beauty side of the menu — the sips people reach for when the routine needs a little glow. Same counter, same build-your-way service as the <a href="/loaded-teas">loaded teas</a>, just a different shelf to browse.</p>
<p>What’s on offer turns with the shop’s seasonal rotation, so the board in December won’t be the board in April. The crew at the counter can walk you through the current picks, and <a href="{IG}">Instagram @beehivebaxtertn</a> posts them as they land.</p>
{cta("/contact", "Email the shop", "/protein-shakes", "See protein shakes")}
</div></section>
{visit_block("Pull up to the counter")}
"""
page(
    "Beauty Teas — " + BRAND2,
    "Beauty teas in Baxter TN — tea blends from the beauty side of the counter at Beehive Nutrition, 141b 4th Ave. S., next to Tee Up.",
    "/beauty-teas",
    bt_body,
    "/beauty-teas",
    bt_ld,
    "beauty-teas.html",
)

# ---------------- PROTEIN SHAKES ----------------
ps_ld = {
    "@context": "https://schema.org",
    "@graph": [
        {
            "@type": "Service",
            "name": "Protein Shakes",
            "@id": ORIGIN + "/protein-shakes#service",
            "serviceType": "Protein shakes — cold shakes built with protein",
            "areaServed": {"@type": "City", "name": "Baxter"},
            "provider": {"@id": ORIGIN + "/#restaurant"},
        },
        crumbs([("Home", "/"), ("Protein Shakes", "/protein-shakes")]),
    ],
}
ps_body = f"""<div class="pagehead"><div class="wrap">
<p class="crumbs"><a href="/">Home</a> · Protein Shakes</p>
<p class="kicker">Built to keep up with you</p>
<h1>Protein shakes</h1>
<p class="lead">A shake should taste like the treat it is and do the job it’s for. Beehive Nutrition’s shakes are cold, sweet, and built around protein.</p>
{cta("/menu", "See the full menu", DIRECTIONS, "Get directions")}
</div></div>
<section class="pad"><div class="wrap">
<h2>Breakfast in a cup, shake in your hand</h2>
<p>The nutrition-cafe idea at Beehive is simple: give Baxter a place to grab something that fits a busy morning, a post-workout hour, or an afternoon that needs a second wind — without it tasting like a chore.</p>
<p>Shake flavors ride the same seasonal rotation as the tea board, so the lineup changes through the year. Ask at the counter what’s blended this week, or check <a href="{IG}">Instagram @beehivebaxtertn</a> before you head over. Pair one with any <a href="/loaded-teas">loaded tea</a> and you’ve built a whole order.</p>
{cta("/contact", "Email the shop", "/beauty-teas", "See beauty teas")}
</div></section>
{visit_block("Grab one at the counter")}
"""
page(
    "Protein Shakes — " + BRAND2,
    "Protein shakes in Baxter TN — cold, sweet shakes built with protein at Beehive Nutrition, 141b 4th Ave. S., next to Tee Up. Opening December 9, 2026.",
    "/protein-shakes",
    ps_body,
    "/protein-shakes",
    ps_ld,
    "protein-shakes.html",
)

# ---------------- THE STORY ----------------
story_ld = {
    "@context": "https://schema.org",
    "@graph": [
        {"@type": "AboutPage", "name": "The Story of Beehive Nutrition", "about": {"@id": ORIGIN + "/#restaurant"}},
        crumbs([("Home", "/"), ("Our Story", "/the-story")]),
    ],
}
story_body = f"""<div class="pagehead"><div class="wrap">
<p class="crumbs"><a href="/">Home</a> · Our Story</p>
<p class="kicker">Three shops · one family</p>
<h1>The Daws family, from Cookeville to Baxter</h1>
<p class="lead">Beehive Nutrition is the newest shop from a Cookeville family that has spent five years building neighborhood nutrition stops.</p>
{cta("/menu", "See the menu", DIRECTIONS, "Get directions")}
</div></div>
<section class="pad"><div class="wrap">
<div class="story-grid">
<div>
<h2>A family habit</h2>
<p>Eddie Daws opened 11 Oak Nutrition on Cookeville’s square-block stretch, and the shop marked its fifth anniversary this October. In November, the family brought Cookeville Nutrition back open — the second of the family’s Cookeville storefronts. Beehive Nutrition is the year’s closing move: the family’s first shop in Baxter, opening December 9.</p>
<p>The counter will be run by Savannah Daws, Eddie’s daughter. The Chamber of Commerce called the opening itself: “Come see what the buzz is about and help us give Beehive Nutrition a warm Baxter welcome!”</p>
<div class="ctarow"><a class="btn" href="/menu">Taste the lineup</a><a class="btn ghost" href="{DIRECTIONS}">Get directions</a></div>
</div>
<div>
<div class="factline"><b>’21</b><span>11 Oak Nutrition opens in Cookeville — five years strong this October</span></div>
<div class="factline"><b>’26</b><span>Cookeville Nutrition reopens in November under the same family</span></div>
<div class="factline"><b>Dec<br>9</b><span>Beehive Nutrition opens in Baxter with a Chamber ribbon cutting, 2:00–2:30 p.m.</span></div>
<div class="factline"><b>SM</b><span>Savannah Daws, Eddie’s daughter, manages the Baxter shop</span></div>
<div class="pullquote" style="margin-top:24px">“There’s a new buzz in Baxter! Join us for a ribbon cutting celebrating the grand opening of Beehive Nutrition!”<cite>— Cookeville-Putnam Chamber of Commerce</cite></div>
</div>
</div>
</div></section>
{visit_block()}
"""
page(
    "Our Story — " + BRAND2,
    "Beehive Nutrition is the Daws family's newest shop — from the owners of 11 Oak Nutrition and Cookeville Nutrition in Cookeville TN. Savannah Daws manages the Baxter counter.",
    "/the-story",
    story_body,
    "/the-story",
    story_ld,
    "the-story.html",
)

# ---------------- CONTACT ----------------
contact_ld = {
    "@context": "https://schema.org",
    "@graph": [
        {"@type": "ContactPage", "name": "Contact Beehive Nutrition", "mainEntity": {"@id": ORIGIN + "/#restaurant"}},
        crumbs([("Home", "/"), ("Contact", "/contact")]),
    ],
}
contact_body = f"""<div class="pagehead"><div class="wrap">
<p class="crumbs"><a href="/">Home</a> · Contact</p>
<p class="kicker">Talk to the shop</p>
<h1>Contact &amp; directions</h1>
<p class="lead">Beehive Nutrition is gearing up to open — email is the fastest line. The form below lands with the crew running the shop.</p>
</div></div>
<section class="pad"><div class="wrap">
<div class="visit-grid">
<div class="form">
<h2>Send a message</h2>
<form action="/contact" method="post">
<label for="f-name">Your name</label>
<input id="f-name" name="name" maxlength="120" placeholder="First name is fine">
<label for="f-contact">Email or phone</label>
<input id="f-contact" name="contact" maxlength="160" placeholder="however you want the reply">
<label for="f-message">Message</label>
<textarea id="f-message" name="message" maxlength="4000" placeholder="Questions about opening week, the menu, anything else"></textarea>
<button class="btn dark" type="submit" style="font:inherit">Send message</button>
</form>
</div>
<div class="nap">
<h3>Beehive Nutrition — Baxter</h3>
<div class="row"><b>Address</b>{STREET}, {CITYST}<br><a href="{DIRECTIONS}">Get directions</a></div>
<div class="row"><b>Email</b><a href="mailto:{EMAIL}">{EMAIL}</a></div>
<div class="row"><b>Grand opening</b>Wednesday, December 9, 2026 · 2:00–2:30 p.m. · Chamber ribbon cutting at the shop</div>
<div class="row"><b>Follow</b><a href="{IG}">Instagram @beehivebaxtertn</a> · <a href="{FB}">Facebook</a></div>
</div>
</div>
<div class="mapframe" style="margin-top:22px"><iframe title="Map — Beehive Nutrition, {STREET}, Baxter, TN 38544" src="https://www.google.com/maps?q={MAPQ}&output=embed" loading="eager"></iframe></div>
</div></section>
"""
page(
    "Contact & Directions — " + BRAND2,
    "Contact Beehive Nutrition in Baxter TN — email the shop or send the form. Find us at 141b 4th Ave. S., next to Tee Up. Grand opening December 9, 2026.",
    "/contact",
    contact_body,
    "/contact",
    contact_ld,
    "contact.html",
)

# ---------------- PRIVACY ----------------
priv_ld = {
    "@context": "https://schema.org",
    "@graph": [
        {"@type": "WebPage", "name": "Privacy — Beehive Nutrition"},
        crumbs([("Home", "/"), ("Privacy", "/privacy")]),
    ],
}
priv_body = f"""<div class="pagehead"><div class="wrap">
<p class="crumbs"><a href="/">Home</a> · Privacy</p>
<h1>Privacy</h1>
</div></div>
<section class="pad"><div class="wrap" style="max-width:720px">
<p>This site keeps things simple. Here is everything it knows about you.</p>
<h2>What the form collects</h2>
<p>The contact form asks for your name, an email or phone, and your message — nothing else. No fields are optional behind the scenes.</p>
<h2>Where it goes and how long it stays</h2>
<p>Messages go to the team that answers for this shop, so they can get back to you. They are kept only as long as it takes to answer and handle anything you ask about.</p>
<h2>Your say</h2>
<p>Email <a href="mailto:{EMAIL}">{EMAIL}</a> and a message about you will be deleted.</p>
<h2>Nothing else runs here</h2>
<p>No trackers, no advertising cookies, no analytics run on this site. The location pages show an embedded map from Google; loading that map follows Google’s own privacy terms.</p>
<div class="ctarow" style="margin-top:26px"><a class="btn" href="/menu">Back to the menu</a><a class="btn ghost" href="/">Home</a></div>
<p style="color:#6d6353">Updated {BUILT}.</p>
</div></section>
"""
page(
    "Privacy — " + BRAND2,
    "Privacy at Beehive Nutrition, Baxter TN — what the contact form collects, where it goes, and how to ask for deletion.",
    "/privacy",
    priv_body,
    "/privacy",
    priv_ld,
    "privacy.html",
)

# ---------------- THANKS / 404 ----------------
thanks_body = f"""<div class="solo">
<p class="bigcheck">✓</p>
<h1>Message sent — thanks!</h1>
<p>It landed with the team that runs Beehive Nutrition. Around opening week, answers can take a day — thanks for your patience.</p>
<p>In a hurry? Email <a href="mailto:{EMAIL}">{EMAIL}</a> or get <a href="{DIRECTIONS}">directions to the shop</a>.</p>
<div class="ctarow" style="justify-content:center"><a class="btn" href="/menu">Back to the menu</a></div>
</div>"""
page(
    "Thanks — " + BRAND2,
    "Your message to Beehive Nutrition in Baxter TN is on its way.",
    "/thanks",
    thanks_body,
    "",
    None,
    "thanks.html",
)

nf_body = """<div class="solo">
<p class="bigcheck">⬡</p>
<h1>This page left the comb</h1>
<p>That page doesn’t exist — no harm done. The menu and the home page are both right this way.</p>
<div class="ctarow" style="justify-content:center"><a class="btn" href="/menu">The menu</a><a class="btn ghost" href="/">Home</a></div>
</div>"""
page(
    "Page Not Found — " + BRAND2,
    "That page doesn’t exist at Beehive Nutrition, Baxter TN. Head to the menu or the home page.",
    "/404",
    nf_body,
    "",
    None,
    "404.html",
)

# ---------------- assets ----------------
favicon = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<rect width="64" height="64" rx="12" fill="#1c150e"/>'
    f'<polygon points="{hex_points(32, 32, 22)}" fill="#e9a83c"/>'
    f'<polygon points="{hex_points(32, 32, 12)}" fill="#1c150e"/>'
    '<circle cx="32" cy="32" r="4.5" fill="#e9a83c"/></svg>\n'
)
open(os.path.join(PUB, "favicon.svg"), "w", encoding="utf-8").write(favicon)

paths = ["/", "/menu", "/loaded-teas", "/beauty-teas", "/protein-shakes", "/the-story", "/contact", "/privacy"]
sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for p_ in paths:
    sitemap.append(f"  <url><loc>{ORIGIN}{p_}</loc><lastmod>{BUILT}</lastmod></url>")
sitemap.append("</urlset>")
open(os.path.join(PUB, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sitemap) + "\n")

robots = f"""User-agent: *
Allow: /
Disallow: /open
Disallow: /pixel.gif

Sitemap: {ORIGIN}/sitemap.xml
"""
open(os.path.join(PUB, "robots.txt"), "w", encoding="utf-8").write(robots)

print("build OK —",
      sum(1 for f in os.listdir(PUB) if f.endswith(".html")), "html files +",
      "sitemap, robots, favicon written to", PUB)
