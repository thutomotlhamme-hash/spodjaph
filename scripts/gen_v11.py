"""Generate the Spodja v11 public pages.

Each booking page keeps its original <form> (and, for Grad House, the
package summary and live package container) byte-for-byte, so the booking,
WhatsApp and payment scripts keep working. Only the page chrome around the
forms is rebuilt.
"""
import html, re, sys
from pathlib import Path

SRC = Path(sys.argv[1])  # original upload (read)
ROOT = Path(sys.argv[2])  # repo (write)

NAV = [
    ("/graduation/", "Graduation"),
    ("/weddings/", "Weddings"),
    ("/events/", "Events", [("/events/matric-dance/", "Matric dance"), ("/events/birthday/", "Birthday"),
                            ("/events/baby-shower/", "Baby shower"), ("/events/celebrations/", "Other celebrations")]),
    ("/portraits/", "Portraits"),
    ("/brands/", "Brands"),
    ("/book/", "The Book"),
]
WHATSAPP = "27625683235"


def read(rel):
    return (SRC / rel).read_text()


def head(title, description, preload=None):
    pre = f'<link rel="preload" as="image" href="{preload}" fetchpriority="high"/>' if preload else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"/>
<meta name="theme-color" content="#edcdc2"/>
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}"/>
<meta property="og:title" content="{html.escape(title)}"/>
<meta property="og:description" content="{html.escape(description)}"/>
<link rel="icon" type="image/png" href="/assets/icons/spodja-192.png"/>
<link rel="apple-touch-icon" href="/assets/icons/spodja-192.png"/>
<link rel="manifest" href="/manifest.webmanifest"/>
<link rel="preload" as="font" type="font/woff2" href="/assets/fonts/fraunces-latin-opsz-normal.woff2" crossorigin/>
{pre}
<script>document.documentElement.classList.add('js')</script>
<link rel="stylesheet" href="/assets/v12.css"/>
</head>"""


def topbar(active):
    cur = ' aria-current="page"'
    def item(n):
        h, t = n[0], n[1]
        if len(n) < 3:
            return f'<a href="{h}"{cur if h == active else ""}>{t}</a>'
        # A dropdown that works by tap on phones (no hover needed) and without JS.
        subs = "".join(f'<a href="{sh}"{cur if sh == active else ""}>{st}</a>' for sh, st in [(h, f"All {t.lower()}")] + n[2])
        here = ' data-here=""' if active.startswith(h) else ""
        return f'<details class="nav-drop"{here}><summary>{t}</summary><div class="nav-sub">{subs}</div></details>'
    links = "".join(item(n) for n in NAV)
    return f"""<header class="topbar">
  <a class="brand" href="/" aria-label="Spodja PH home"><span class="s-logo"><img class="s-logo-white" src="/assets/branding/spodja-logo-white.png" alt="Spodja PH"/><img class="s-logo-accent" src="/assets/branding/spodja-logo-accent.png" alt="" aria-hidden="true"/></span></a>
  <nav class="nav" aria-label="Main">{links}<a class="s-nav-cta" href="/client/">Your gallery</a></nav>
  <button class="menu" type="button" aria-label="Open menu" aria-expanded="false">☰</button>
</header>"""


def footer():
    links = "".join(f'<a href="{n[0]}">{n[1]}</a>' for n in NAV)
    return f"""<footer class="s-foot">
  <div class="s-foot-inner">
    <p class="s-foot-statement">Photographs for the days you will want to <em>remember exactly.</em></p>
    <div class="s-foot-row">
      <a href="/" aria-label="Spodja PH home"><img src="/assets/branding/spodja-logo-white.png" alt="Spodja PH"/></a>
      <nav aria-label="Footer">{links}<a href="/client/">Your gallery</a><a href="https://wa.me/{WHATSAPP}" target="_blank" rel="noopener">WhatsApp</a></nav>
      <small>© <span data-year>2026</span> Spodja PH · Photography &amp; film · Gauteng</small>
    </div>
  </div>
</footer>"""


def page(body_page, title, description, active, main, scripts, preload=None):
    tags = "".join(f'<script src="{s}" defer></script>' for s in scripts)
    return f"""{head(title, description, preload)}
<body data-page="{body_page}">
{topbar(active)}
<main>
{main}
</main>
{footer()}
{tags}
</body>
</html>
"""


HD = "/assets/portfolio/hd/"
WEB = "/assets/portfolio/web/"  # 1400px copies for page photos; HD stays for full-screen viewing


def web(src):
    return src.replace("/portfolio/hd/", "/portfolio/web/")

SLIDES = {
    "home": ["_DSC2179.jpg", "_DSC0396copy(3).jpg", "_DSC0336copy(3).jpg", "IMG_7556(1).JPG"],
    "graduation": ["grad-house-1.jpg", "grad-house-5.jpg", "grad-house-8.jpg", "grad-house-10.jpg", "grad-house-7.jpg"],
    "weddings": ["wedding-lane-1.jpg", "wedding-lane-5.jpg", "wedding-lane-3.jpg", "wedding-lane-6.jpg"],
    "portraits": ["portrait-room-1.jpg", "portrait-room-5.jpg", "portrait-room-4.jpg", "portrait-room-6.jpg"],
    "events": ["matric-1.jpg", "baby-shower-1.jpg", "birthday-3.jpg", "_DSC2151.jpg"],
    "brands": ["_DSC0334copy(3).jpg", "_DSC0336copy(3).jpg", "_DSC2181.jpg", "_DSC0396copy(3).jpg"],
}
# "The work" strips: HD only (the original low-res uploads look soft on big screens)
WORK = {
    "events": ["_DSC2179.jpg", "matric-1.jpg", "birthday-4.jpg", "baby-shower-1.jpg", "matric-2.jpg"],
    "brands": ["_DSC0334copy(3).jpg", "_DSC0279copy(3).jpg", "_DSC0336copy(3).jpg", "_DSC0313copy(3).jpg", "_DSC0319copy(3).jpg"],
}


def hero(img, eyebrow, h1, lede, primary, secondary=None, pos="50% 28%", slides=None):
    if slides:
        img = WEB + slides[0]
    img = web(img)
    data = f' data-slides="{"|".join(WEB + x for x in slides)}"' if slides else ""
    sec = f'<a class="s-btn s-btn-ghost" href="{secondary[0]}">{secondary[1]}</a>' if secondary else ""
    return f"""<section class="s-hero"{data}>
  <img src="{img}" alt="" fetchpriority="high" style="object-position:{pos}"/>
  <div class="s-hero-copy">
    <span class="s-eyebrow">{eyebrow}</span>
    <h1 class="s-display">{h1}</h1>
    <p class="s-lede">{lede}</p>
    <div class="s-actions"><a class="s-btn s-btn-red" href="{primary[0]}">{primary[1]}</a>{sec}</div>
  </div>
