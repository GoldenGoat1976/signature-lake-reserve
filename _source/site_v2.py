# Signature Lake Reserve, v2 pages (the Dec 4 design carried across the whole site).
# Run by build.py with its globals (BOOK, PHONE, TEL, EMAIL, DOMAIN, PHOTOS, SIZE, HOUSE, sr_q, ss_q, loc_q, all_q,
# crumbs, faq_schema, WEBSITE, BUSINESS, picturize, ga4_head, LIVE, HERE ...). Writes every page and the sitemap.

V2_NAV = [("sunrise/", "Sunrise"), ("sunset/", "Sunset"), ("lake/", "The Lake"), ("groups/", "Groups"),
          ("gallery/", "Gallery"), ("faq/", "FAQ & Contact")]
FOOT_NAV = V2_NAV[:3] + [("location/", "Location"), ("groups/", "Groups"), ("things-to-do/", "Game days & things to do"),
            ("gallery/", "Gallery"), ("faq/", "FAQ & Contact"), ("policies/", "House rules")]
NT = '<span class="vh"> (opens in a new tab)</span>'
YEAR = str(datetime.date.today().year)
ALT = {f: a for f, a, _ in PHOTOS}
ALT.update({"sr-aerial-lake-enhanced": "The private lake and both shorelines from the air",
            "sr-aerial-house-enhanced": "Sunrise and its dock on the private lake, from the air",
            "sr-pool-house": "The pool and hot tub at Sunrise, with the house behind"})
SIZE.update({p.stem: Image.open(p).size for p in (HERE / "p").glob("*-enhanced.jpg")})
V2_URLS, V2_IMAGES = [], {}

def img(f, sizes="100vw", cls="", eager=False, alt=None, full=False):
    """Responsive <img>: 900w copy plus full size; picturize() later adds the WebP source."""
    w, h = SIZE[f]
    a = htmllib.escape(alt if alt is not None else ALT.get(f, ""), quote=True)
    load = ' fetchpriority="high"' if eager else ' loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    small = "{root}p/t/" + f + ".jpg"
    big = "{root}p/" + f + ".jpg"
    src = big if (eager or full) else small
    return f'<img{c} src="{src}" srcset="{small} 900w, {big} {w}w" sizes="{sizes}" alt="{a}" width="{w}" height="{h}"{load}>'

def hero(f, h1, lede, crumb=None, actions="", pos="50% 50%", short=True, tone=""):
    cr = f'<p class="crumbs"><a href="{{root}}">Home</a><span aria-hidden="true"> / </span>{crumb}</p>' if crumb else ""
    return f"""<header class="hero{' page' if short else ''}{' ' + tone if tone else ''}" id="top">
  {img(f, eager=True, cls="hero-img").replace('<img class="hero-img"', f'<img class="hero-img" style="object-position:{pos}"')}
  <div class="hero-copy">
    {cr}
    <h1>{h1}</h1>
    <p>{lede}</p>
    {f'<div class="hero-actions">{actions}</div>' if actions else ''}
  </div>
</header>"""

def book_btns(place, both=True, cls=""):
    b = (f'<a class="btn btn-dawn" href="{BOOK["sunrise"]}" target="_blank" rel="noopener" data-track="book_sunrise_click" data-place="{place}">Book Sunrise{NT}</a>'
         f'<a class="btn btn-dusk" href="{BOOK["sunset"]}" target="_blank" rel="noopener" data-track="book_sunset_click" data-place="{place}">Book Sunset{NT}</a>')
    if both:
        b += f'<a class="text-link on-photo" href="{{root}}groups/" data-track="book_both_inquiry" data-place="{place}">Booking both homes?</a>'
    return b

def dates(h2, text, photo="ss-lake"):
    return f"""<section class="dates" id="dates" aria-labelledby="h-dates">
  {img(photo, cls="dates-img")}
  <div class="dates-copy">
    <h2 id="h-dates">{h2}</h2>
    <p>{text}</p>
    <div class="dates-actions">{book_btns("dates")}</div>
  </div>
</section>"""

def faq_list(qas):
    return "".join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in qas)

def notes(rows, cls=""):
    return f'<dl class="notes{" " + cls if cls else ""}">' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows) + "</dl>"

def grid(fs, gid="grid"):
    out = []
    for f, alt, tags in fs:
        badge = '<span class="badge">Concept rendering</span>' if "concept" in tags else ""
        out.append(f'<figure data-tags="{tags}"><button class="open" type="button"><span class="vh">Open photo full screen: {htmllib.escape(alt)}</span></button>'
                   f'{img(f, sizes="(max-width:700px) 100vw, (max-width:1100px) 50vw, 33vw", alt=alt).replace("<img ", f"<img data-full=\"{{root}}p/{f}.jpg\" ", 1)}'
                   f'<figcaption>{alt}</figcaption>{badge}</figure>')
    return f'<div class="gallery" id="{gid}">' + "".join(out) + "</div>"

LIGHTBOX2 = """<div class="lb" id="lb" hidden role="dialog" aria-modal="true" aria-label="Photo viewer">
  <button class="x" type="button" aria-label="Close photo viewer">Close</button>
  <button class="pv" type="button" aria-label="Previous photo">‹</button>
  <figure><img id="lbImg" alt=""><figcaption id="lbCap"></figcaption></figure>
  <button class="nx" type="button" aria-label="Next photo">›</button>
</div>"""

