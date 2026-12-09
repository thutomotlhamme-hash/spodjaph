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
    ("/events/", "Events"),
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
    links = "".join(f'<a href="{h}"{cur if h == active else ""}>{t}</a>' for h, t in NAV)
    return f"""<header class="topbar">
  <a class="brand" href="/" aria-label="Spodja PH home"><span class="s-logo"><img class="s-logo-white" src="/assets/branding/spodja-logo-white.png" alt="Spodja PH"/><img class="s-logo-accent" src="/assets/branding/spodja-logo-accent.png" alt="" aria-hidden="true"/></span></a>
  <nav class="nav" aria-label="Main">{links}<a class="s-nav-cta" href="/client/">Your gallery</a></nav>
  <button class="menu" type="button" aria-label="Open menu" aria-expanded="false">☰</button>
</header>"""


def footer():
    links = "".join(f'<a href="{h}">{t}</a>' for h, t in NAV)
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
    "events": ["_DSC2181.jpg", "matric-6.jpg", "baby-shower-6.jpg", "_DSC2179.jpg"],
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


WEDDING_PACKAGES = [
    dict(key="vow", name="The Vow", cents=745000, fit="A traditional day or a smaller wedding",
         items=["6 hours", "300+ edited photos", "Full ceremony + speeches film", "Highlight reel"], includes=""),
    dict(key="celebration", name="The Celebration", cents=1195000, fit="The full white wedding", badge="Recommended",
         items=["10 hours", "500+ edited photos", "Full ceremony + speeches film", "Highlight reel", "Drone",
                "Free travel in Gauteng and North West"], includes="drone"),
    dict(key="legacy", name="The Legacy", cents=1895000, fit="Traditional day and white wedding",
         items=["Both days: 4 + 10 hours", "800+ edited photos", "Ceremony film and reel for each day", "Drone on both days",
                "Pre-wedding shoot", "Premium photo book", "Free travel in Gauteng and North West"], includes="drone prewed book"),
    dict(key="custom", name="Build your own", cents=495000, fit="A lobola day, or your own mix",
         items=["4 hours", "200+ edited photos", "Full ceremony film", "Highlight reel"], includes=""),
]
# (id, title, note, cents, addon key, only for packages)
WEDDING_TOGGLES = [
    ("photos-only", "Photos only", "No video: drops the ceremony film and reel", -150000, "wedding-photos-only", "custom"),
    ("lobola", "Lobola negotiations", "The early-morning arrival, greetings and the celebration after", 150000, "wedding-lobola-negotiations", "custom vow legacy"),
    ("drone", "Drone", "Aerial shots of the venue and the day", 230000, "wedding-drone", ""),
    ("prewed", "Pre-wedding shoot", "Photos for your welcome board, prints and décor on the day", 150000, "wedding-prewedding-shoot", ""),
    ("second", "Second photographer", "Two angles on every big moment", 250000, "wedding-second-photographer", ""),
    ("film", "Highlight film, 3 to 5 minutes", "A cinematic story of the day, set to music", 250000, "wedding-highlight-film", ""),
    ("book", "Premium photo book", "Printed and bound, delivered to your door", 239900, "wedding-premium-book", ""),
]
# Shown under a toggle once it is switched on.
TOGGLE_NOTES = {
    "lobola": '<label for="w-lobola-time"><b>What time do you need us there?</b> Lobola days often start early, so tell us when to arrive. '
              'What we photograph inside the negotiation room is up to the families.</label>'
              '<input id="w-lobola-time" name="event_time" type="time" data-lobola-time/>',
}
# Travel is free within about 60 km of Pretoria. Beyond that R5 per km for the round trip, rounded to R500;
# anything closer to Mahikeng is a flat R1,500. Celebration and Legacy travel free. Distances are rough: check them.
TRAVEL = [
    ("Pretoria and Johannesburg: free", 0, ["Pretoria", "Centurion", "Midrand", "Johannesburg", "Sandton", "Randburg", "Roodepoort",
                                              "Kempton Park", "Germiston", "Boksburg", "Benoni", "Soshanguve", "Mabopane", "Ga-Rankuwa",
                                              "Hammanskraal", "Hartbeespoort", "Brits", "Bronkhorstspruit", "Cullinan"]),
    ("A little further: R500", 50000, ["Soweto", "Krugersdorp", "Randfontein", "Springs", "Alberton", "Vereeniging", "Vanderbijlpark", "Rustenburg"]),
    ("Further: R1,000", 100000, ["Potchefstroom", "Carletonville", "Fochville", "Sun City / Mogwase"]),
    ("Closer to Mahikeng: R1,500", 150000, ["Mahikeng / Mmabatho", "Lichtenburg", "Zeerust", "Itsoseng", "Coligny", "Delareyville",
                                            "Klerksdorp", "Orkney", "Stilfontein", "Vryburg", "Groot Marico"]),
]