</section>"""


def work(imgs, heading, link=("/book/", "Open The Book")):
    figs = "".join(f'<figure class="s-photo"><img src="{web(src)}" alt="Spodja PH photograph" loading="lazy" decoding="async"/></figure>' for src in imgs[:5])
    return f"""<section class="s-bay" id="work">
  <div class="s-head s-rise"><div><span class="s-eyebrow">The work</span><h2 class="s-h2">{heading}</h2></div><a class="s-link" href="{link[0]}">{link[1]}</a></div>
  <div class="s-wrap s-work s-stagger">{figs}</div>
</section>"""


def extract(pattern, s, what):
    m = re.search(pattern, s, re.S)
    if not m:
        raise SystemExit(f"could not find {what}")
    return m.group(0)


def h1_of(s):
    inner = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S).group(1)
    inner = re.sub(r'<span class="outline">(.*?)</span>', r"<em>\1</em>", inner)
    return inner


WA_NOTE = "Prefer to chat first? Book on WhatsApp and we’ll confirm your date and send a secure payment link."


def dedupe_picks(form):
    """When every card in a package group repeats the same price note or 'Includes' line, say it once under the group."""
    def group(m):
        cards = re.findall(r'<div class="package-pick">.*?</label></div>', m.group(1))
        if len(cards) < 2:
            return m.group(0)
        inc = {re.search(r'<em class="package-includes">(.*?)</em>', c).group(1) if 'package-includes' in c else None for c in cards}
        price = {re.search(r'<strong>(.*?)</strong>', c).group(1) if '<strong>' in c else None for c in cards}
        shared = []
        if len(price) == 1 and None not in price and "R" not in next(iter(price)):
            shared.append(next(iter(price)))
            cards = [re.sub(r'<strong>.*?</strong>', '', c) for c in cards]
        if len(inc) == 1 and None not in inc:
            shared.append(next(iter(inc)))
            cards = [re.sub(r'<em class="package-includes">.*?</em>', '', c) for c in cards]
        if not shared:
            return m.group(0)
        return f'<div class="package-picks">{"".join(cards)}</div><p class="s-picks-note">{" · ".join(shared)}</p>'
    return re.sub(r'<div class="package-picks">((?:<div class="package-pick">.*?</label></div>)+)</div>', group, form)


def choices(form, grad=False, quote=False):
    """Two clear ways to book: pay now through Yoco, or confirm on WhatsApp first."""
    pay = "Pay &amp; reserve my time →" if grad else "Send my brief →" if quote else "Pay &amp; book →"
    note = "We’ll reply with a quote and a secure payment link. Prefer to talk it through? Book on WhatsApp." if quote else ("Pay securely by card, Apple Pay or Google Pay through Yoco to lock in your time. " if grad
            else "Pay a 50% deposit or the full amount securely by card, Apple Pay or Google Pay through Yoco. ") + WA_NOTE
    block = (f'<div class="s-choice">{{submit}}'
             f'<button class="s-btn s-btn-wa" type="button" data-whatsapp-book>Book on WhatsApp</button></div>'
             f'<p class="s-choice-note">{note}</p>')
    if grad:
        form, n = re.subn(r'(<button class="btn btn-dark" id="reserve" type="submit">)Continue on WhatsApp →</button>(<div class="hold" id="hold-box"></div>)<p class="helper">.*?</p>',
                          lambda m: block.replace("{submit}", m.group(1) + pay + "</button>") + m.group(2), form, flags=re.S)
    else:
        form = re.sub(r'<div class="flow-note">.*?</div>', "", form, count=1, flags=re.S)
        form, n = re.subn(r'(<button class="btn btn-dark[^"]*" type="submit">)Continue on WhatsApp →</button>',
                          lambda m: block.replace("{submit}", m.group(1) + pay + "</button>"), form)
    if n != 1:
        raise SystemExit("booking choices: submit button not found")
    return form


# ---------------------------------------------------------------- weddings booking
# Proof shown next to the price. Add real items only; empty lists render nothing.
REVIEWS = []  # e.g. dict(quote="…", name="Lerato & Tumi", event="Traditional wedding, Mahikeng", photo="/assets/…jpg")
FILMS = []    # e.g. dict(src="/assets/films/…mp4", poster="/assets/…jpg", title="Ceremony film", place="")  # place is optional; leave it empty to show no location
FULL_GALLERY = ""  # link to one complete wedding gallery, e.g. "/gallery/?code=…"


def rand(cents):
    r = cents // 100
    return ("−" if r < 0 else "") + "R" + f"{abs(r):,}"


# Travel is free within about 60 km of Pretoria. Beyond that R5 per km for the round trip, rounded to R500;
# anything closer to Mahikeng is a flat R1,500. Distances are rough: check them.
TRAVEL = [
    ("Pretoria and Johannesburg: free", 0, ["Pretoria", "Centurion", "Midrand", "Johannesburg", "Sandton", "Randburg", "Roodepoort",
                                              "Kempton Park", "Germiston", "Boksburg", "Benoni", "Soshanguve", "Mabopane", "Ga-Rankuwa",
                                              "Hammanskraal", "Hartbeespoort", "Brits", "Bronkhorstspruit", "Cullinan"]),
    ("A little further: R500", 50000, ["Soweto", "Krugersdorp", "Randfontein", "Springs", "Alberton", "Vereeniging", "Vanderbijlpark", "Rustenburg"]),
    ("Further: R1,000", 100000, ["Potchefstroom", "Carletonville", "Fochville", "Sun City / Mogwase"]),
    ("Closer to Mahikeng: R1,500", 150000, ["Mahikeng / Mmabatho", "Lichtenburg", "Zeerust", "Itsoseng", "Coligny", "Delareyville",
                                            "Klerksdorp", "Orkney", "Stilfontein", "Vryburg", "Groot Marico"]),
]

USB = dict(id="usb", title="Keepsake USB", note="All your photos and films in a gift box · worth R350", free=True)
PRINTS = dict(id="prints", title="Prints", note="Framed prints, canvas or a welcome board", quote=True)

BOOKINGS = {
    "weddings": dict(
        prefix="w", addon_prefix="wedding", deposit=25, default="celebration", step1="Pick your wedding", submit="Secure my date →",
        promise="<b>Photos in 3 days. Film and reel in 7.</b> On every wedding.",
        packages=[
            dict(key="vow", offer="wedding-vow-2027", name="The Vow", cents=745000, fit="A traditional day or a smaller wedding",
                 items=["6 hours", "300+ edited photos", "Full ceremony + speeches film", "Highlight reel"]),
            dict(key="celebration", offer="wedding-celebration-2027", name="The Celebration", cents=1195000, fit="The full white wedding",
                 badge="Recommended", includes="drone", free_travel=True,
                 items=["10 hours", "500+ edited photos", "Full ceremony + speeches film", "Highlight reel", "Drone",
                        "Free travel in Gauteng and North West"]),
            dict(key="legacy", offer="wedding-legacy-2027", name="The Legacy", cents=1895000, fit="Traditional day and white wedding",
                 includes="drone prewed book", free_travel=True,
                 items=["Both days: 4 + 10 hours", "800+ edited photos", "Ceremony film and reel for each day", "Drone on both days",
                        "Pre-wedding shoot", "Premium photo book", "Free travel in Gauteng and North West"]),
            dict(key="custom", offer="wedding-custom-2027", name="Build your own", cents=495000, fit="A lobola day, or your own mix", own=True,
                 items=["4 hours", "200+ edited photos", "Full ceremony film", "Highlight reel"]),
        ],
        hours=dict(cents=150000, max=4, key="wedding-extra-hour"),
        toggles=[
            dict(id="photos-only", title="Photos only", note="No video: drops the ceremony film and reel", cents=-150000, key="wedding-photos-only", only="custom"),
            dict(id="lobola", title="Lobola negotiations", note="The early-morning arrival, greetings and the celebration after", cents=150000,
                 key="wedding-lobola-negotiations", only="custom vow legacy",
                 ask=dict(label="<b>What time do you need us there?</b> Lobola days often start early, so tell us when to arrive. "
                                "What we photograph inside the negotiation room is up to the families.", type="time", name="event_time", suffix="arrive by")),
            dict(id="drone", title="Drone", note="Aerial shots of the venue and the day", cents=230000, key="wedding-drone"),
            dict(id="prewed", title="Pre-wedding shoot", note="Photos for your welcome board, prints and décor on the day", cents=150000, key="wedding-prewedding-shoot"),
            dict(id="second", title="Second photographer", note="Two angles on every big moment", cents=250000, key="wedding-second-photographer"),
            dict(id="film", title="Highlight film, 3 to 5 minutes", note="A cinematic story of the day, set to music", cents=250000, key="wedding-highlight-film"),
            dict(id="book", title="Premium photo book", note="Printed and bound, delivered to your door", cents=239900, key="wedding-premium-book"),
            dict(id="swap", title="Can't make a pre-wedding shoot?", note="Swap it for a R1,500 print credit", label="Swap", only="legacy", swaps="prewed",
                 value="Swap pre-wedding shoot for R1,500 print credit"),
            dict(PRINTS, title="Prints for the day", note="Welcome board, framed prints, signing board"),
            USB,
        ],
        where="Venue", where_hint="Venue name, or the family home's area", date="Wedding date",
        brief="Timing, the programme, family moments we must capture, venue rules.",
    ),
    "events": dict(
        prefix="e", addon_prefix="event", deposit=50, default="showtell", step1="Pick your package", submit="Secure my date →",
        types=[("matric-dance", "Matric dance", "matric-1.jpg"), ("birthday", "Birthday", "birthday-4.jpg"),
               ("baby-shower", "Baby shower", "baby-shower-1.jpg"), ("celebration", "Another celebration", "_DSC2181.jpg")],
        packages=[
            dict(key="lite", offer="event-lite-2027", name="The Lite Story", cents=180000, fit="The key moments of a smaller celebration",
                 items=["1 hour", "30 edited photos", "15-second reel"]),
            dict(key="showtell", offer="event-showtell-2027", name="The Show & Tell", cents=350000, fit="Arrivals, people, details and the main moments",
                 badge="Recommended", items=["2 hours", "60 edited photos", "45-second reel"]),
            dict(key="stopper", offer="event-stopper-2027", name="The Show Stopper", cents=650000, fit="The whole event, start to finish",
                 includes="drone", items=["4 hours", "120 edited photos", "60-second reel", "Drone"]),
        ],
        hours=dict(cents=120000, max=4, key="event-extra-hour"),
        toggles=[
            dict(id="drone", title="Drone", note="Aerial shots of the arrival and the venue", cents=230000, key="event-drone"),
            dict(id="second", title="Second photographer", note="Two angles on every big moment", cents=250000, key="event-second-photographer"),
            dict(id="book", title="Premium photo book", note="Printed and bound, delivered to your door", cents=239900, key="event-premium-book"),
            PRINTS, USB,
        ],
        time=True, where="Venue", where_hint="Venue name or area", date="Event date",
        brief="The programme, who must be in photos, the moments we must not miss.",
    ),
    "portraits": dict(
        prefix="p", addon_prefix="portrait", deposit=50, default="silver", types_q="What kind of portrait?", step1="Pick your session", submit="Book my session →",
        types=[("personal", "Personal", "portrait-room-1.jpg"), ("couples", "Couples", "portrait-room-5.jpg"),
               ("professional", "Professional", "portrait-room-4.jpg")],
        packages=[
            dict(key="bronze", offer="portrait-bronze", name="Bronze", cents=150000, fit="A focused, polished session",
                 items=["30 minutes", "10 edited photos", "1 look, 1 location"]),
            dict(key="silver", offer="portrait-silver", name="Silver", cents=240000, fit="More time, looks and variety", badge="Recommended",
                 includes="reel", items=["60 minutes", "15 edited photos", "Up to 2 looks", "15-second reel"]),
            dict(key="gold", offer="portrait-gold", name="Gold", cents=380000, fit="The full portrait story",
                 includes="reel", items=["90 minutes", "25 edited photos", "Up to 3 looks, 2 locations", "30-second reel"]),
        ],
        toggles=[
            dict(id="reel", title="Short reel", note="A 15-second reel of your session", cents=35000, key="portrait-short-reel"),
            dict(id="looks", title="Extra look", note="Another outfit or setup", quote=True),
            PRINTS, USB,
        ],
        where="Location", where_hint="Studio, home, office or outdoor spot", date="Session date",
        brief="What the photos are for, the look you want, anything we should know.",
    ),
}


def booking_form(service, fixed=None, brief=None):
    """fixed=(key, label) locks the celebration type, for pages that are already about one event."""
    c = BOOKINGS[service]
    px = c["prefix"]
    def card(p):
        badge = f'<span class="w-badge">{p["badge"]}</span>' if p.get("badge") else ""
        lis = "".join(f"<li>{html.escape(x)}</li>" for x in p["items"])
        price = ("from " if p.get("own") else "") + rand(p["cents"])
        attrs = (f' data-offer-key="{p["offer"]}" data-price-cents="{p["cents"]}" data-pkg="{p["key"]}" data-includes="{p.get("includes", "")}"'
                 + (' data-free-travel="1"' if p.get("free_travel") else "") + (' data-own="1"' if p.get("own") else "")
                 + (" checked" if p["key"] == c["default"] else ""))
        return (f'<div class="package-pick w-pkg{" w-pkg-own" if p.get("own") else ""}">'
                f'<input id="{px}-{p["key"]}" name="package_pick" type="radio" value="{html.escape(p["name"])} · {rand(p["cents"])}"{attrs}/>'
                f'<label for="{px}-{p["key"]}">{badge}<b>{html.escape(p["name"])}</b><small>{p["fit"]}</small>'
                f'<strong>{price}</strong><ul class="w-list">{lis}</ul></label></div>')

    def toggle(t):
        only = f' data-only="{t["only"]}"' if t.get("only") else ""
        swaps = f' data-swaps="{t["swaps"]}"' if t.get("swaps") else ""
        if t.get("free"):
            inp, price, cls = f'<input type="checkbox" name="coverage_needs" value="{t["title"]} (free)" checked/>', "FREE", " w-free"
        elif t.get("quote") or t.get("label"):
            value = t.get("value") or f'{t["title"]} (price on WhatsApp)'
            inp, price, cls = f'<input type="checkbox" name="coverage_needs" value="{html.escape(value)}"/>', t.get("label", "We'll quote"), ""
        else:
            cents = t["cents"]
            inp = (f'<input type="checkbox" name="coverage_needs" value="{t["title"]} · {rand(cents)}"'
                   f' data-addon-key="{t["key"]}" data-addon-price-cents="{cents}"/>')
            price, cls = ("+" if cents > 0 else "") + rand(cents), ""
        out = (f'<label class="w-toggle{cls}" data-toggle="{t["id"]}"{only}{swaps}>{inp}<span class="w-switch" aria-hidden="true"></span>'
               f'<span class="w-toggle-text"><b>{t["title"]}</b><small>{t["note"]}</small></span>'
               f'<span class="w-toggle-price" data-price-label>{price}</span></label>')
        if t.get("ask"):
            a = t["ask"]
            out += (f'<div class="w-reveal" data-reveal="{t["id"]}"><label for="{px}-{t["id"]}-ask">{a["label"]}</label>'
                    f'<input id="{px}-{t["id"]}-ask" name="{a["name"]}" type="{a["type"]}" data-reveal-for="{t["id"]}" data-suffix="{a["suffix"]}"/></div>')
        return out

    hours = ""
    if c.get("hours"):
        h = c["hours"]
        hours = (f'<div class="w-toggle w-stepper" data-toggle="hours" data-hour-cents="{h["cents"]}" data-max="{h["max"]}">'
                 f'<span class="w-switch w-switch-n" aria-hidden="true" data-hours-badge>+0</span>'
                 f'<span class="w-toggle-text"><b>Extra hours</b><small>{rand(h["cents"])} an hour</small></span>'
                 f'<span class="w-step-btns"><button type="button" data-step="-1" aria-label="One hour less">−</button><output data-hours>0</output>'
                 f'<button type="button" data-step="1" aria-label="One hour more">+</button></span></div>'
                 + "".join(f'<input type="checkbox" hidden name="coverage_needs" value="Extra hour ({n})" data-addon-key="{h["key"]}-{n}"'
                           f' data-addon-price-cents="{h["cents"]}" data-extra-hour/>' for n in range(1, h["max"] + 1)))
    types = ""
    if fixed:
        types = f'<input type="radio" name="event_type" value="{fixed[0]}" data-label="{fixed[1]}" checked hidden/>'
    elif c.get("types"):
        tiles = "".join(f'<label class="w-type"><input type="radio" name="event_type" value="{k}" data-label="{v}"{" checked" if i == 0 else ""}/>'
                        f'<img src="{WEB}{img}" alt="" loading="lazy" decoding="async"/><span>{v}</span></label>'
                        for i, (k, v, img) in enumerate(c["types"]))
        types = f'<fieldset class="w-step"><legend><span>1</span> {c.get("types_q", "What are we celebrating?")}</legend><div class="w-types">{tiles}</div></fieldset>'
    n = 2 if types and not fixed else 1
    opts = "".join(f'<optgroup label="{g}">' + "".join(f'<option data-fee-cents="{fee}">{t}</option>' for t in towns) + "</optgroup>"
                   for g, fee, towns in TRAVEL)
    time = (f'<div class="field"><label for="{px}-time">Start time</label><input id="{px}-time" name="event_time" required="" type="time"/></div>'
            if c.get("time") else "")
    first = c["packages"][[p["key"] for p in c["packages"]].index(c["default"])]
    deposit = f'<b data-deposit>{rand(round(first["cents"] * c["deposit"] / 10000) * 100)}</b> secures your date ({c["deposit"]}%).'
    deposit += " Pay the rest in up to 3 instalments, settled two weeks before the day." if c["deposit"] < 50 else " Pay the rest before the day."
    promise = f'<p class="w-promise">{c["promise"]}</p>' if c.get("promise") else ""
    return f"""<form class="journey-form w-form" data-enquiry-form="" data-booking-form="" data-service="{service}" data-deposit-pct="{c['deposit']}" data-addon-prefix="{c['addon_prefix']}"><input name="service_type" type="hidden" value="{service}"/><input name="client_type" type="hidden" value="{c['default']}"/><input name="budget_range" type="hidden" value="{html.escape(first['name'])} · {rand(first['cents'])}"/>
{promise}{types}
<fieldset class="w-step"><legend><span>{n}</span> {c['step1']}</legend>
<div class="package-picks w-pkgs">{"".join(card(p) for p in c["packages"])}</div>
<p class="w-nudge" data-nudge hidden></p></fieldset>
<fieldset class="w-step"><legend><span>{n + 1}</span> Make it yours</legend>
<div class="w-toggles">{hours}{"".join(toggle(t) for t in c["toggles"])}</div></fieldset>
<fieldset class="w-step"><legend><span>{n + 2}</span> When and where</legend>
<div class="field-grid"><div class="field"><label for="{px}-date">{c['date']}</label><input id="{px}-date" name="shoot_date" required="" type="date"/></div>{time}
<div class="field"><label for="{px}-town">Town</label><select id="{px}-town" name="city" required=""><option value="" disabled selected>Choose the town</option>{opts}<optgroup label="Somewhere else"><option data-fee-cents="-1">Somewhere else</option></optgroup></select></div>
<div class="field full"><label for="{px}-venue">{c['where']}</label><input id="{px}-venue" name="venue" required="" placeholder="{c['where_hint']}"/></div></div>
<input type="checkbox" hidden name="coverage_needs" value="" data-addon-key="" data-addon-price-cents="0" data-travel/>
<p class="w-travel" data-travel-note>Choose the town to see travel.</p></fieldset>
<fieldset class="w-step"><legend><span>{n + 3}</span> Your details</legend>
<div class="field-grid"><div class="field"><label for="{px}-name">Your name</label><input id="{px}-name" autocomplete="name" name="contact_name" required=""/></div><div class="field"><label for="{px}-phone">Phone</label><input id="{px}-phone" autocomplete="tel" inputmode="tel" name="contact_phone" required=""/></div><div class="field full"><label for="{px}-email">Email</label><input id="{px}-email" autocomplete="email" name="contact_email" required="" type="email"/></div><div class="field full"><label for="{px}-brief">Anything we should know?</label><textarea id="{px}-brief" name="brief" placeholder="{brief or c['brief']}"></textarea></div><div class="honeypot"><label>Website<input autocomplete="off" name="website" tabindex="-1"/></label></div></div></fieldset>
<div class="w-total" aria-live="polite"><dl data-lines></dl><div class="w-total-row"><span>Total</span><strong data-total>{rand(first['cents'])}</strong></div><p class="w-deposit">{deposit}</p></div>
<div aria-live="polite" class="status"></div>
<div class="s-choice"><button class="btn btn-dark" type="submit">{c['submit']}</button><button class="s-btn s-btn-wa" type="button" data-whatsapp-book>Book on WhatsApp</button></div>
<p class="s-choice-note">Pay by card, Apple Pay or Google Pay through Yoco. Prefer to chat first? Book on WhatsApp and we'll confirm your date and send a secure payment link.</p>
<div class="w-bar" data-bar hidden><span><small>Your total</small><strong data-bar-total>{rand(first['cents'])}</strong><small data-bar-dep></small></span><button type="button" data-bar-go>Review &amp; book</button></div></form>"""


def proof():
    """Reviews and a full gallery link, next to the price. Shows nothing until there is something real to show."""
    if not REVIEWS and not FULL_GALLERY:
        return ""
    def card(r):
        img = f'<img src="{r["photo"]}" alt="" loading="lazy"/>' if r.get("photo") else ""
        return (f'<figure class="w-review">{img}<blockquote>{html.escape(r["quote"])}</blockquote>'
                f'<figcaption><b>{html.escape(r["name"])}</b> · {html.escape(r["event"])}</figcaption></figure>')
    cards = "".join(card(r) for r in REVIEWS[:3])
    link = f'<a class="s-link" href="{FULL_GALLERY}">See one whole wedding, every photo</a>' if FULL_GALLERY else ""
    return f'<div class="w-proof">{cards}{link}</div>'


def films():
    items = "".join(
        f'<figure class="w-film"><video src="{f["src"]}" poster="{f.get("poster", "")}" controls playsinline preload="none"></video>'
        f'<figcaption><b>{html.escape(f["title"])}</b>{" · " + html.escape(f["place"]) if f.get("place") else ""}</figcaption></figure>' for f in FILMS)
    return f"""<section class="s-bay" id="films">
  <div class="s-head s-rise"><div><span class="s-eyebrow">Films</span><h2 class="s-h2">Watch a <em>real day.</em></h2></div><p>The full ceremony film comes with every wedding.</p></div>
  <div class="s-wrap w-films">{items}</div>