def chrome(path, title, desc, body, schema, og="og-home", hero_img=None, index=True, root=None, preview=False, tone=None):
    if root is None:
        root = "../" * (0 if path in ("", "404.html") else path.strip("/").count("/") + 1)
    home = root or "./"
    url = f"{DOMAIN}/{path}" if path != "404.html" else None
    links = "".join(f'<a href="{root}{h}"{" aria-current=\"page\"" if h == path else ""}>{htmllib.escape(t)}</a>' for h, t in V2_NAV)
    foot = "".join(f'<a href="{root}{h}">{htmllib.escape(t)}</a>' for h, t in FOOT_NAV)
    note = ' This is a review copy for partners; <a href="../">the live home page is here</a>.' if preview else ""
    page_body = f"""<a class="skip" href="#main">Skip to content</a>
<nav class="nav" id="nav" aria-label="Primary">
  <a class="mark" href="{home}">Signature Lake Reserve</a>
  <div class="nav-links" id="navLinks">{links}</div>
  <a class="nav-book" href="#dates" data-track="check_dates_click" data-place="nav">Check dates</a>
  <button class="menu" id="menu" type="button" aria-expanded="false" aria-controls="navLinks"><span>Menu</span></button>
</nav>
<main id="main">
{body}
</main>
<footer class="site">
  <p class="foot-mark">Signature Lake Reserve</p>
  <p class="foot-tag">Two lake houses on one private, stocked 12-acre lake in Grain Valley, Missouri, near Kansas City.</p>
  <nav class="foot-nav" aria-label="Footer"><a href="{home}">Home</a>{foot}</nav>
  <p class="foot-line">30107 &amp; 30301 E Argo Rd, Grain Valley, MO 64029 · <a href="tel:{TEL}" data-track="phone_click" data-place="footer">{PHONE}</a> · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
  <p class="foot-line small">© {YEAR} Signature Retreats LLC.{note}</p>
</footer>
<div class="bookbar" id="bookbar" role="region" aria-label="Book a house">
  <a class="btn btn-dawn" href="{BOOK['sunrise']}" target="_blank" rel="noopener" data-track="book_sunrise_click" data-place="mobile_bar">Book Sunrise{NT}</a>
  <a class="btn btn-dusk" href="{BOOK['sunset']}" target="_blank" rel="noopener" data-track="book_sunset_click" data-place="mobile_bar">Book Sunset{NT}</a>
</div>
{LIGHTBOX2 if 'id="grid"' in body else ''}"""
    page_body = page_body.replace("{root}", root)
    assert "{" not in re.sub(r"<style.*?</style>|style=\"[^\"]*\"", "", page_body, flags=re.S), f"unfilled placeholder in {path}"
    V2_IMAGES[url] = sorted(set(re.findall(r'p/([\w-]+)\.jpg(?:"| \d+w)', page_body)) - {"og-home"})
    page_body = picturize(page_body, root)
    robots = "index,follow,max-image-preview:large" if (LIVE and index) else "noindex,nofollow"
    t = ("Preview: " if preview else "") + title
    ld = f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": schema}, ensure_ascii=False)}</script>\n' if schema else ""
    pre = ""
    if hero_img:
        w = SIZE[hero_img][0]
        pre = f'<link rel="preload" as="image" type="image/webp" imagesrcset="{root}p/t/{hero_img}.webp 900w, {root}p/{hero_img}.webp {w}w" imagesizes="100vw" fetchpriority="high">\n'
    css = (HERE / "css" / "home.css").read_text(encoding="utf8") + (HERE / "css" / "pages.css").read_text(encoding="utf8")
    css = css.replace("url(../fonts/", "url(" + root + "fonts/")
    canon = f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n' if url and index else ""
    doc = f"""<!doctype html>
<html lang="en" data-root="{root}"{f' data-tone="{tone}"' if tone else ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{htmllib.escape(t)}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
{canon}<meta name="theme-color" content="#f4efe6">
<meta property="og:type" content="website">
<meta property="og:locale" content="en_US">
<meta property="og:site_name" content="Signature Lake Reserve">
<meta property="og:title" content="{htmllib.escape(title)}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{DOMAIN}/p/{og}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{htmllib.escape(title)}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{DOMAIN}/p/{og}.jpg">
<link rel="icon" href="{root}favicon.ico" sizes="48x48">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}apple-touch-icon.png">
<link rel="manifest" href="{root}site.webmanifest">
<link rel="preload" as="font" type="font/woff2" href="{root}fonts/libre-caslon-display-latin-400-normal.woff2" crossorigin>
<link rel="preload" as="font" type="font/woff2" href="{root}fonts/hanken-grotesk-latin-wght-normal.woff2" crossorigin>
{pre}<style>{css}</style>
{ld}{ga4_head() if (index and not preview) else ""}</head>
<body>
{page_body}
<script src="{root}js/home.js" defer></script>
<script src="{root}js/pages.js" defer></script>
</body>
</html>
"""
    out = HERE / ("404.html" if path == "404.html" else (path + "index.html"))
    if preview:
        out = HERE / "preview" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf8")
    if url and index and not preview:
        V2_URLS.append(url)

# ---------------- HOME ----------------
home_body = (HERE / "_source" / "home.html").read_text(encoding="utf8")
home_body = re.sub(r'^<a class="skip".*?<main id="main">\s*', "", home_body, flags=re.S)       # chrome() adds nav, footer, bar
home_body = re.sub(r"\s*</main>.*$", "", home_body, flags=re.S)
for k, v in {"{book_sunrise}": BOOK["sunrise"], "{book_sunset}": BOOK["sunset"], "{tel}": TEL, "{phone}": PHONE}.items():
    home_body = home_body.replace(k, v)
home_body = home_body.replace('href="{root}faq/#contact" data-track="book_both_inquiry" data-place="both">Ask about booking both homes',
                              'href="{root}groups/" data-track="book_both_inquiry" data-place="both">See how booking both homes works')
HOME_SCHEMA = [WEBSITE, BUSINESS]
chrome("", HOME_TITLE, HOME_DESC, home_body, HOME_SCHEMA, hero_img="ss-patio-sun")
chrome("", HOME_TITLE, HOME_DESC, home_body, HOME_SCHEMA, hero_img="ss-patio-sun", index=False, root="../", preview=True)