def wedding_form():
    cards = []
    for i, p in enumerate(WEDDING_PACKAGES):
        badge = f'<span class="w-badge">{p["badge"]}</span>' if p.get("badge") else ""
        lis = "".join(f"<li>{x}</li>" for x in p["items"])
        price = ("from " if p["key"] == "custom" else "") + rand(p["cents"])
        cards.append(
            f'<div class="package-pick w-pkg{" w-pkg-own" if p["key"] == "custom" else ""}">'
            f'<input id="w-{p["key"]}" name="package_pick" type="radio" value="{p["name"]} · {rand(p["cents"])}"'
            f' data-offer-key="wedding-{p["key"]}-2027" data-price-cents="{p["cents"]}" data-pkg="{p["key"]}"'
            f' data-includes="{p["includes"]}"{" checked" if p["key"] == "celebration" else ""}/>'
            f'<label for="w-{p["key"]}">{badge}<b>{p["name"]}</b><small>{p["fit"]}</small>'
            f'<strong>{price}</strong><ul class="w-list">{lis}</ul></label></div>')
    toggles = []
    for tid, title, note, cents, key, only in WEDDING_TOGGLES:
        toggles.append(
            f'<label class="w-toggle" data-toggle="{tid}"{f" data-only={chr(34)}{only}{chr(34)}" if only else ""}>'
            f'<input type="checkbox" name="coverage_needs" value="{title} · {rand(cents)}"'
            f' data-addon-key="{key}" data-addon-price-cents="{cents}"/>'
            f'<span class="w-switch" aria-hidden="true"></span>'
            f'<span class="w-toggle-text"><b>{title}</b><small>{note}</small></span>'
            f'<span class="w-toggle-price" data-price-label>{("+" if cents > 0 else "") + rand(cents)}</span></label>'
            + (f'<p class="w-reveal" data-reveal="{tid}">{TOGGLE_NOTES[tid]}</p>' if tid in TOGGLE_NOTES else ""))
    hours = "".join(f'<input type="checkbox" hidden name="coverage_needs" value="Extra hour ({n})" data-addon-key="wedding-extra-hour-{n}"'
                    f' data-addon-price-cents="150000" data-extra-hour/>' for n in range(1, 5))
    opts = "".join(f'<optgroup label="{g}">' + "".join(f'<option data-fee-cents="{fee}">{t}</option>' for t in towns) + "</optgroup>"
                   for g, fee, towns in TRAVEL)
    return f"""<form class="journey-form w-form" data-enquiry-form="" data-wedding-form="" data-service="weddings"><input name="service_type" type="hidden" value="weddings"/><input name="client_type" type="hidden" value="celebration"/><input name="budget_range" type="hidden" value="The Celebration · R11,950"/>
<p class="w-promise"><b>Photos in 3 days. Film and reel in 7.</b> On every wedding.</p>
<fieldset class="w-step"><legend><span>1</span> Pick your wedding</legend>
<div class="package-picks w-pkgs">{"".join(cards)}</div>
<p class="w-nudge" data-nudge hidden></p></fieldset>
<fieldset class="w-step"><legend><span>2</span> Make it yours</legend>
<div class="w-toggles">
<div class="w-toggle w-stepper" data-toggle="hours"><span class="w-switch w-switch-n" aria-hidden="true" data-hours-badge>+0</span><span class="w-toggle-text"><b>Extra hours</b><small>R1,500 an hour</small></span><span class="w-step-btns"><button type="button" data-step="-1" aria-label="One hour less">−</button><output data-hours>0</output><button type="button" data-step="1" aria-label="One hour more">+</button></span></div>{hours}
{"".join(toggles)}
<label class="w-toggle" data-toggle="swap" data-only="legacy"><input type="checkbox" name="coverage_needs" value="Swap pre-wedding shoot for R1,500 print credit"/><span class="w-switch" aria-hidden="true"></span><span class="w-toggle-text"><b>Can't make a pre-wedding shoot?</b><small>Swap it for a R1,500 print credit</small></span><span class="w-toggle-price">Swap</span></label>
<label class="w-toggle" data-toggle="prints"><input type="checkbox" name="coverage_needs" value="Prints from the pre-wedding shoot: welcome board / framed prints (price on WhatsApp)"/><span class="w-switch" aria-hidden="true"></span><span class="w-toggle-text"><b>Prints for the day</b><small>Welcome board, framed prints, signing board</small></span><span class="w-toggle-price">We'll quote</span></label>
<label class="w-toggle w-free" data-toggle="usb"><input type="checkbox" name="coverage_needs" value="Keepsake USB (free)" checked/><span class="w-switch" aria-hidden="true"></span><span class="w-toggle-text"><b>Keepsake USB</b><small>All your photos and films in a gift box · worth R350</small></span><span class="w-toggle-price">FREE</span></label>
</div></fieldset>
<fieldset class="w-step"><legend><span>3</span> When and where</legend>
<div class="field-grid"><div class="field"><label for="w-date">Wedding date</label><input id="w-date" name="shoot_date" required="" type="date"/></div>
<div class="field"><label for="w-town">Town</label><select id="w-town" name="city" required=""><option value="" disabled selected>Choose the town</option>{opts}<optgroup label="Somewhere else"><option data-fee-cents="-1">Somewhere else</option></optgroup></select></div>
<div class="field full"><label for="w-venue">Venue</label><input id="w-venue" name="venue" required="" placeholder="Venue name, or the family home's area"/></div></div>
<input type="checkbox" hidden name="coverage_needs" value="" data-addon-key="" data-addon-price-cents="0" data-travel/>
<p class="w-travel" data-travel-note>Choose the town to see travel.</p></fieldset>
<fieldset class="w-step"><legend><span>4</span> Your details</legend>
<div class="field-grid"><div class="field"><label for="w-name">Your name</label><input id="w-name" autocomplete="name" name="contact_name" required=""/></div><div class="field"><label for="w-phone">Phone</label><input id="w-phone" autocomplete="tel" inputmode="tel" name="contact_phone" required=""/></div><div class="field full"><label for="w-email">Email</label><input id="w-email" autocomplete="email" name="contact_email" required="" type="email"/></div><div class="field full"><label for="w-brief">Anything we should know?</label><textarea id="w-brief" name="brief" placeholder="Timing, the programme, family moments we must capture, venue rules."></textarea></div><div class="honeypot"><label>Website<input autocomplete="off" name="website" tabindex="-1"/></label></div></div></fieldset>
<div class="w-total" aria-live="polite"><dl data-lines></dl><div class="w-total-row"><span>Total</span><strong data-total>R11,950</strong></div><p class="w-deposit"><b data-deposit>R2,988</b> secures your date (25%). Pay the rest in up to 3 instalments, settled two weeks before the day.</p></div>
<div aria-live="polite" class="status"></div>
<div class="s-choice"><button class="btn btn-dark" type="submit">Secure my date →</button><button class="s-btn s-btn-wa" type="button" data-whatsapp-book>Book on WhatsApp</button></div>
<p class="s-choice-note">Pay by card, Apple Pay or Google Pay through Yoco. Prefer to chat first? Book on WhatsApp and we'll confirm your date and send a secure payment link.</p>
<div class="w-bar" data-bar hidden><span><small>Your total</small><strong data-bar-total>R11,950</strong><small data-bar-dep></small></span><button type="button" data-bar-go>Review &amp; book</button></div></form>"""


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
        lede="Lobola, matric dances, birthdays and baby showers, photographed with care and delivered as one story.",
        hero="/assets/portfolio/hd/_DSC2179.jpg", pos="50% 30%",
        work_h="Celebrations, kept.",
        book_h="Plan your <em>event.</em>",
        book_p="Choose the celebration, pick a package and the extras you want.",
    ),
    "portraits": dict(
        title="Portraits | Spodja PH", eyebrow="Portrait Room",
        lede="Direction without turning you into somebody else. Personal, couples, lifestyle and professional portraits.",
        hero="/assets/portfolio/hd/portrait-room-1.jpg", pos="50% 22%",
        work_h="You, intentionally.",
        book_h="Book your <em>session.</em>",
        book_p="Choose the kind of portrait, pick a package and add what you need.",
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
    s = read(f"{slug}/index.html")
    form = wedding_form() if slug == "weddings" else choices(dedupe_picks(extract(r"<form\b.*?</form>", s, f"{slug} form")), quote=slug == "brands")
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
  <div class="s-book-card{' w-card' if slug == 'weddings' else ''}">
{form}
  </div>
</section>""",
    ] + ([films()] if slug == "weddings" and FILMS else []))
    out[f"{slug}/index.html"] = page(slug, cfg["title"], desc, f"/{slug}/", main,
                                     ["/assets/site.js", "/assets/wedding.js" if slug == "weddings" else "/assets/lane.js", "/assets/whatsapp-launch.js", "/assets/v11.js"], WEB + SLIDES[slug][0])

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
    ("/events/", "Events", "Lobola, matric dance, birthdays, baby showers.", "/assets/portfolio/hd/_DSC2115.jpg"),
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