</section>"""


# ---------------------------------------------------------------- lanes
LANES = {
    "weddings": dict(
        title="Weddings | Spodja PH", eyebrow="Wedding Lane",
        lede="Lobola, umembeso, traditional and white weddings, photographed and filmed as one family story.",
        hero="/assets/portfolio/hd/wedding-lane-1.jpg", pos="50% 30%",
        work_h="Every part of the day.",
        book_h="Choose your <em>wedding.</em>",
        book_p="Three packages, or build your own from R4,950. Every wedding comes with the full ceremony film, a highlight reel and a free Keepsake USB.",
    ),
    "events": dict(
        title="Events | Spodja PH", eyebrow="Events Avenue",
        lede="Matric dances, birthdays, baby showers and every celebration in between, photographed with care.",
        hero="/assets/portfolio/hd/_DSC2179.jpg", pos="50% 30%",
        work_h="Celebrations, kept.",
        book_h="Plan your <em>event.</em>",
        book_p="Pick the celebration and a package, then switch on the extras you want. Every package has a reel and a free Keepsake USB.",
    ),
    "portraits": dict(
        title="Portraits | Spodja PH", eyebrow="Portrait Room",
        lede="Direction without turning you into somebody else. Personal, couples, lifestyle and professional portraits.",
        hero="/assets/portfolio/hd/portrait-room-1.jpg", pos="50% 22%",
        work_h="You, intentionally.",
        book_h="Book your <em>session.</em>",
        book_p="Pick the kind of portrait and a package, then switch on what you need. Every session comes with a free Keepsake USB.",
    ),
    "brands": dict(
        title="Brands | Spodja PH", eyebrow="Brand Desk",
        lede="Corporate photography, activations and content, built around where the images go after the shoot.",
        hero="/assets/portfolio/hd/_DSC0319copy(3).jpg", pos="50% 25%",
        work_h="Content that works.",
        book_h="Brief us <em>once.</em>",
        book_p="Tell us what the shoot is for, choose the coverage and add deliverables. We reply with a quote and a secure payment link.",
    ),
}

out = {}
for slug, cfg in LANES.items():
    if slug == "events":
        continue  # built below as a hub plus one page per celebration
    s = read(f"{slug}/index.html")
    form = booking_form(slug) if slug in BOOKINGS else choices(dedupe_picks(extract(r"<form\b.*?</form>", s, f"{slug} form")), quote=slug == "brands")
    desc = re.search(r'<meta content="([^"]*)" name="description"', s)
    desc = desc.group(1) if desc else cfg["lede"]
    imgs = list(dict.fromkeys(re.findall(r'src="(/assets/portfolio/[^"]+)"', s)))
    imgs = [i for i in imgs if i != cfg["hero"]] + [cfg["hero"]]
    imgs = [HD + f for f in WORK[slug]] if slug in WORK else [i for i in imgs if "/hd/" in i]
    main = "\n".join([
        hero(cfg["hero"], cfg["eyebrow"], h1_of(s), cfg["lede"], ("#book", "See packages"), ("#work", "See the work"), cfg["pos"], SLIDES[slug]),
        work(imgs, cfg["work_h"]),
        f"""<section class="s-book" id="book">
  <div class="s-head"><div><span class="s-eyebrow">Book</span><h2 class="s-h2">{cfg['book_h']}</h2></div><p>{cfg['book_p']}</p></div>
  {proof() if slug == "weddings" else ""}
  <div class="s-book-card{' w-card' if slug in BOOKINGS else ''}">
{form}
  </div>