# ---------------- HOUSE PAGES ----------------
MOSAIC = {"sunrise": ["sr-pool", "sr-great-room", "sr-hot-tub", "sr-theater", "sr-fire-pit"],
          "sunset": ["ss-balcony", "ss-living-view", "ss-patio-lounge", "ss-primary-bedroom", "ss-hot-tub"]}
HERO_POS = {"sunrise": "50% 60%", "sunset": "60% 50%"}
OTHER = {"sunrise": ("sunset", "Sunset", "the pet-friendly house with the covered balcony", "ss-deck-lounge"),
         "sunset": ("sunrise", "Sunrise", "the house with the heated pool", "sr-pool")}
TAG = {"sunrise": "The house with the heated pool.", "sunset": "The larger house. Dogs welcome."}

def house_v2(key):
    (k, name, tone, hero_img, hero_alt, pos, h1, lede, specs, about, amenities, facts, quotes, qas, schema_obj,
     title, desc, photos_h2, rooms, rooms_sub, *rest) = HOUSE[key]
    rooms_note = rest[0] if rest else ""
    tone_cls = "dawn" if key == "sunrise" else "dusk"
    big = f'<em class="{tone_cls}">{name}.</em> ' + TAG[key].rstrip(".")
    stats = "".join(f'<div><b>{v}</b><span>{lab}</span></div>' for lab, v in specs if v[0].isdigit())
    checkin = dict(facts).get("Check-in", "")
    stats += f'<div><b>{checkin.replace(" ", "&nbsp;")}</b><span>Check-in</span></div>'
    m = MOSAIC[key]
    mosaic = "".join(f'<figure class="m{i}">{img(f, sizes="(max-width:760px) 100vw, " + ("60vw" if i == 0 else "30vw"))}<figcaption>{ALT[f]}</figcaption></figure>' for i, f in enumerate(m))
    other, oname, odesc, ophoto = OTHER[key]
    about_html = about.replace("<h2>", '<h2 class="sec-title">')
    quotes_html = "".join(f'<figure class="q"><blockquote>{q}</blockquote><figcaption>{who}</figcaption></figure>'
                          for q, who in re.findall(r'<blockquote>(.*?)</blockquote><footer><span><b>(.*?)</b>', quotes))
    photos = [p for p in PHOTOS if key in p[2].split()]
    body = f"""{hero(hero_img, big, lede, crumb=name, pos=HERO_POS[key], tone=tone_cls,
        actions=f'<a class="btn btn-{tone_cls}" href="{BOOK[key]}" target="_blank" rel="noopener" data-track="book_{key}_click" data-place="hero">See dates &amp; book{NT}</a><a class="text-link on-photo" href="#photos">See the photos</a>')}

<section class="stats {tone_cls}" aria-label="{name} at a glance">{stats}</section>

<section class="story {tone_cls}">
  <div class="story-text rv">{about_html}</div>
  <figure class="story-photo rv">{img(m[0], sizes="(max-width:900px) 100vw, 50vw")}</figure>
</section>

<section class="mosaic" aria-label="{name} highlights">{mosaic}</section>

<section class="block {tone_cls}" aria-labelledby="h-amen">
  <div class="block-head rv"><h2 id="h-amen">Everything at {name}.</h2><p>All of it is at the house and included in your stay.</p></div>
  <ul class="features wide rv">{"".join(f"<li>{a}</li>" for a in amenities)}</ul>
</section>

<section class="block {tone_cls}" id="bedrooms" aria-labelledby="h-rooms">
  <div class="block-head rv"><h2 id="h-rooms">Where everyone sleeps.</h2><p>{rooms_sub}</p></div>
  <ol class="rooms rv">{"".join(f"<li><span>{r}</span><b>{b}</b></li>" for r, b in rooms)}</ol>
  {f'<p class="small-note rv">{rooms_note}</p>' if rooms_note else ''}
</section>

<section class="block alt {tone_cls}" aria-labelledby="h-know">
  <div class="block-head rv"><h2 id="h-know">Good to know.</h2><p>The essentials before you book. Full details are on the <a href="{{root}}policies/">house rules page</a>.</p></div>
  {notes(facts, "rv")}
</section>

<section class="block" id="photos" aria-labelledby="h-photos">
  <div class="block-head rv"><h2 id="h-photos">{photos_h2}</h2><p>{len(photos)} photos. Tap any one to see it full screen, or browse <a href="{{root}}gallery/">the whole gallery</a>.</p></div>
  {grid(photos)}
</section>

<section class="guests" aria-labelledby="h-guests">
  <h2 id="h-guests">What guests say about {name}.</h2>
  <div class="q-row">{quotes_html}</div>
</section>

<section class="block faq {tone_cls}" aria-labelledby="h-faq">
  <div class="block-head rv"><h2 id="h-faq">{name}, answered.</h2><p>More in the <a href="{{root}}faq/">full FAQ</a>.</p></div>
  <div class="faq-list rv">{faq_list(qas)}</div>
</section>

<section class="other" aria-label="The other house">
  <figure>{img(ophoto, sizes="(max-width:800px) 100vw, 50vw")}</figure>
  <div><p class="kicker">On the same lake</p><h2><em class="{'dusk' if other == 'sunset' else 'dawn'}">{oname}</em></h2><p>{oname} is {odesc}. Book both, and your group has the whole lake.</p>
  <p class="house-actions"><a class="btn btn-ink" href="{{root}}{other}/">Tour {oname}</a><a class="text-link" href="{{root}}groups/">Booking both homes</a></p></div>
</section>

{dates(f"Book {name}.", "Check live availability and book direct.", "ss-lake" if key == "sunset" else "sr-aerial-lake-enhanced")}"""
    chrome(f"{key}/", title, desc, body, [schema_obj, crumbs(name, f"{key}/"), faq_schema(qas)], og=f"og-{key}", hero_img=hero_img, tone=tone)

house_v2("sunrise")
house_v2("sunset")

# ---------------- LAKE ----------------
days = [("bass-boat", "Dawn on the water", "Bass and crappie, a few steps from your door."),
        ("ss-patio-sun", "Coffee on the patio", "The sun comes up over the trees and across the lake."),
        ("sr-pool", "Afternoons by the pool", "The heated pool at Sunrise sits right above the water."),
        ("ss-kitchen-wide", "A kitchen for a crowd", "Island seating, full cookware and room for everyone to help."),
        ("ss-deck-lounge", "Long evenings", "Decks and lounges made for doing nothing at all."),
        ("sr-fire-pit", "Fire pit nights", "End the day around the fire under the stars.")]
strip = "".join(f'<figure>{img(f, sizes="(max-width:700px) 80vw, 32vw")}<figcaption><b>{t}</b> {d}</figcaption></figure>' for f, t, d in days)
lake_stage = re.search(r'(<div class="sun">.*?</div>\s*</div>\s*</div>)', (HERE / "_source" / "home.html").read_text(encoding="utf8"), re.S).group(1)
lake_body = f"""{hero("ss-lake", "A private fishing lake, all to yourselves.", "Both homes sit on a stocked 12-acre lake in Grain Valley, Missouri. Guests catch bass and crappie from the dock and the shore, and no outside boats are allowed.", crumb="The Lake", pos="50% 60%")}

<section class="intro">
  <p class="lede">Twelve acres of still water, private to the guests of Sunrise and Sunset. No jet skis, no wakes, no strangers on the shore.</p>
  <p class="intro-side">Mornings start on the dock with a rod or a coffee. Evenings end on a deck, watching the light go gold across the water.</p>
</section>

<section class="lake" aria-label="The lake from above">
  <figure class="bleed">{img("sr-aerial-lake-enhanced", full=True)}<figcaption class="photo-note">Water color enhanced in this aerial photo.</figcaption></figure>
  <div class="lake-text single">
    <div class="lake-copy">
      <h2>The lake at a glance.</h2>
      {notes([("Fish from the dock", "Guests land bass and crappie from the Sunrise dock and the shore. Dawn and dusk are the best times."),
              ("Water to yourselves", "The lake is private to the Reserve. Outside watercraft aren't allowed, so the water stays calm and quiet."),
              ("Both homes on the shore", "Sunrise and Sunset sit right on the shoreline, with decks, a pool, a patio and a balcony looking over the lake.")])}
    </div>
  </div>
  {lake_stage}
</section>

<section class="days" aria-labelledby="h-days">
  <div class="block-head"><h2 id="h-days">From first cast to last soak.</h2><p>A day at the Reserve. Every photo here was taken on the property. Swipe or use the arrows.</p></div>
  <div class="strip" id="strip" tabindex="0" aria-label="A day at the Reserve, photos">{strip}</div>
  <p class="strip-nav"><button type="button" data-dir="-1" aria-controls="strip">Previous</button><button type="button" data-dir="1" aria-controls="strip">Next</button></p>
</section>

<section class="block alt" aria-labelledby="h-fish">
  <div class="block-head rv"><h2 id="h-fish">Fishing at the Reserve.</h2><p>The lake is stocked and private to guests. Bring your own rods and tackle, and fish from the <a href="{{root}}sunrise/">Sunrise dock</a> or anywhere along the shoreline.</p></div>
  {notes([("Fishing", "Welcome. Bass and crappie."), ("Catch and release", "Please release any fish over 15 inches so the lake stays healthy for the next guests."), ("Outside watercraft", "Not allowed."), ("Who can use the lake", "Guests of Sunrise and Sunset only.")], "rv")}
</section>

{dates("Stay on the water.", "Choose the house with the dock and heated pool, or the one with the balcony. Both face the lake.", "sr-aerial-pool")}"""
chrome("lake/", "Private Fishing Lake House Near Kansas City | Signature Lake Reserve",
       "Stay on a private, stocked 12-acre lake in Grain Valley, MO. Fish for bass and crappie from the dock at two lakefront vacation homes near Kansas City.",
       lake_body, [crumbs("The Lake", "lake/")], og="og-lake", hero_img="ss-lake")

# ---------------- LOCATION ----------------
route = [("16", "miles", "GEHA Field at Arrowhead", "Home of the Kansas City Chiefs"),
         ("16", "miles", "Kauffman Stadium", "The Royals, in the same Truman Sports Complex"),
         ("~25", "miles", "Downtown Kansas City", "The Power &amp; Light District, the Crossroads and the Plaza beyond")]
route_html = "".join(f'<li><b>{n}<small>{u}</small></b><span><strong>{p}</strong>{d}</span></li>' for n, u, p, d in route)
loc_body = f"""{hero("sr-aerial-lake-2", "A lake house 16 miles from Arrowhead.", "A private lake retreat just east of Kansas City, for Chiefs and Royals weekends, family reunions and group trips of up to 30.", crumb="Location", pos="50% 45%")}

<section class="intro">
  <p class="lede">Spend the morning on the dock, catch the Chiefs or the Royals in the afternoon, and be back in the hot tub after the game.</p>
  <p class="intro-side">30107 &amp; 30301 E Argo Rd, Grain Valley, MO 64029. Grain Valley is in Jackson County, just east of Kansas City.</p>
</section>

<section class="block" aria-labelledby="h-route">
  <div class="block-head rv"><h2 id="h-route">Close to everything, away from it all.</h2><p>Approximate driving distances from the Reserve.</p></div>
  <ol class="route rv">{route_html}</ol>
  <p class="rv" style="margin-top:28px"><a class="text-link" href="{{root}}things-to-do/">Plan a game weekend and things to do nearby</a></p>
</section>

<section class="split-band">
  <figure>{img("sr-pool-house", sizes="(max-width:900px) 100vw, 55vw")}</figure>
  <div><h2>Room for the whole group.</h2><p>Book both homes and your group has 11 bedrooms, two hot tubs, a heated pool and a private lake, with nobody else on the water.</p>
  <p class="house-actions"><a class="btn btn-ink" href="{{root}}groups/">Booking both homes</a></p></div>
</section>

<section class="block faq" aria-labelledby="h-faq">
  <div class="block-head rv"><h2 id="h-faq">Getting here, answered.</h2></div>
  <div class="faq-list rv">{faq_list(loc_q)}</div>
</section>

{dates("Game day starts at the lake.", "Check live availability for your dates and book direct.", "sunset-lakefront")}"""
chrome("location/", "Vacation Rental Near Arrowhead Stadium | Signature Lake Reserve",
       "Lakefront vacation homes in Grain Valley, MO, 16 miles from Arrowhead and Kauffman stadiums for Chiefs and Royals weekends. Sleeps up to 30.",
       loc_body, [crumbs("Location", "location/"), faq_schema(loc_q)], og="og-sunrise", hero_img="sr-aerial-lake-2")