</section>""",
    ] + ([films()] if slug == "weddings" and FILMS else []))
    out[f"{slug}/index.html"] = page(slug, cfg["title"], desc, f"/{slug}/", main,
                                     ["/assets/site.js", "/assets/booking.js" if slug in BOOKINGS else "/assets/lane.js", "/assets/whatsapp-launch.js", "/assets/v11.js"], WEB + SLIDES[slug][0])


# ---------------------------------------------------------------- events: a hub of doors + one page per celebration
EVENTS = [
    dict(key="matric-dance", path="matric-dance", label="Matric dance", eyebrow="Matric Dance",
         h1="The arrival.<br/><em>The moment.</em>", door="The car, the dress, the walk in.",
         lede="Getting ready, the car, the walk in and the dance floor. Photos and a reel of the night everyone will talk about.",
         imgs=["matric-1.jpg", "matric-2.jpg", "matric-3.jpg", "matric-4.jpg", "matric-5.jpg", "matric-6.jpg"], pos="50% 22%",
         work_h="Matric nights, <em>kept.</em>", brief="Where getting ready starts, when the car arrives, the venue's photo rules."),
    dict(key="birthday", path="birthday", label="Birthday", eyebrow="Birthdays",
         h1="Your day,<br/><em>your people.</em>", door="The décor, the cake, everyone who came.",
         lede="Milestone birthdays, surprise parties and kids' parties: the décor, the cake, the speeches and everyone who came for you.",
         imgs=["birthday-3.jpg", "birthday-1.jpg", "birthday-4.jpg", "birthday-2.jpg"], pos="50% 25%",
         work_h="Birthdays, <em>kept.</em>", brief="Whose birthday, the programme, any surprise we must be ready for."),
    dict(key="baby-shower", path="baby-shower", label="Baby shower", eyebrow="Baby Showers",
         h1="Before they<br/><em>arrive.</em>", door="The décor, the games, the people waiting.",
         lede="The décor, the games, the gifts and the people waiting to meet your little one, photographed softly.",
         imgs=["baby-shower-1.jpg", "baby-shower-2.jpg", "baby-shower-3.jpg", "baby-shower-4.jpg", "baby-shower-5.jpg", "baby-shower-6.jpg"], pos="50% 25%",
         work_h="Baby showers, <em>kept.</em>", brief="The programme, any reveal or surprise, who must be in photos."),
    dict(key="celebration", path="celebrations", label="Another celebration", nav="Other celebrations", eyebrow="Celebrations",
         h1="If it matters,<br/><em>we'll be there.</em>", door="Anniversaries, engagements, family days.",
         lede="Anniversaries, engagements, unveilings, family days and cultural celebrations. Tell us what we're celebrating and we'll plan it with you.",
         imgs=["_DSC2151.jpg", "_DSC2115.jpg", "_DSC2181.jpg", "_DSC2179.jpg"], pos="50% 20%",
         work_h="Celebrations, <em>kept.</em>", brief="What we're celebrating, the programme, the moments we must not miss."),
]
EV_SCRIPTS = ["/assets/site.js", "/assets/booking.js", "/assets/whatsapp-launch.js", "/assets/v11.js"]
EV_FROM = rand(min(p["cents"] for p in BOOKINGS["events"]["packages"]))


def doors(events, heading, small=False):
    cards = "".join(
        f'<a class="e-door{" e-door-sm" if small else ""}" href="/events/{e["path"]}/"><img src="{WEB}{e["imgs"][0]}" alt="" loading="lazy" decoding="async" style="object-position:{e["pos"]}"/>'
        f'<span class="e-door-copy"><b>{e.get("nav", e["label"])}</b><small>{e["door"]}</small><em>From {EV_FROM} →</em></span></a>' for e in events)
    return f"""<section class="s-bay" id="{'more' if small else 'celebrations'}">
  <div class="s-head s-rise"><div><span class="s-eyebrow">{'More celebrations' if small else 'Choose your celebration'}</span><h2 class="s-h2">{heading}</h2></div></div>
  <div class="s-wrap e-doors{' e-doors-sm' if small else ''}">{cards}</div>
</section>"""


def swipe(imgs, heading):
    figs = "".join(f'<figure class="e-shot"><img src="{WEB}{i}" alt="Spodja PH photograph" loading="lazy" decoding="async"/></figure>' for i in imgs)
    return f"""<section class="s-bay" id="work">
  <div class="s-head s-rise"><div><span class="s-eyebrow">The work</span><h2 class="s-h2">{heading}</h2></div><p class="e-swipe-hint">Swipe to see more →</p></div>
  <div class="e-swipe" tabindex="0" aria-label="Photos">{figs}</div>
</section>"""


ev = LANES["events"]
tiers = "".join(f'<li><b>{html.escape(p["name"])}</b><span>{rand(p["cents"])}</span><small>{" · ".join(p["items"])}</small></li>'
                for p in BOOKINGS["events"]["packages"])
redirect = ("<script>(()=>{const m=" + str({e["key"]: f'/events/{e["path"]}/' for e in EVENTS}).replace("'", '"')
            + ";const j=new URLSearchParams(location.search);const k=j.get('journey')||j.get('type');"
            "if(m[k])location.replace(m[k]+'#book')})()</script>")
main = "\n".join([
    hero(ev["hero"], ev["eyebrow"], "Celebrations,<br/><em>kept.</em>",
         "Matric dances, birthdays, baby showers and every celebration in between. Pick yours to see its photos and book.",
         ("#celebrations", "Choose your celebration"), None, "50% 22%", SLIDES["events"]),
    doors(EVENTS, "What are we <em>celebrating?</em>"),
    f"""<section class="s-bay s-bay-2">
  <div class="s-head s-rise"><div><span class="s-eyebrow">Packages</span><h2 class="s-h2">Same clear prices, <em>every celebration.</em></h2></div><p>Every package has a reel and a free Keepsake USB. Pick your celebration above to book.</p></div>
  <ul class="s-wrap e-tiers">{tiers}</ul>