# ---------------- GROUPS (new) ----------------
compare = [("Bedrooms", "5", "6", "11"), ("Beds", "7", "10", "17"), ("Bathrooms", "3.5", "4", "7.5"), ("Sleeps", "14", "16", "30"),
           ("Hot tub", "Yes", "Yes", "Two"), ("Pool", "Heated outdoor pool", "Expected March 15, 2027", "Heated pool at Sunrise"),
           ("Kids", "Welcome, with adult supervision", "Welcome, with adult supervision", "Welcome at both"), ("Pets", "Not allowed", "Dogs welcome, pet fee", "Dogs at Sunset"), ("Check-in", "3 PM", "4 PM", "")]
cmp_rows = "".join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a, b, c, d in compare)
grp_q = [("How many people can stay if we book both homes?", "Up to 30 guests: Sunrise sleeps 14 in 5 bedrooms and Sunset sleeps 16 in 6 bedrooms, for 11 bedrooms and 17 beds in all."),
         ("How do we book both homes for the same dates?", "Book Sunrise and Sunset separately for the same dates on our booking pages, or contact us and we'll help line up both homes for your group."),
         ("How far apart are the two houses?", "They are a short walk apart, on the same private 12-acre lake."),
         ("Are parties or events allowed?", "Sunrise does not allow parties or events. For Sunset, or for a group booking both homes, please ask us before you book."),
         ("Can we bring dogs on a group trip?", "Dogs are welcome at Sunset, and a pet fee applies. Sunrise does not allow pets.")]
grp_body = f"""{hero("sr-aerial-pool", "Book both homes, and the whole lake is yours.", "Two lake houses a short walk apart, with 11 bedrooms, two hot tubs, a heated pool and room for 30.", crumb="Groups", pos="50% 60%",
        actions='<a class="btn btn-paper" href="#compare">Compare the homes</a><a class="text-link on-photo" href="{root}faq/#contact" data-track="book_both_inquiry" data-place="hero">Ask about your dates</a>')}

<section class="stats" aria-label="Both homes at a glance"><div><b>30</b><span>Guests</span></div><div><b>11</b><span>Bedrooms</span></div><div><b>17</b><span>Beds</span></div><div><b>7.5</b><span>Baths</span></div><div><b>12</b><span>Acre private lake</span></div></section>

<section class="intro">
  <p class="lede">Family reunions, multi-family holidays, milestone birthdays with the whole crew, game weekends with friends: everyone together, with room to spread out.</p>
  <p class="intro-side">Each house has its own kitchen, living space and hot tub, so the group can gather at one and still have a quiet place to land.</p>
</section>

<section class="pair">
  <figure class="pair-wide">{img("ss-kitchen-wide", sizes="(max-width:760px) 100vw, 56vw")}<figcaption>Two full kitchens, for big breakfasts and bigger dinners.</figcaption></figure>
  <figure class="pair-narrow">{img("sr-theater", sizes="(max-width:760px) 100vw, 36vw")}<figcaption>A theater room at Sunrise for movie night.</figcaption></figure>
</section>

<section class="block" id="compare" aria-labelledby="h-compare">
  <div class="block-head rv"><h2 id="h-compare">The two homes, side by side.</h2><p>Book one, or take both for up to 30 guests.</p></div>
  <div class="table-wrap rv"><table class="compare"><thead><tr><th scope="col"><span class="vh">Feature</span></th><th scope="col" class="t-dawn"><a href="{{root}}sunrise/">Sunrise</a></th><th scope="col" class="t-dusk"><a href="{{root}}sunset/">Sunset</a></th><th scope="col">Both homes</th></tr></thead><tbody>{cmp_rows}</tbody></table></div>
</section>

<section class="block alt" aria-labelledby="h-how">
  <div class="block-head rv"><h2 id="h-how">How booking both works.</h2><p>Three steps.</p></div>
  <ol class="steps rv">
    <li><b>Check both calendars.</b> Open <a href="{BOOK['sunrise']}" target="_blank" rel="noopener" data-track="book_sunrise_click" data-place="groups_steps">Sunrise{NT}</a> and <a href="{BOOK['sunset']}" target="_blank" rel="noopener" data-track="book_sunset_click" data-place="groups_steps">Sunset{NT}</a> for the same dates.</li>
    <li><b>Book each house.</b> Reserve both directly, or <a href="{{root}}faq/#contact" data-track="book_both_inquiry" data-place="groups_steps">contact us</a> and we'll help you line up both homes.</li>
    <li><b>Split the group.</b> Kids are welcome at both homes, with an adult watching them near the water. Anyone bringing a dog stays at Sunset.</li>
  </ol>
</section>

<section class="block faq" aria-labelledby="h-faq">
  <div class="block-head rv"><h2 id="h-faq">Group trips, answered.</h2></div>
  <div class="faq-list rv">{faq_list(grp_q)}</div>
</section>

{dates("Bring everyone.", "Check both homes for your dates, or ask us to help line them up.", "sr-aerial-lake-enhanced")}"""
chrome("groups/", "Lake House for Large Groups Near Kansas City, Sleeps 30 | Signature Lake Reserve",
       "Book both lakefront homes for up to 30 guests: 11 bedrooms, two hot tubs, a heated pool and a private 12-acre lake near Kansas City. Family reunions and group trips.",
       grp_body, [crumbs("Groups", "groups/"), faq_schema(grp_q)], og="og-sunrise", hero_img="sr-aerial-pool")