</section>""",
])
out["events/index.html"] = page("events", ev["title"], "Matric dance, birthday, baby shower and celebration photography and reels by Spodja PH.",
                                "/events/", main, ["/assets/site.js", "/assets/v11.js"], WEB + SLIDES["events"][0]).replace("</head>", redirect + "\n</head>", 1)

for e in EVENTS:
    others = [x for x in EVENTS if x is not e]
    main = "\n".join([
        hero(WEB + e["imgs"][0], e["eyebrow"], e["h1"], e["lede"], ("#book", "See packages"), ("#work", "See photos"), e["pos"], e["imgs"][:4]),
        swipe(e["imgs"], e["work_h"]),
        f"""<section class="s-book" id="book">
  <div class="s-head"><div><span class="s-eyebrow">Book</span><h2 class="s-h2">Book your <em>{"celebration" if e["key"] == "celebration" else e["label"].lower()}.</em></h2></div><p>{ev['book_p'].replace('Pick the celebration and a package', 'Pick a package')}</p></div>
  <div class="s-book-card w-card">
{booking_form("events", (e["key"], e["label"]), e["brief"])}
  </div>
</section>""",
        doors(others, "Planning something <em>else?</em>", small=True),
    ])
    title = f'{e.get("nav", e["label"])} photography | Spodja PH'
    out[f'events/{e["path"]}/index.html'] = page("events", title, e["lede"], f'/events/{e["path"]}/', main, EV_SCRIPTS, WEB + e["imgs"][0])

# ---------------------------------------------------------------- graduation
s = read("graduation/index.html")
form = choices(extract(r'<form class="form reveal" id="grad-form".*?</form>', s, "grad form"), grad=True)
policies = re.findall(r'<article class="policy-card"><strong>(.*?)</strong>(.*?)</article>', s, re.S)
policy_html = "".join(f'<details class="s-policy"><summary>{t}</summary>{body}</details>' for t, body in policies)
gimgs = list(dict.fromkeys(re.findall(r'src="(/assets/portfolio/[^"]+)"', s)))
gdesc = re.search(r'<meta content="([^"]*)" name="description"', s)
main = "\n".join([
    hero("/assets/portfolio/hd/grad-house-1.jpg", "The Grad House", h1_of(s),
         "Choose your session, campus, date and a live time.",
         ("#book", "Book my shoot"), ("#packages", "See packages"), "50% 24%", SLIDES["graduation"]),
    """<section class="s-bay s-bay-2" id="packages">
  <div class="s-head s-rise"><div><span class="s-eyebrow">Packages</span><h2 class="s-h2">Choose your <em>story.</em></h2></div><p>Pick the session that fits your day. Every package comes with a private Spodja gallery for viewing and download.</p></div>
  <div class="package-grid" data-packages><article class="package"><h3>Loading packages…</h3></article></div>