# ---------------- GAME DAYS & THINGS TO DO (new) ----------------
plan = [("Morning", "Coffee on the dock, a few casts for bass, breakfast for the whole crew in a full kitchen."),
        ("Midday", "Head west about 16 miles to the Truman Sports Complex for tailgating and kickoff, or first pitch at Kauffman Stadium."),
        ("After the game", "Back to the lake: hot tub, fire pit and the grill, with no hotel crowds and no lines for the elevator.")]
kc = [("Power &amp; Light District", "Downtown's dining and entertainment district, around 25 miles away."),
      ("Crossroads Arts District", "Galleries, coffee and restaurants, with open studios on First Fridays."),
      ("Country Club Plaza", "Shopping and dining in Kansas City's Spanish-style landmark district."),
      ("Union Station and the National WWI Museum and Memorial", "Two of the city's best-known landmarks, across the street from each other."),
      ("Nelson-Atkins Museum of Art", "A world-class collection and the famous shuttlecocks on the lawn."),
      ("Kansas City barbecue", "The city's most famous export. Ask us for our current favorites.")]
near = [("Independence", "Harry S. Truman's hometown, with historic sites a short drive from Grain Valley."),
        ("Fleming Park and Lake Jacomo", "Jackson County's big park for hiking, biking, boating and picnics."),
        ("Biking and outdoor recreation", "Trails and parks close to the Reserve for active mornings.")]
ttd_q = [("How far is Signature Lake Reserve from Arrowhead Stadium?", "About 16 miles. GEHA Field at Arrowhead and Kauffman Stadium share the Truman Sports Complex."),
         ("Is it a good base for a Chiefs game weekend?", "Yes. Both homes sleep a big group (up to 30 together), with hot tubs, a heated pool and a private lake to come back to after the game."),
         ("How far is downtown Kansas City?", "Roughly 25 miles, including the Power &amp; Light District and the Crossroads.")]
ttd_body = f"""{hero("ss-balcony", "Game days, city nights, lake mornings.", "Chiefs and Royals weekends, Kansas City favorites and easy days nearby, all from a private lake 16 miles from Arrowhead.", crumb="Game days", pos="50% 55%")}

<section class="block" aria-labelledby="h-plan">
  <div class="block-head rv"><h2 id="h-plan">A Chiefs or Royals weekend at the lake.</h2><p>GEHA Field at Arrowhead and Kauffman Stadium share the Truman Sports Complex, about 16 miles from the Reserve.</p></div>
  {notes(plan, "rv")}
</section>

<section class="split-band">
  <figure>{img("sr-hot-tub", sizes="(max-width:900px) 100vw, 55vw")}</figure>
  <div><h2>Win or lose, the hot tub is waiting.</h2><p>Both homes have a private hot tub over the water, and Sunrise has a heated pool. Big groups can book both homes for up to 30 guests.</p>
  <p class="house-actions"><a class="btn btn-ink" href="{{root}}groups/">Booking for a group</a></p></div>
</section>

<section class="block" aria-labelledby="h-kc">
  <div class="block-head rv"><h2 id="h-kc">Kansas City favorites.</h2><p>Worth the drive into the city.</p></div>
  {notes(kc, "rv")}
</section>

<section class="block alt" aria-labelledby="h-near">
  <div class="block-head rv"><h2 id="h-near">Close to the Reserve.</h2><p>Easy outings east of the city.</p></div>
  {notes(near, "rv")}
</section>

<section class="block faq" aria-labelledby="h-faq">
  <div class="block-head rv"><h2 id="h-faq">Game weekends, answered.</h2></div>
  <div class="faq-list rv">{faq_list(ttd_q)}</div>
</section>

{dates("Plan your weekend.", "Check live availability and book direct.", "sr-aerial-pool")}"""
chrome("things-to-do/", "Chiefs & Royals Game Weekend Lake Rental | Things to Do Near Kansas City",
       "Plan a Chiefs or Royals weekend from a private lake 16 miles from Arrowhead, plus Kansas City favorites and things to do near Grain Valley, MO.",
       ttd_body, [crumbs("Game days and things to do", "things-to-do/"), faq_schema(ttd_q)], og="og-lake", hero_img="ss-balcony")

# ---------------- POLICIES (new) ----------------
pol_sr = [("Check-in / check-out", "3 PM / 11 AM"), ("Maximum guests", "14"), ("Children", "Kids and infants welcome. An adult must supervise children at all times, especially near the lake, dock, pool and hot tub."),
          ("Pets", "Not allowed"), ("Smoking and vaping", "Not allowed"), ("Parties and events", "Not allowed")]
pol_ss = [("Check-in / check-out", "4 PM / 11 AM"), ("Maximum guests", "16"), ("Children", "Kids and infants welcome. An adult must supervise children at all times, especially near the lake, hot tub and balcony."), ("Pets", "Dogs welcome; a pet fee applies"),
          ("Smoking and vaping", "Not allowed inside"), ("Parties and events", "Please ask us before you book"),
          ("Pool", "Expected to open March 15, 2027, weather permitting. If the pool matters for your dates, please check with us first.")]
pol_lake = [("Fishing", "Welcome. Please catch and release any fish longer than 15 inches."), ("Watercraft", "Use of the lake is allowed, but outside watercraft are not."),
            ("Lake access", "Private to guests of Sunrise and Sunset."), ("Water safety", "There is no lifeguard. Children must be supervised by an adult at all times on the dock, along the shore and in the pool and hot tubs.")]