</section>""",
    work(gimgs[1:] + gimgs[:1], "The Grad House look."),
    f"""<section class="s-book" id="book">
  <div class="s-head"><div><span class="s-eyebrow">Book</span><h2 class="s-h2">Book your <em>shoot.</em></h2></div><p>Pick a package, find your campus and choose a live time.</p></div>
  <div class="s-book-wide">
    <aside>
      <div class="summary-box" id="package-summary"><small>Choose a package to see details.</small></div>
      <div>{policy_html}</div>
    </aside>
    <div class="s-book-card" style="width:auto">
{form}
    </div>
  </div>
</section>""",
])
out["graduation/index.html"] = page("graduation", "Graduation | Spodja PH",
                                    gdesc.group(1) if gdesc else "Graduation photography by Spodja PH.",
                                    "/graduation/", main,
                                    ["/assets/site.js", "/assets/grad.js", "/assets/whatsapp-launch.js", "/assets/v11.js"],
                                    "/assets/portfolio/hd/grad-house-1.jpg")

# ---------------------------------------------------------------- the book
s = read("book/index.html")
grid = extract(r'<section class="book-grid".*?</section>', s, "book grid")
lightbox = re.search(r'<dialog[^>]*data-book-lightbox.*?</dialog>', s, re.S)
main = f"""<section class="s-bay" style="padding-top:0">
  <div class="s-page"><span class="s-eyebrow">Portfolio</span><h1 class="s-display">The Book.</h1><p class="s-lede">A selection of Spodja work across graduation, weddings, events and portraits. Tap any photo to view it full screen.</p></div>
  {grid}
</section>
{lightbox.group(0) if lightbox else ''}"""
out["book/index.html"] = page("book", "The Book | Spodja PH", "The Spodja PH portfolio.", "/book/", main,
                              ["/assets/site.js", "/assets/enhance-v10.js", "/assets/v11.js"])

# ---------------------------------------------------------------- home
SERVICES = [
    ("/graduation/", "Graduation", "Campus portraits with live booking times.", "/assets/portfolio/hd/grad-house-1.jpg"),
    ("/weddings/", "Weddings", "Intimate, traditional and full-day coverage.", "/assets/portfolio/hd/wedding-lane-1.jpg"),
    ("/events/", "Events", "Matric dances, birthdays, baby showers and more.", "/assets/portfolio/hd/_DSC2115.jpg"),
    ("/portraits/", "Portraits", "Personal, couples and professional.", "/assets/portfolio/hd/portrait-room-1.jpg"),
    ("/brands/", "Brands", "Corporate, activations and content.", "/assets/portfolio/hd/_DSC0334copy(3).jpg"),
]
tiles = "".join(
    f'<a class="s-tile" href="{h}"><img src="{img}" alt="" loading="lazy" decoding="async"/><div class="s-tile-copy"><h3>{t}</h3><p>{d}</p></div></a>'
    for h, t, d, img in SERVICES
)
main = "\n".join([
    hero("/assets/portfolio/hd/_DSC2179.jpg", "Spodja PH · Photography &amp; film",
         "We capture<br/><em>your story.</em>",
         "Photography for the moments that define you, from graduation and weddings to events, portraits and brands.",
         ("#services", "Book a shoot"), ("/book/", "See the work"), "50% 30%", SLIDES["home"]),
    f"""<section class="s-bay" id="services">
  <div class="s-head s-rise"><div><span class="s-eyebrow">What we shoot</span><h2 class="s-h2">Choose your <em>shoot.</em></h2></div><p>Each one has its own packages and booking, so you only see what applies to you.</p></div>
  <div class="s-wrap s-tiles s-stagger">{tiles}</div>
</section>""",
    work(["/assets/portfolio/hd/_DSC0396copy(3).jpg", "/assets/portfolio/hd/_DSC2181.jpg", "/assets/portfolio/hd/_DSC0336copy(3).jpg",
          "/assets/portfolio/hd/_DSC2151.jpg", "/assets/portfolio/hd/_DSC0281copy(3).jpg"], "Stories made <em>visible.</em>"),
    """<section class="s-bay s-bay-2">
  <div class="s-head s-rise"><div><span class="s-eyebrow">How it works</span><h2 class="s-h2">Three steps. <em>No guesswork.</em></h2></div></div>
  <div class="s-wrap s-steps s-stagger">
    <div class="s-step"><b>01</b><h3>Choose</h3><p>Pick your shoot and a package with clear prices and what's included.</p></div>
    <div class="s-step"><b>02</b><h3>Book</h3><p>Add your date and details, then pay a deposit securely or book on WhatsApp. Either way, your choices come with you.</p></div>
    <div class="s-step"><b>03</b><h3>Receive</h3><p>Your edited photos arrive in a private online gallery to view, download and share.</p></div>
  </div>
</section>""",
    """<section class="s-bay" style="padding-top:0">
  <div class="s-scene s-rise">
    <img src="/assets/portfolio/hd/_DSC2181.jpg" alt="" loading="lazy" decoding="async" style="object-position:50% 40%"/>
    <div class="s-scene-card">
      <span class="s-eyebrow">Your gallery</span>
      <h2 class="s-h2">Already shot with us? <em>Your photos are waiting.</em></h2>
      <a class="s-btn s-btn-ghost" href="/client/">Open your gallery</a>
    </div>
  </div>
</section>""",
])
out["index.html"] = page("home", "Spodja PH — We Capture Your Story",
                         "Spodja PH — photography and visual content for graduation, weddings, events, portraits and brands across Gauteng.",
                         "/", main, ["/assets/site.js", "/assets/v11.js"], "/assets/portfolio/hd/_DSC2179.jpg")

# ---------------------------------------------------------------- payment link (/pay/)
main = """<section class="s-book s-pay">
  <div class="s-pay-card" data-pay>
    <span class="s-eyebrow">Secure payment</span>
    <h1 class="s-h2" data-pay-title>Loading your payment…</h1>
    <p class="s-pay-desc" data-pay-desc></p>
    <dl class="s-pay-meta" data-pay-meta hidden>
      <div><dt>Amount</dt><dd class="s-pay-amount" data-pay-amount></dd></div>
      <div><dt>Reference</dt><dd data-pay-ref></dd></div>
    </dl>
    <div aria-live="polite" class="status" data-pay-status></div>
    <button class="s-btn s-btn-red s-pay-btn" type="button" data-pay-btn hidden>Pay securely →</button>
    <p class="s-pay-fine">Card, Apple Pay and Google Pay, processed by Yoco. Spodja PH never sees or stores your card details.</p>
    <p class="s-pay-help">Questions about this payment? <a href="https://wa.me/""" + WHATSAPP + """" target="_blank" rel="noopener">Message us on WhatsApp</a>.</p>
  </div>
</section>"""
out["pay/index.html"] = page("pay", "Secure payment | Spodja PH", "Pay your Spodja PH booking securely.", "", main,
                             ["/assets/site.js", "/assets/pay.js"]).replace("<head>", '<head>\n<meta name="robots" content="noindex"/>', 1)

# ---------------------------------------------------------------- your gallery (/client/)
main = """<section class="s-access">
  <div class="s-access-copy">
    <span class="s-eyebrow">Private delivery</span>
    <h1 class="s-display">Your story, <em>kept beautifully.</em></h1>
    <p class="s-lede">Open your private gallery to view, favourite, share and download the photographs we made together.</p>
    <div class="s-access-strip" aria-hidden="true">
      <img src="/assets/portfolio/hd/wedding-lane-3.jpg" alt="" loading="lazy"/>
      <img src="/assets/portfolio/hd/grad-house-5.jpg" alt="" loading="lazy"/>
      <img src="/assets/portfolio/hd/portrait-room-4.jpg" alt="" loading="lazy"/>
    </div>
  </div>
  <section class="s-access-card" aria-label="Open your client gallery">
    <h2>Welcome back.</h2>
    <form id="gallery-access-form">
      <label>Gallery code<input autocomplete="off" id="gallery-code" placeholder="e.g. SPD-XXXX" required/></label>
      <label>Your name<input autocomplete="name" id="gallery-name" placeholder="Your name"/></label>
      <label>Email<input autocomplete="email" id="gallery-email" placeholder="you@example.com" type="email"/></label>
      <label class="marketing-opt"><input id="gallery-marketing" type="checkbox"/> Keep me in the loop for future Spodja sessions and offers.</label>
      <button class="s-btn s-btn-dark" type="submit">Open gallery →</button>
      <p aria-live="polite" class="access-status" id="gallery-access-status"></p>
    </form>
    <details><summary>Preview the gallery experience</summary><p>Enter <strong>SPODJA-DEMO</strong> as the code to explore a private gallery made from real Spodja work.</p></details>
  </section>
</section>"""
out["client/index.html"] = page("client", "Your Gallery | Spodja PH", "Open your private Spodja PH client gallery.", "/client/", main,
                                ["/assets/site.js", "/assets/gallery-access.js", "/assets/v11.js"]).replace("<head>", '<head>\n<meta name="robots" content="noindex"/>', 1)

# ---------------------------------------------------------------- checkout (/payment/, /success/)
# Their markup is driven by payment.js / success.js, so it is carried across untouched.
for rel, script, title in [("payment/index.html", "/assets/payment.js", "Secure payment | Spodja PH"),
                           ("success/index.html", "/assets/success.js", "Booking confirmed | Spodja PH")]:
    cur = (ROOT / rel).read_text()
    main = extract(r"<main\b.*?</main>", cur, rel)
    main = re.sub(r"^<main\b[^>]*>|</main>$", "", main.strip()).strip()
    out[rel] = page(rel.split("/")[0], title, "Spodja PH secure booking.", "", main,
                    ["/assets/site.js", script, "/assets/v11.js"]).replace("<main>", '<main class="checkout-stage">', 1).replace("<head>", '<head>\n<meta name="robots" content="noindex"/>', 1)

for rel, content in out.items():
    (ROOT / rel).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / rel).write_text(content)
    print("wrote", rel, len(content))