pol_book = [("Cancellation", "The cancellation policy for your dates is shown on the booking page before you pay. Please read it there before you confirm."),
            ("Fees and taxes", "Your nightly rate, cleaning fee, any pet fee and taxes are itemized on the booking page before you pay."),
            ("Questions", f'Call <a href="tel:{TEL}" data-track="phone_click" data-place="policies">{PHONE}</a> or email <a href="mailto:{EMAIL}">{EMAIL}</a> and we\'ll help.')]
pol_body = f"""{hero("ss-shore", "House rules and stay policies.", "Everything to know before you book Sunrise or Sunset, in one place.", crumb="House rules", pos="50% 55%")}

<section class="block dawn" aria-labelledby="h-sr"><div class="block-head rv"><h2 id="h-sr"><a href="{{root}}sunrise/"><em class="dawn-ink">Sunrise</em></a></h2><p>30107 E Argo Rd, Grain Valley, MO 64029</p></div>{notes(pol_sr, "rv")}</section>
<section class="block dusk" aria-labelledby="h-ss"><div class="block-head rv"><h2 id="h-ss"><a href="{{root}}sunset/"><em class="dusk-ink">Sunset</em></a></h2><p>30301 E Argo Rd, Grain Valley, MO 64029</p></div>{notes(pol_ss, "rv")}</section>
<section class="block alt" aria-labelledby="h-lk"><div class="block-head rv"><h2 id="h-lk">The lake.</h2><p>Shared by both homes.</p></div>{notes(pol_lake, "rv")}</section>
<section class="block" aria-labelledby="h-bk"><div class="block-head rv"><h2 id="h-bk">Booking, payment and cancellation.</h2><p>Bookings are made through our secure booking pages.</p></div>{notes(pol_book, "rv")}</section>

{dates("Ready when you are.", "Check live availability and book direct.", "ss-lake")}"""
chrome("policies/", "House Rules & Policies | Signature Lake Reserve, Grain Valley MO",
       "Check-in times, guest limits, pets, smoking, parties, lake rules and cancellation details for the Sunrise and Sunset lake houses at Signature Lake Reserve.",
       pol_body, [crumbs("House rules", "policies/")], og="og-home", hero_img="ss-shore")

# ---------------- GALLERY ----------------
groups_g = [("The lake", "lake", "Twelve private acres from the air, the dock and the shoreline at golden hour."),
            ("Sunrise, outside", "sunrise-out", "The heated pool, the hot tub over the water, the fire pit lounge and the covered patio."),
            ("Sunrise, inside", "sunrise-in", "The great room and its stone fireplace, the kitchen, the theater room, the bar, the gym and five bedrooms."),
            ("Sunset, outside", "sunset-out", "The covered balcony, the patio lounge and hot tub at the water's edge, and the new pool to come."),
            ("Sunset, inside", "sunset-in", "The living room with its wood ceiling, the open kitchen, the den and six bedrooms.")]
def gcat(tags):
    t = tags.split()
    if t == ["lake"]: return "lake"
    h = "sunrise" if "sunrise" in t else "sunset"
    return h + ("-in" if "inside" in t else "-out")
gal_sections = ""
for h2, cat, blurb in groups_g:
    fs = [p for p in PHOTOS if gcat(p[2]) == cat]
    gal_sections += f'<section class="block gal" aria-labelledby="g-{cat}"><div class="block-head rv"><h2 id="g-{cat}">{h2}</h2><p>{blurb} {len(fs)} photos.</p></div>{grid(fs, gid="g" + cat)}</section>'
gal_sections = gal_sections.replace('id="glake"', 'id="grid"', 1)
gal_body = f"""{hero("sr-pool-house", "Photos of Sunrise, Sunset and the lake.", f"{len(PHOTOS)} photos, nearly all by a professional photographer. Tap any photo to open it full screen.", crumb="Gallery", pos="50% 55%")}
<nav class="jump" aria-label="Gallery sections">{"".join(f'<a href="#g-{c}">{h}</a>' for h, c, _ in groups_g)}</nav>
{gal_sections}
<p class="small-note center">The Sunset pool is shown as a concept rendering until it opens, expected March 15, 2027.</p>
{dates("Seen enough?", "Check live availability for Sunrise and Sunset and book direct.", "ss-lake")}"""
chrome("gallery/", "Photos | Signature Lake Reserve Lake Houses, Grain Valley MO",
       "Photos of the Sunrise and Sunset lake houses, the private 12-acre lake, heated pool, hot tubs, decks, bedrooms and interiors at Signature Lake Reserve near Kansas City.",
       gal_body, [crumbs("Gallery", "gallery/")], hero_img="sr-pool-house")

# ---------------- FAQ + CONTACT ----------------
faq_v2 = all_q[:7] + [("Can I book directly on this site?", "Yes. Choose a house and select \"Book\" to check live availability and book directly."),
                      ("Where can I read the house rules and cancellation policy?", "On the <a href=\"{root}policies/\">house rules page</a>. The cancellation policy for your dates is also shown on the booking page before you pay.")]
contact_v2 = f"""<section class="contact" id="contact" aria-labelledby="h-contact">
  <div class="contact-info">
    <h2 id="h-contact">Talk to us.</h2>
    <p>Questions about dates, groups or booking both homes? Call, email or send a note.</p>
    <dl class="reach">
      <div><dt>Phone</dt><dd><a id="phone" href="tel:{TEL}" data-track="phone_click" data-place="contact">{PHONE}</a> <button class="copy" type="button" data-copy="phone">Copy</button></dd></div>
      <div><dt>Email</dt><dd><a id="email" href="mailto:{EMAIL}">{EMAIL}</a> <button class="copy" type="button" data-copy="email">Copy</button></dd></div>
      <div><dt>Address</dt><dd>30107 &amp; 30301 E Argo Rd, Grain Valley, MO 64029</dd></div>
    </dl>
  </div>
  <form id="inq" novalidate>
    <label for="f-name">Name (required)<input id="f-name" name="name" autocomplete="name" required></label>
    <label for="f-email">Email (required)<input id="f-email" name="email" type="email" autocomplete="email" required></label>
    <label for="f-house">House<select id="f-house" name="house"><option>Sunrise</option><option>Sunset</option><option>Both homes</option><option>Not sure yet</option></select></label>
    <label for="f-guests">Guests<input id="f-guests" name="guests" type="number" min="1" max="30" inputmode="numeric"></label>
    <label for="f-in">Arrive<input id="f-in" name="arrive" type="date"></label>
    <label for="f-out">Depart<input id="f-out" name="depart" type="date"></label>
    <label for="f-msg" class="full">Message<textarea id="f-msg" name="message" rows="4"></textarea></label>
    <p class="full"><button class="btn btn-ink" type="submit">Send inquiry</button></p>
    <p class="form-note full" id="formNote" role="status">Sending opens your email app with these details filled in.</p>
  </form>
</section>"""
faq_body = f"""{hero("ss-living-view", "Questions, answered.", "The details guests ask about most. If yours isn't here, call or email and we'll help.", crumb="FAQ &amp; Contact", pos="50% 50%")}
<section class="block faq" aria-labelledby="h-faq"><div class="block-head rv"><h2 id="h-faq">Before you book.</h2><p>Also see <a href="{{root}}policies/">house rules</a>, <a href="{{root}}groups/">group trips</a> and <a href="{{root}}location/">getting here</a>.</p></div><div class="faq-list rv">{faq_list(faq_v2)}</div></section>
{contact_v2}"""
faq_schema_q = [(q, re.sub(r"<[^>]+>", "", a)) for q, a in faq_v2]
chrome("faq/", "FAQ & Contact | Signature Lake Reserve, Grain Valley MO",
       "Answers about check-in times, pets, fishing, the pool and hot tubs, group size and booking at Signature Lake Reserve, plus how to reach us.",
       faq_body, [crumbs("FAQ & Contact", "faq/"), faq_schema(faq_schema_q)], hero_img="ss-living-view")

# ---------------- 404 ----------------
chrome("404.html", "Page not found | Signature Lake Reserve", "That page isn't here.",
       hero("sunset-lakefront", "That page drifted off.", "Head back to the lake.", short=True,
            actions='<a class="btn btn-paper" href="{root}">Back to home</a><a class="text-link on-photo" href="{root}gallery/">See the photos</a>'),
       [], index=False, root=BASE)

# ---------------- sitemap (with images), robots, llms.txt, manifest ----------------
today = datetime.date.today().isoformat()
sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
for u in V2_URLS:
    ims = "".join(f"<image:image><image:loc>{DOMAIN}/p/{f}.jpg</image:loc></image:image>" for f in V2_IMAGES.get(u, [])[:40])
    sm.append(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod>{ims}</url>")
sm.append("</urlset>")
(HERE / "sitemap.xml").write_text("\n".join(sm) + "\n")
(HERE / "site.webmanifest").write_text(json.dumps({"name": "Signature Lake Reserve", "short_name": "Lake Reserve", "start_url": "/",
    "display": "browser", "background_color": "#f4efe6", "theme_color": "#f4efe6",
    "icons": [{"src": "/apple-touch-icon.png", "sizes": "180x180", "type": "image/png"}, {"src": "/favicon.svg", "sizes": "any", "type": "image/svg+xml"}]}, indent=2) + "\n")
(HERE / "llms.txt").write_text(f"""# Signature Lake Reserve

> Two lakefront vacation rental homes, Sunrise and Sunset, on a private, stocked 12-acre lake in Grain Valley, Missouri, about 16 miles from Arrowhead and Kauffman stadiums and roughly 25 miles from downtown Kansas City. Together they sleep up to 30 guests in 11 bedrooms. Book direct on this site.

- Sunrise: 5 bedrooms, 7 beds, 3.5 baths, sleeps 14. Heated outdoor pool, hot tub, fishing dock, theater room, gym. No pets. Check-in 3 PM, check-out 11 AM. Address: 30107 E Argo Rd, Grain Valley, MO 64029.
- Sunset: 6 bedrooms, 10 beds, 4 baths, sleeps 16. Covered lake-view balcony, hot tub, fireplace. Kids (with adult supervision) and dogs (pet fee) welcome. New pool expected March 15, 2027. Check-in 4 PM, check-out 11 AM. Address: 30301 E Argo Rd, Grain Valley, MO 64029.
- The lake: private to guests; fishing for bass and crappie (catch and release over 15 inches); no outside watercraft.
- Contact: {PHONE}, {EMAIL}

## Pages

- [Home]({DOMAIN}/): overview of both homes and the lake
- [Sunrise]({DOMAIN}/sunrise/): the house with the heated pool, bedrooms, amenities, photos, booking
- [Sunset]({DOMAIN}/sunset/): the pet-friendly house, bedrooms, amenities, photos, booking
- [The Lake]({DOMAIN}/lake/): the private fishing lake and its rules
- [Groups]({DOMAIN}/groups/): booking both homes for up to 30 guests, side-by-side comparison
- [Game days and things to do]({DOMAIN}/things-to-do/): Chiefs and Royals weekends, Kansas City favorites, nearby outings
- [Location]({DOMAIN}/location/): distances to Arrowhead, Kauffman Stadium and downtown Kansas City
- [Gallery]({DOMAIN}/gallery/): photos of both homes and the lake
- [FAQ and contact]({DOMAIN}/faq/): common questions and how to reach the owners
- [House rules]({DOMAIN}/policies/): check-in, guest limits, pets, smoking, parties, lake rules, cancellation

## Booking

- [Book Sunrise]({BOOK['sunrise']})
- [Book Sunset]({BOOK['sunset']})
""")
urls[:] = V2_URLS
