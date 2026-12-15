#!/usr/bin/env python3
"""Builds the Signature Lake Reserve static site into this folder.
Run: python3 build.py            (staging: pages carry noindex, 404 uses the github.io subpath)
     python3 build.py --live     (production: indexable, writes CNAME)
Design (CSS, hero water shader, 3D lake) is pulled from the approved preview in _source/preview.html.
"""
import re, sys, json, html as htmllib, pathlib, datetime
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).parent
SRC_FILE = HERE / "_source" / "preview.html"
SRC = SRC_FILE.read_text(encoding="utf8")
if 'name="robots"' not in SRC:  # keep the design source out of search results
    SRC = SRC.replace("<head>", '<head><meta name="robots" content="noindex,nofollow">', 1)
    SRC_FILE.write_text(SRC, encoding="utf8")
LIVE = "--live" in sys.argv
CLASSIC_HOME = "--classic-home" in sys.argv  # rollback switch: rebuilds the pre-December home page (see ROLLBACK.md)
GA4_ID = ""  # Google Analytics 4 measurement ID, e.g. "G-XXXXXXXXXX". Empty = no analytics loads. Never commit a made-up ID.
DOMAIN = "https://www.signaturelake-reserve.com"
BASE = "/" if LIVE else "/signature-lake-reserve/"
PHONE, TEL = "(202) 276-7014", "+12022767014"
EMAIL = "schermatt@gmail.com"
BOOK = {
    "sunrise": "https://signaturelakereserve.guestybookings.com/en/properties/6ae16d256dc53d005a17af46",
    "sunset": "https://signaturelakereserve.guestybookings.com/en/properties/6aa320a77f0d430019ee7854",
}
DAWN, DUSK, TWILIGHT = "#f2bd77", "#ee8262", "#8f9fe0"  # sampled from the property's dawn and dusk photos

def must(pattern, text, flags=re.S):
    m = re.search(pattern, text, flags)
    assert m, f"pattern not found: {pattern[:60]}"
    return m

def swap(text, old, new, count=1):
    assert text.count(old) == count, f"expected {count} of {old[:60]!r}, found {text.count(old)}"
    return text.replace(old, new)

def recolor(t):
    for old, new in [("#e9b766", DAWN), ("#d98c94", DUSK), ("#9fd0e0", "#bfe0f2"),
                     ("'#d8879a','#b98a99','#ff8f6b',.85,'#e6a0aa','#4a4a62'", "'#e98f6c','#a98aa6','#ff8a5c',.85,'#e8a58e','#484a68'")]:
        t = t.replace(old, new)
    return t

def h4to3(t):
    return t.replace("<h4", "<h3").replace("</h4>", "</h3>").replace(" h4{", " h3{")

# ---------- photos (one list drives the gallery, house pages and schema) ----------
GUESTY = "https://assets.guesty.com/image/upload/f_auto,q_auto/listing_images_s3/production/property-photos/37a28ad30431d699c84220d405b565d060d2c1d952978acd/"
EXT_SIZE = (1024, 682)
PHOTOS = [  # file, alt/caption, tags  (photographer's originals, sorted by house)
    ("sr-aerial-pool", "Sunrise from the air: the house, pool, hot tub and dock on the lake", "sunrise lake"),
    ("sunset-lakefront", "Sunset seen from across the water", "sunset lake"),
    ("sr-pool-house", "The pool and hot tub at Sunrise, with the house behind", "sunrise"),
    ("ss-patio-sun", "Morning sun over the lake from the covered patio lounge at Sunset", "sunset lake"),
    ("sr-aerial-lake-2", "The private 12-acre lake from the air", "lake"),
    ("sr-great-room", "The Sunrise great room, with its stone fireplace and loft", "sunrise inside"),
    ("ss-living-room", "The Sunset living room, with leather sofas and a wood ceiling", "sunset inside"),
    ("sr-pool", "The Sunrise pool beside the lake", "sunrise lake"),
    ("ss-deck-lounge", "Lake-view deck lounge at Sunset", "sunset lake"),
    ("sr-fire-pit", "The fire pit lounge at Sunrise", "sunrise"),
    ("ss-kitchen-wide", "The open kitchen and island at Sunset", "sunset inside"),
    ("sr-kitchen-bar", "The Sunrise kitchen and breakfast bar", "sunrise inside"),
    ("ss-patio-lounge", "The covered patio lounge at Sunset", "sunset lake"),
    ("sr-hot-tub", "The Sunrise hot tub and pool deck over the lake", "sunrise lake"),
    ("ss-primary-bedroom", "The primary bedroom at Sunset, with lake views", "sunset inside"),
    ("sr-primary-bedroom", "The primary bedroom at Sunrise", "sunrise inside"),
    ("ss-hot-tub", "The hot tub on the Sunset patio", "sunset"),
    ("sr-fireplace", "The stone fireplace at Sunrise", "sunrise inside"),
    ("ss-living-view", "The Sunset living room opening to the balcony and lake", "sunset inside"),
    ("sr-covered-patio", "The covered patio at Sunrise", "sunrise"),
    ("ss-balcony", "The covered balcony at Sunset", "sunset lake"),
    ("sr-kitchen", "The Sunrise kitchen and dining area", "sunrise inside"),
    ("ss-bedroom-3", "A king bedroom at Sunset with a lake view", "sunset inside"),
    ("sr-bedroom-2", "A bedroom at Sunrise", "sunrise inside"),
    ("ss-king-bunk-room", "A king and bunk bedroom at Sunset", "sunset inside"),
    ("sr-theater", "The theater room at Sunrise", "sunrise inside"),
    ("ss-bedroom-2", "A king bedroom at Sunset", "sunset inside"),
    ("sr-bunk-room", "A bunk room at Sunrise", "sunrise inside"),
    ("ss-bunk-room", "A bunk room at Sunset", "sunset inside"),
    ("sr-dining", "The dining nook at Sunrise", "sunrise inside"),
    ("ss-den", "The den at Sunset", "sunset inside"),
    ("sr-bedroom-3", "A bedroom at Sunrise", "sunrise inside"),
    ("ss-primary-bath", "The primary bathroom at Sunset", "sunset inside"),
    ("sr-bar", "The bar at Sunrise", "sunrise inside"),
    ("ss-bath", "A bathroom at Sunset", "sunset inside"),
    ("sr-gym", "The home gym at Sunrise", "sunrise inside"),
    ("sr-bath", "A bathroom at Sunrise", "sunrise inside"),
    ("sr-aerial-house", "Sunrise and its dock from the air", "sunrise lake"),
    ("ss-lake", "The lake from the Sunset shoreline", "sunset lake"),
    ("sr-front", "The front of Sunrise", "sunrise"),
    ("ss-shore", "The Sunset shoreline", "sunset lake"),
    ("sr-aerial-lake", "The lake and both shorelines from the air", "lake"),
    ("bass-boat", "A largemouth bass caught on the lake at dawn", "lake"),
    ("sunset-pool-concept", "Concept rendering of the new pool at Sunset, expected March 2027", "sunset concept"),
]
SIZE = {p.stem: Image.open(p).size for p in (HERE / "p").glob("*.jpg")}
(HERE / "p" / "t").mkdir(exist_ok=True)
for _p in (HERE / "p").glob("*.jpg"):  # 900px copies for cards and grids; the photo viewer loads the full size
    _t = HERE / "p" / "t" / _p.name
    if _p.stem.startswith("og-") or (_t.exists() and _t.stat().st_mtime >= _p.stat().st_mtime):
        continue
    _im = Image.open(_p).convert("RGB"); _im.thumbnail((900, 900), Image.LANCZOS); _im.save(_t, quality=78, optimize=True, progressive=True)
RENAME = {"sunrise-pergola": "ss-patio-sun", "sunrise-aerial": "sr-aerial-house", "sunset-balcony": "ss-balcony", "kitchen": "ss-kitchen-wide", "deck-lounge": "ss-deck-lounge"}

def figures(only=None):
    out = []
    for f, alt, tags in PHOTOS:
        if only and only not in tags.split():
            continue
        w, h = EXT_SIZE if f.startswith("http") else SIZE[f]
        src = f if f.startswith("http") else f"p/{f}.jpg"
        badge = '<figcaption class="concept">Concept rendering</figcaption>' if "concept" in tags else ""
        out.append(f'<figure data-tags="{tags}" tabindex="0" role="button" aria-label="Open photo: {alt}"><img src="{src}" data-full="{src}" alt="{alt}" width="{w}" height="{h}" loading="lazy">{badge}</figure>')
    return "".join(out)

def og_image(name, src, focus=(0.5, 0.5)):
    im = Image.open(HERE / "p" / f"{src}.jpg").convert("RGB")
    W, H = 1200, 630
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = round((im.width - W) * focus[0]); y = round((im.height - H) * focus[1])
    im.crop((x, y, x + W, y + H)).save(HERE / "p" / f"{name}.jpg", quality=82, optimize=True)

og_image("og-home", "ss-patio-sun", (0.5, 0.55)); og_image("og-sunrise", "sr-aerial-pool", (0.5, 0.6))
og_image("og-sunset", "ss-deck-lounge", (0.5, 0.5)); og_image("og-lake", "ss-lake", (0.5, 0.5))

# favicons
(HERE / "favicon.svg").write_text(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='14' fill='#08161a'/><circle cx='32' cy='30' r='12' fill='{DAWN}'/><rect y='34' width='64' height='30' fill='#08161a'/><path d='M10 42h44M16 50h32' stroke='{DUSK}' stroke-width='3' stroke-linecap='round'/></svg>")
ic = Image.new("RGB", (180, 180), "#08161a"); d = ImageDraw.Draw(ic)
d.ellipse((56, 50, 124, 118), fill=DAWN); d.rectangle((0, 96, 180, 180), fill="#08161a")
d.line((28, 118, 152, 118), fill=DUSK, width=8); d.line((45, 141, 135, 141), fill=DUSK, width=8)
ic.save(HERE / "apple-touch-icon.png"); ic.resize((48, 48), Image.LANCZOS).save(HERE / "favicon.ico", sizes=[(48, 48)])

# ---------- pull design from the approved preview ----------
styles = re.findall(r"<style>(.*?)</style>", SRC, re.S)
css = h4to3(recolor(styles[1]))
css = swap(css, "font:300 26px/1 var(--f-body)", "font:400 26px/1 var(--f-body)")
js = must(r"<script>\n(\(function\(\)\{.*?\}\)\(\);)\n</script>", SRC).group(1)

def section(id_):
    return h4to3(must(rf'(<section class="[^"]*" id="{id_}".*?</section>)', SRC).group(1))

S = {k: section(k) for k in ["houses", "lake", "experiences", "location", "reviews", "gallery", "faq", "contact"]}
HERO = must(r'(<header class="hero" id="top">.*?</header>)', SRC).group(1)
FACTS = must(r'(<div class="facts">.*?</div>\n</div>)', SRC).group(1)
BOOKBAR = must(r'(<div class="bookbar".*?</div>)', SRC).group(1)
BOOKBAR = "<nav" + BOOKBAR[4:-6] + "</nav>"
LIGHTBOX = must(r'(<div class="lb".*?</div>)', SRC).group(1)

# lake stage: photo shows by default; the 3D scene replaces it once the library has loaded
S["lake"] = swap(S["lake"], '<div class="lake-stage" id="lakeStage">', '<div class="lake-stage nofx" id="lakeStage">')
S["lake"] = swap(S["lake"], 'alt="Aerial photo of the private lake with Sunrise and Sunset on the shore" hidden>', 'alt="Aerial photo of the private lake with Sunrise on the shore" loading="lazy">')
S["lake"] = swap(S["lake"], '<a href="#houses" style="color:var(--dawn)">View Sunrise</a>', '<a href="{root}sunrise/" style="color:var(--dawn)">View Sunrise</a>')
# experiences rail: drop the two weakest photos
S["experiences"] = re.sub(r'<figure class="exp"><img src="p/(?:sunset-hottub-night|bass-shore)\.jpg".*?</figure>\s*', "", S["experiences"], flags=re.S)
assert S["experiences"].count('<figure class="exp">') == 4
S["experiences"] = swap(S["experiences"], 'alt="Covered pergola lounge at Sunrise facing the sunrise"', 'alt="Covered patio lounge at Sunset facing the morning sun over the lake"')
S["experiences"] = swap(S["experiences"], "<h3>Coffee under the pergola</h3>", "<h3>Coffee on the patio</h3>")
# reviews: a swipeable rail instead of an auto-moving marquee
S["reviews"] = swap(S["reviews"], '<div class="marquee" id="marquee">', '<div class="marquee" id="marquee" tabindex="0" aria-label="Guest reviews, scroll sideways">')

# ---------- extra css ----------
css += r"""
/* ===== multi-page additions ===== */
[hidden]{display:none!important}
body{margin:0}
figure{margin:0}
:root{--twilight:%(tw)s}
html{scroll-padding-bottom:84px}
html[data-tone=dawn]{--accent:var(--dawn)} html[data-tone=dusk]{--accent:var(--dusk)}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%%);white-space:nowrap}
.skip{position:absolute;left:-999px;top:0;background:var(--mist);color:var(--ink);padding:10px 14px;z-index:99;border-radius:0 0 8px 0}
.skip:focus{left:0}
.nav-links a[aria-current="page"]{color:var(--mist)}
.nav:not(.solid) .nav-links a,.nav:not(.solid) .brand span{color:var(--mist);text-shadow:0 1px 8px rgba(4,12,14,.85)}
.nav-right{display:flex;align-items:center;gap:10px}
.nav-right .nav-links{margin-right:16px}
.menu{display:none;width:44px;height:44px;border-radius:999px;border:1px solid color-mix(in srgb,var(--mist) 35%%,transparent);background:color-mix(in srgb,var(--ink) 40%%,transparent);color:var(--mist);cursor:pointer;font-size:18px;line-height:1}
@media (max-width:860px){
  .menu{display:inline-grid;place-items:center}
  .nav-links{display:none;position:absolute;top:68px;left:0;right:0;flex-direction:column;gap:4px;padding:14px var(--gut-r) 22px var(--gut-l);background:var(--ink);border-bottom:1px solid var(--line);font-size:18px}
  .nav-right .nav-links{margin-right:0}
  .nav-links.open{display:flex}
  .nav-links a,.nav:not(.solid) .nav-links a{padding:12px 0;color:var(--mist);text-shadow:none}
  .brand b{font-size:16px;white-space:nowrap}
  .brand span{display:none}
  .nav .btn{white-space:nowrap;padding:.7em .95em;font-size:12.5px;min-height:44px}
  .nav .btn .arr{display:none}
}
/* heroes: readable labels over photos */
.hero-shade{background:linear-gradient(180deg,rgba(8,22,26,.74) 0,rgba(8,22,26,.26) 16%%,rgba(8,22,26,.5) 46%%,rgba(8,22,26,.95) 100%%),linear-gradient(90deg,rgba(8,22,26,.55),transparent 62%%)}
@media (max-width:700px){.hero-shade{background:linear-gradient(180deg,rgba(8,22,26,.78) 0,rgba(8,22,26,.42) 18%%,rgba(8,22,26,.62) 46%%,rgba(8,22,26,.96) 100%%)}}
.hero .eyebrow,.phero .eyebrow,.phero .crumbs,.phero .crumbs a{color:var(--mist)!important;text-shadow:0 1px 12px rgba(4,12,14,.95),0 0 2px rgba(4,12,14,.8)}
.house h3 a{text-decoration:none;color:inherit}
.more{display:inline-block;font:600 14px/1 var(--f-body);text-decoration:none;border-bottom:1px solid currentColor;padding:12px 0 4px;align-self:flex-start}
.house-foot{flex-wrap:nowrap;align-items:flex-end}
.house-foot small{max-width:26ch}
@media (max-width:520px){.house-foot{flex-wrap:wrap}}
.phero{position:relative;margin-top:-68px;min-height:min(680px,80svh);display:flex;align-items:flex-end;overflow:hidden;isolation:isolate}
@media (max-width:700px){.phero{min-height:min(760px,88svh)}}
.phero .bg{position:absolute;inset:0;width:100%%;height:100%%;object-fit:cover;z-index:-2}
.phero .hero-shade{z-index:-1}
.phero-copy{padding-block:130px 48px;width:100%%}
.phero h1{font-size:clamp(42px,7.4vw,98px);max-width:13ch;text-shadow:0 2px 30px rgba(4,12,14,.6)}
.phero h1 em{font-style:italic}
.phero .lede{max-width:54ch;margin-top:20px;font-size:clamp(16px,1.7vw,19px);text-shadow:0 1px 14px rgba(4,12,14,.8)}
.phead{padding-block:clamp(56px,8vw,110px) clamp(8px,2vw,24px)}
.phead h1{font-size:clamp(42px,6.6vw,88px);max-width:16ch}
.phead p.lede{color:var(--mist-dim);max-width:60ch;margin-top:18px;font-size:clamp(16px,1.6vw,18px)}
.crumbs{font:500 12px/1.4 var(--f-mono);letter-spacing:.1em;text-transform:uppercase;color:var(--mist-dim);margin-bottom:14px}
.crumbs a{text-decoration:none;display:inline-block;padding:12px 0}
.crumbs a:hover{color:var(--mist)}
.split{display:grid;grid-template-columns:1.1fr 1fr;gap:clamp(30px,5vw,80px);align-items:start}
@media (max-width:900px){.split{grid-template-columns:1fr}}
.prose h2{font-size:clamp(32px,4vw,52px);margin-bottom:18px}
.prose p{color:var(--mist-dim);max-width:60ch}
.prose p+p{margin-top:14px}
.prose a:not(.more){color:var(--mist)}
.panel{padding:clamp(22px,3vw,34px);border-radius:22px;background:var(--ink-2);border:1px solid var(--line)}
.panel h3{font-size:28px;margin-bottom:14px}
.list{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:0 28px}
.list li{padding:12px 0;border-bottom:1px solid var(--line);font-size:15px}
@media (max-width:900px){.list{grid-template-columns:1fr 1fr}}
@media (max-width:520px){.list{grid-template-columns:1fr}}
.kv div{display:flex;justify-content:space-between;gap:16px;padding:12px 0;border-bottom:1px solid var(--line);font-size:15px}
.kv div span:first-child{color:var(--mist-dim)}
.kv div span:last-child{text-align:right}
.rooms{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.rooms li{padding:20px 22px;border-radius:18px;background:var(--ink-2);border:1px solid var(--line)}
.rooms li span{display:block;font-size:13px;letter-spacing:.04em;color:var(--mist-dim);margin-bottom:6px}
.rooms li b{font-size:18px;font-weight:500}
.rooms-note{margin-top:16px;font-size:15px;color:var(--mist-dim)}
@media (max-width:900px){.rooms{grid-template-columns:repeat(2,1fr)}}
@media (max-width:520px){.rooms{grid-template-columns:1fr}}
.facts .specs b{font-size:clamp(34px,4vw,50px)}
.facts .specs div{padding:26px 0}
.facts .specs div+div{padding-left:18px}
.facts .specs b.word{font-style:italic;font-size:clamp(22px,2.3vw,32px);line-height:1.5;white-space:nowrap}
@media (max-width:700px){.facts .specs{grid-template-columns:repeat(2,1fr)!important}.facts .specs div:nth-child(3){padding-left:0;border-left:0}.facts .specs div:nth-child(n+3){border-top:1px solid var(--line)}.facts .specs div:nth-child(5){grid-column:1/-1;padding-left:0;border-left:0}}
.sec.tight .sec-head h2,.sec.tight .faq h2{font-size:clamp(30px,3.4vw,46px)}
.quotes{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px}
.quotes .q{width:auto}
/* reviews rail */
.marquee{animation:none;width:auto;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding-left:var(--gut-l);padding:0 var(--gut-r) 14px var(--gut-l);scrollbar-width:thin;scrollbar-color:var(--line) transparent}
.marquee .q{scroll-snap-align:start}
@media (min-width:1280px){.marquee{padding-left:calc((100vw - var(--maxw))/2 + 16px);scroll-padding-left:calc((100vw - var(--maxw))/2 + 16px)}}
/* house photo sets */
.grid[data-only]{columns:auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));grid-auto-rows:clamp(180px,18vw,240px);gap:12px}
.grid[data-only] figure{margin:0}
.grid[data-only] img{height:100%%;object-fit:cover}
.grid figcaption.concept{font-size:12px}
.cta{display:flex;flex-wrap:wrap;gap:18px 40px;align-items:center;justify-content:space-between;padding:clamp(26px,4vw,48px);border-radius:26px;border:1px solid var(--line);background:linear-gradient(100deg, color-mix(in srgb,var(--dawn) 18%%, var(--ink-2)), var(--ink-2) 42%%, color-mix(in srgb,var(--dusk) 16%%, var(--ink-2)) 78%%, color-mix(in srgb,var(--twilight) 16%%, var(--ink-2)))}
.together{background:linear-gradient(100deg, color-mix(in srgb,var(--dawn) 16%%, var(--ink-2)), var(--ink-2) 42%%, color-mix(in srgb,var(--dusk) 14%%, var(--ink-2)) 78%%, color-mix(in srgb,var(--twilight) 14%%, var(--ink-2)))}
input[type=range]::-webkit-slider-runnable-track{background:linear-gradient(90deg,var(--dawn),#bfe0f2 45%%,var(--dusk) 86%%,var(--twilight))}
input[type=range]::-moz-range-track{background:linear-gradient(90deg,var(--dawn),#bfe0f2 45%%,var(--dusk) 86%%,var(--twilight))}
.cta h2{font-size:clamp(32px,4.4vw,56px);max-width:16ch}
.cta p{color:var(--mist-dim);max-width:52ch;margin-top:8px}
.cta-btns{display:flex;flex-wrap:wrap;gap:10px}
.t-dawn{color:var(--dawn)} .t-dusk{color:var(--dusk)}
.b-dawn{background:var(--dawn)!important;color:var(--ink)} .b-dusk{background:var(--dusk)!important;color:var(--ink)}
.foot-nav{display:flex;flex-wrap:wrap;gap:0 22px;margin-bottom:22px;font-size:14px}
.foot-nav a{text-decoration:none;color:var(--mist-dim);padding:10px 0}
.foot-nav a:hover{color:var(--mist)}
.sec.tight{padding-top:0}
.narrow{max-width:860px}
/* booking bar: out of the tab order while hidden */
.bookbar{visibility:hidden;transition:transform .45s cubic-bezier(.2,.7,.2,1),visibility 0s .45s}
.bookbar.show{visibility:visible;transition-delay:0s}
.bookbar .btn{min-height:44px}
/* 3D lake */
.lake-card{z-index:2}
.lake-stage.nofx .lake-ui,.lake-stage.nofx .lake-note{display:none}
.lake-note{font-size:12px}
/* forms, pills, small labels */
form input,form select,form textarea,.filters button,.copy{border-color:#527378}
.filters button{padding:14px 18px}
.copy{min-height:44px;padding-inline:16px}
.reach a.val{text-decoration:none;color:inherit;border-bottom:1px solid var(--line)}
.form-note.err{color:var(--dusk)}
.specs span,.stop .d small,.house-tag,.fact span,form label,.reach .lbl,.pin .lab{font-size:12px;letter-spacing:.1em}
.brand span{font-size:10.5px}
/* lightbox controls */
.lb .pv,.lb .nx{transform:translateY(-50%%)}
.lb p{padding-inline:16px}
@media (max-width:700px){.lb .pv,.lb .nx{top:auto;bottom:calc(env(safe-area-inset-bottom,0px) + 56px);transform:none}.lb{padding-bottom:calc(env(safe-area-inset-bottom,0px) + 120px)}}
@media (prefers-reduced-motion: reduce){.touch-hint i{animation:none}.exp img,.grid img,.btn,.bookbar{transition:none}.marquee{flex-wrap:nowrap;padding-inline:var(--gut-l)}}
""" % {"tw": TWILIGHT}

# ---------- patch the preview script ----------
js = h4to3(js).replace("<h4 style", "<h3 style")
js = swap(js, "const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;",
          """const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const ROOT=document.documentElement.dataset.root||'';
const menu=document.getElementById('menu'), links=document.getElementById('navLinks');
if(menu&&links){const set=o=>{links.classList.toggle('open',o);menu.setAttribute('aria-expanded',o);menu.setAttribute('aria-label',o?'Close menu':'Menu');menu.textContent=o?'\\u00d7':'\\u2630'};
  menu.addEventListener('click',()=>{const o=!links.classList.contains('open');set(o);if(o)links.querySelector('a').focus()});
  addEventListener('keydown',e=>{if(e.key==='Escape'&&links.classList.contains('open')){set(false);menu.focus()}});
  document.addEventListener('click',e=>{if(links.classList.contains('open')&&!e.target.closest('#nav'))set(false)});}""")
js = swap(js, "function onScroll(){", "let lastAc='', barBlock=false; const TONE=root.dataset.tone;\nfunction onScroll(){")
js = swap(js, "root.style.setProperty('--accent', mixHex('#e9b766','#d98c94', clamp((t-.15)/.7,0,1)));",
          "if(!TONE){const ac=mixHex('#e9b766','#d98c94', clamp((t-.15)/.7,0,1)); if(ac!==lastAc){lastAc=ac; root.style.setProperty('--accent',ac);}}")
js = swap(js, "bar.classList.toggle('show', y>innerHeight*.8 && y < h-200);", "if(bar) bar.classList.toggle('show', !barBlock && y>innerHeight*.8 && y < h-200);")
js = swap(js, "addEventListener('scroll',onScroll,{passive:true}); onScroll();",
          """let ticking=false; addEventListener('scroll',()=>{if(ticking) return; ticking=true; requestAnimationFrame(()=>{ticking=false; onScroll();});},{passive:true}); onScroll();
if(bar&&'IntersectionObserver' in window){const seen=new Set(); const o=new IntersectionObserver(es=>{es.forEach(e=>e.isIntersecting?seen.add(e.target):seen.delete(e.target)); barBlock=seen.size>0; onScroll();});
  document.querySelectorAll('.cta,#inq,footer.site,.house-foot,.hero-ctas').forEach(el=>o.observe(el));}""")
# hero water: only over the lake itself, and off entirely for reduced motion
js = swap(js, "const cv=document.createElement('canvas'); const gl=", "if(!host||!img||reduce) return;\n  const cv=document.createElement('canvas'); const gl=")
js = swap(js, "float band=smoothstep(.17,.26,q.y)*smoothstep(.47,.38,q.y);", "float band=smoothstep(.355,.40,q.y)*smoothstep(.51,.465,q.y);")
js = swap(js, "document.getElementById('touchHint').style.opacity=.4", "const th=document.getElementById('touchHint'); if(th) th.style.opacity=.4")
# 3D lake: library is self-hosted and loaded only when the lake nears the screen
js = swap(js, "(function lake(){", "function initLake(){")
js = swap(js, "if(!window.THREE){fb.hidden=false;return}", "if(!stage||!window.THREE) return;")
js = js.replace("catch(e){fb.hidden=false;return}", "catch(e){return}")
js = swap(js, "stage.prepend(renderer.domElement);", "stage.prepend(renderer.domElement); stage.classList.remove('nofx'); fb.hidden=true;")
js = swap(js, "new THREE.PlaneGeometry(44,44,70,70)", "new THREE.PlaneGeometry(44,44,36,36)")
js = swap(js, """<a href="#houses" style="color:${i.c}">View ${i.title}</a>`;}""", """<a href="${ROOT}${key}/" style="color:${i.c}">View ${i.title}</a>`;}""")
js = swap(js, "out.textContent=`${h}:${String(mm).padStart(2,'0')} ${ap}`;", "out.textContent=`${h}:${String(mm).padStart(2,'0')} ${ap}`; tod.setAttribute('aria-valuetext',out.textContent);")
g0 = js.index("/* ---------- gallery ---------- */")
head = js[:g0].rstrip()
assert head.endswith("frame();\n})();")
head = head[:-len("})();")] + """}
(function(){const st=document.getElementById('lakeStage'); if(!st) return;
  const load=()=>{const s=document.createElement('script'); s.src=ROOT+'js/three.min.js'; s.onload=initLake; document.head.appendChild(s);};
  if('IntersectionObserver' in window) new IntersectionObserver((e,o)=>{if(!e[0].isIntersecting) return; o.disconnect(); load();},{rootMargin:'700px'}).observe(st); else load();
})();
"""
tail = """
/* ---------- gallery + lightbox (photos are in the HTML; this adds filters and the viewer) ---------- */
(function(){
const grid=document.getElementById('grid'); if(!grid) return;
const figs=[...grid.querySelectorAll('figure')];
document.querySelectorAll('.filters button').forEach(b=>b.addEventListener('click',()=>{
  document.querySelectorAll('.filters button').forEach(x=>x.setAttribute('aria-pressed',x===b)); const f=b.dataset.f;
  figs.forEach(fg=>fg.hidden=!(f==='all'||fg.dataset.tags.split(' ').includes(f)));}));
const lb=document.getElementById('lb'), lbImg=document.getElementById('lbImg'), lbCap=document.getElementById('lbCap'); let cur=null,last=null;
const behind=()=>document.querySelectorAll('main,nav.nav,footer.site,#bookbar');
const vis=()=>figs.filter(f=>!f.hidden);
function show(f){cur=f; const im=f.querySelector('img'); lbImg.src=im.dataset.full||im.currentSrc||im.src; lbImg.alt=im.alt; lbCap.textContent=im.alt; lb.hidden=false; document.body.style.overflow='hidden'; behind().forEach(e=>e.inert=true); if(!lb.contains(document.activeElement)) lb.querySelector('.x').focus();}
function step(d){const v=vis(); show(v[(v.indexOf(cur)+d+v.length)%v.length]);}
function close(){lb.hidden=true; document.body.style.overflow=''; behind().forEach(e=>e.inert=false); if(last){last.focus();last=null}}
grid.addEventListener('click',e=>{const f=e.target.closest('figure'); if(f){last=f;show(f)}});
grid.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){const f=e.target.closest('figure'); if(f){e.preventDefault(); last=f; show(f)}}});
lb.querySelector('.x').onclick=close; lb.querySelector('.pv').onclick=()=>step(-1); lb.querySelector('.nx').onclick=()=>step(1);
lb.addEventListener('click',e=>{if(e.target===lb) close()});
addEventListener('keydown',e=>{if(lb.hidden) return; if(e.key==='Escape') close(); if(e.key==='ArrowRight') step(1); if(e.key==='ArrowLeft') step(-1);
  if(e.key==='Tab'){const b=[...lb.querySelectorAll('button')]; const i=b.indexOf(document.activeElement); e.preventDefault(); b[(i+(e.shiftKey?-1:1)+b.length)%b.length].focus();}});
let sx=null; lb.addEventListener('touchstart',e=>{sx=e.touches[0].clientX},{passive:true}); lb.addEventListener('touchend',e=>{if(sx===null) return; const dx=e.changedTouches[0].clientX-sx; if(Math.abs(dx)>50) step(dx<0?1:-1); sx=null;});
})();

/* copy buttons */
document.querySelectorAll('.copy').forEach(b=>b.addEventListener('click',()=>{const el=document.getElementById(b.dataset.copy), t=el.textContent;
  const done=()=>{b.textContent='Copied';setTimeout(()=>b.textContent='Copy',1600)};
  const pick=()=>{const r=document.createRange();r.selectNodeContents(el);const s=getSelection();s.removeAllRanges();s.addRange(r);b.textContent='Selected'};
  if(navigator.clipboard) navigator.clipboard.writeText(t).then(done).catch(pick); else pick();
}));

/* inquiry form: opens the guest's email app with the details filled in */
const inq=document.getElementById('inq');
if(inq) inq.addEventListener('submit',e=>{e.preventDefault(); const n=document.getElementById('formNote');
  const el=id=>document.getElementById(id), v=id=>el(id).value.trim();
  const fail=(msg,id)=>{n.textContent=msg; n.classList.remove('ok'); n.classList.add('err'); el(id).setAttribute('aria-invalid','true'); el(id).focus();};
  ['f-name','f-email','f-out','f-guests'].forEach(id=>el(id).removeAttribute('aria-invalid'));
  if(!v('f-name')) return fail('Please add your name so we can reply.','f-name');
  if(!/^\\S+@\\S+\\.\\S+$/.test(v('f-email'))) return fail('Please add a valid email so we can reply.','f-email');
  if(v('f-in')&&v('f-out')&&v('f-out')<=v('f-in')) return fail('Your departure date needs to be after your arrival date.','f-out');
  if(v('f-guests')&&(+v('f-guests')<1||+v('f-guests')>30)) return fail('The two homes together sleep up to 30 guests.','f-guests');
  const body=`Name: ${v('f-name')}\\nEmail: ${v('f-email')}\\nHouse: ${v('f-house')}\\nGuests: ${v('f-guests')}\\nArrive: ${v('f-in')}\\nDepart: ${v('f-out')}\\n\\n${v('f-msg')}`;
  location.href='mailto:%s?subject='+encodeURIComponent('Stay inquiry: '+v('f-house'))+'&body='+encodeURIComponent(body);
  n.textContent='Your email app should open with your details filled in. If it does not, call or email us using the details on this page.'; n.classList.remove('err'); n.classList.add('ok');});
})();""".replace("mailto:%s?", f"mailto:{EMAIL}?")
js = recolor(head + tail)

(HERE / "css").mkdir(exist_ok=True); (HERE / "js").mkdir(exist_ok=True)
(HERE / "css" / "site.css").write_text(css.strip() + "\n", encoding="utf8")
(HERE / "js" / "site.js").write_text(js.strip() + "\n", encoding="utf8")

# ---------- shared page chrome ----------
NAV = [("sunrise/", "Sunrise"), ("sunset/", "Sunset"), ("lake/", "The Lake"), ("location/", "Location"), ("gallery/", "Gallery"), ("faq/", "FAQ & Contact")]
NEWTAB = '<span class="vh"> (opens in a new tab)</span>'

def finish(body, root):
    def dims(m):
        tag = m.group(0)
        if "width=" in tag:
            return tag
        w, h = SIZE[m.group(1)]
        return tag[:-1] + f' width="{w}" height="{h}">'
    for old, new in RENAME.items():
        body = body.replace(f'"p/{old}.jpg"', f'"p/{new}.jpg"')
    body = re.sub(r'<img\b[^>]*\bsrc="p/([\w-]+)\.jpg"[^>]*>', dims, body)
    body = re.sub(r'<img\b[^>]*loading="lazy"[^>]*>', lambda m: m.group(0).replace('src="p/', 'src="p/t/'), body)
    return body.replace('src="p/', f'src="{root}p/').replace('data-full="p/', f'data-full="{root}p/').replace("{root}", root)

def page(path, title, desc, body, schema, og="og-home", preload=None, tone=None, out=None, root=None, index=True):
    if root is None:
        root = "../" * (0 if path == "" else path.strip("/").count("/") + 1)
    url = f"{DOMAIN}/{path}"
    home = root or "./"
    links = "".join(f'<a href="{root}{h}"{" aria-current=\"page\"" if h == path else ""}>{htmllib.escape(t)}</a>' for h, t in NAV)
    robots = "index,follow,max-image-preview:large" if (LIVE and index) else "noindex,nofollow"
    ld = f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": schema}, ensure_ascii=False)}</script>\n' if schema else ""
    pre = f'<link rel="preload" as="image" href="{root}{preload}" fetchpriority="high">\n' if preload else ""
    canon = f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n' if index else ""
    doc = f"""<!doctype html>
<html lang="en" data-root="{root}"{f' data-tone="{tone}"' if tone else ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{htmllib.escape(title)}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
{canon}<meta name="theme-color" content="#08161a">
<meta property="og:type" content="website">
<meta property="og:locale" content="en_US">
<meta property="og:site_name" content="Signature Lake Reserve">
<meta property="og:title" content="{htmllib.escape(title)}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{DOMAIN}/p/{og}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{DOMAIN}/p/{og}.jpg">
<link rel="icon" href="{root}favicon.ico" sizes="48x48">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400;1,6..96,400&family=Manrope:wght@400;500;600;700&family=DM+Mono:wght@400;500&display=swap">
{pre}<link rel="stylesheet" href="{root}css/site.css">
{ld}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<nav class="nav" id="nav" aria-label="Primary">
  <div class="wrap nav-in">
    <a class="brand" href="{home}" aria-label="Signature Lake Reserve, home"><b>Signature Lake Reserve</b><span>Grain Valley · Missouri</span></a>
    <div class="nav-right">
      <div class="nav-links" id="navLinks">{links}</div>
      <a class="btn btn-solid" href="{root}#houses">Check dates <span class="arr">→</span></a>
      <button class="menu" id="menu" type="button" aria-label="Menu" aria-expanded="false" aria-controls="navLinks">☰</button>
    </div>
  </div>
</nav>
<main id="main">
{finish(body, root)}
</main>
<footer class="site">
  <div class="wrap">
    <nav class="foot-nav" aria-label="Footer"><a href="{home}">Home</a>{"".join(f'<a href="{root}{h}">{htmllib.escape(t)}</a>' for h, t in NAV)}<a href="{BOOK['sunrise']}" target="_blank" rel="noopener">Book Sunrise{NEWTAB}</a><a href="{BOOK['sunset']}" target="_blank" rel="noopener">Book Sunset{NEWTAB}</a></nav>
    <div class="foot">
      <span>© {datetime.date.today().year} Signature Retreats LLC · Signature Lake Reserve</span>
      <span>30107 &amp; 30301 E Argo Rd · Grain Valley, MO 64029 · <a href="tel:{TEL}" style="text-decoration:none">{PHONE}</a></span>
    </div>
  </div>
</footer>
{BOOKBAR}
{LIGHTBOX}
<script src="{root}js/site.js" defer></script>
</body>
</html>
"""
    out = out or (HERE / path / "index.html")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf8")
    return url

# ---------- structured data ----------
STREET = {"sunrise": "30107 E Argo Rd", "sunset": "30301 E Argo Rd"}
def addr(street):
    return {"@type": "PostalAddress", "streetAddress": street, "addressLocality": "Grain Valley", "addressRegion": "MO", "postalCode": "64029", "addressCountry": "US"}
ADDRESS = {"@type": "PostalAddress", "streetAddress": "30107 E Argo Rd", "addressLocality": "Grain Valley", "addressRegion": "MO", "postalCode": "64029", "addressCountry": "US"}
GEO = {"@type": "GeoCoordinates", "latitude": 39.065, "longitude": -94.226}
def feat(name, value=True):
    return {"@type": "LocationFeatureSpecification", "name": name, "value": value}
BUSINESS = {"@type": "LodgingBusiness", "@id": f"{DOMAIN}/#business", "name": "Signature Lake Reserve", "url": f"{DOMAIN}/",
            "description": "Two lakefront vacation homes, Sunrise and Sunset, on a private stocked 12-acre lake in Grain Valley, Missouri, 16 miles from Arrowhead and Kauffman stadiums.",
            "image": [f"{DOMAIN}/p/og-home.jpg", f"{DOMAIN}/p/sr-aerial-pool.jpg", f"{DOMAIN}/p/ss-deck-lounge.jpg"],
            "telephone": "+1-202-276-7014", "email": EMAIL, "address": ADDRESS, "geo": GEO, "checkoutTime": "11:00",
            "amenityFeature": [feat("Private stocked 12-acre lake"), feat("Hot tub at each home")],
            "containsPlace": [{"@id": f"{DOMAIN}/sunrise/#rental"}, {"@id": f"{DOMAIN}/sunset/#rental"}]}
WEBSITE = {"@type": "WebSite", "@id": f"{DOMAIN}/#website", "url": f"{DOMAIN}/", "name": "Signature Lake Reserve", "publisher": {"@id": f"{DOMAIN}/#business"}}

def crumbs(name, path):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{DOMAIN}/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": f"{DOMAIN}/{path}"}]}

def rental(key, name, desc, checkin, beds, rooms, baths, guests, pets, feats):
    imgs = [(f if f.startswith("http") else f"{DOMAIN}/p/{f}.jpg") for f, _, tags in PHOTOS if key in tags.split() and "concept" not in tags]
    return {"@type": "VacationRental", "@id": f"{DOMAIN}/{key}/#rental", "additionalType": "House", "identifier": f"slr-{key}",
            "name": f"{name} at Signature Lake Reserve", "url": f"{DOMAIN}/{key}/", "description": desc, "image": imgs,
            "address": addr(STREET[key]), "geo": GEO, "telephone": "+1-202-276-7014", "checkinTime": checkin, "checkoutTime": "11:00",
            "brand": {"@type": "Brand", "name": "Signature Lake Reserve"}, "knowsLanguage": "en-US",
            "containedInPlace": {"@id": f"{DOMAIN}/#business"},
            "containsPlace": {"@type": "Accommodation", "additionalType": "EntirePlace", "numberOfBedrooms": rooms, "numberOfBathroomsTotal": baths,
                              "occupancy": {"@type": "QuantitativeValue", "value": guests}, "petsAllowed": pets, "bed": beds,
                              "amenityFeature": [feat(*f) if isinstance(f, tuple) else feat(f) for f in feats] + [feat("petsAllowed", pets)]}}

def faq_schema(qas):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": htmllib.unescape(q), "acceptedAnswer": {"@type": "Answer", "text": htmllib.unescape(a)}} for q, a in qas]}

def faq_html(qas):
    return "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in qas)

def quote(text, who, cls, house):
    return f'<figure class="q"><blockquote>“{text}”</blockquote><footer><span><b>{who}</b></span><span class="{cls}">{house}</span></footer></figure>'

def cta(h2, text):
    return f"""<section class="sec tight"><div class="wrap"><div class="cta rv">
  <div><h2>{h2}</h2><p>{text}</p></div>
  <div class="cta-btns"><a class="btn b-dawn" href="{BOOK['sunrise']}" target="_blank" rel="noopener">Book Sunrise{NEWTAB} <span class="arr">→</span></a><a class="btn b-dusk" href="{BOOK['sunset']}" target="_blank" rel="noopener">Book Sunset{NEWTAB} <span class="arr">→</span></a><a class="btn btn-ghost" href="{{root}}faq/#contact">Ask a question</a></div>
</div></div></section>"""

urls = []

# ---------- HOME ----------
houses = S["houses"]
houses = swap(houses, "<h2>Two homes, one shoreline. Pick your hour.</h2>", "<h2>Two lake house rentals near Kansas City, on one private lake.</h2>")
houses = swap(houses, "<h3>Sunrise</h3>", '<h3><a href="{root}sunrise/">Sunrise</a></h3>')
houses = swap(houses, "<h3>Sunset</h3>", '<h3><a href="{root}sunset/">Sunset</a></h3>')
houses = swap(houses, '<li class="hl">', "<li>", count=4)
houses = swap(houses, '<li>Garage</li></ul>', '<li>Garage</li></ul>\n          <a class="more t-dawn" href="{root}sunrise/">Tour Sunrise, the house with the heated pool →</a>')
houses = swap(houses, '<li>Workspace</li></ul>', '<li>Workspace</li><li>Pool expected Mar 15, 2027</li></ul>\n          <a class="more t-dusk" href="{root}sunset/">Tour Sunset, the pet-friendly house →</a>')
houses = swap(houses, "<small>Check-in 4 PM · Check-out 11 AM · Pool expected Mar 15, 2027</small>", "<small>Check-in 4 PM · Check-out 11 AM</small>")
houses = swap(houses, 'href="#contact"', 'href="{root}faq/#contact"')
houses = houses.replace('See dates &amp; book <span class="arr">', f'See dates &amp; book{NEWTAB} <span class="arr">')
hero = HERO
hero = swap(hero, 'alt="Sunrise over the private lake, seen from the covered pergola lounge at Sunrise house"', 'alt="Morning sun over the private lake, seen from the covered patio lounge at Sunset"')
hero = swap(hero, "A private, stocked 12-acre lake · minutes from Kansas City", "A private, stocked 12-acre lake near Kansas City")
lake_home = swap(S["lake"], "<h2>Twelve private acres of water, stocked for you.</h2>", "<h2>One private lake. Explore it in 3D.</h2>")
i = lake_home.rindex("</div>\n</section>")
lake_home = lake_home[:i] + '<p style="margin-top:28px;display:flex;flex-wrap:wrap;gap:6px 28px"><a class="more" href="{root}lake/">More about the private fishing lake →</a><a class="more" href="{root}location/">16 miles from Arrowhead: see the location →</a></p>\n  ' + lake_home[i:]
home = "\n".join([hero, FACTS, houses, lake_home, S["reviews"],
                  '<div style="height:clamp(72px,10vw,140px)"></div>',
                  cta("Pick your dates. The lake is waiting.", "Check live availability and book direct, or ask us about taking both homes for your group.")])
HOME_TITLE = "Lake House Rentals Near Kansas City | Signature Lake Reserve"
HOME_DESC = "Two lakefront vacation homes on a private, stocked 12-acre lake in Grain Valley, MO, near Kansas City. Heated pool, hot tubs, sleeps 30. Book direct."

def webp_for(rel):
    """Writes a WebP twin next to a JPG (only when missing or older)."""
    src = HERE / rel
    dst = src.with_suffix(".webp")
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        Image.open(src).convert("RGB").save(dst, "WEBP", quality=72, method=6)

def picturize(body, root):
    """Wraps each JPG <img> in a <picture> with a WebP source, keeping the JPG as the fallback."""
    def rep(m):
        tag = m.group(0)
        srcset = re.search(r'srcset="([^"]+)"', tag)
        sizes = re.search(r'sizes="([^"]+)"', tag)
        ss = srcset.group(1) if srcset else re.search(r'\bsrc="([^"]+)"', tag).group(1)
        for u in re.findall(r'(\S+?\.jpg)', ss):
            webp_for(u[len(root):])
        sz = f' sizes="{sizes.group(1)}"' if sizes else ""
        return f'<picture><source type="image/webp" srcset="{ss.replace(".jpg", ".webp")}"{sz}>{tag}</picture>'
    return re.sub(r'<img\b[^>]*\.jpg"[^>]*>', rep, body)

def ga4_head():
    if not (GA4_ID and LIVE):
        return ""
    return (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>\n'
            "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag('js',new Date());"
            f"gtag('config','{GA4_ID}',{{linker:{{domains:['signaturelakereserve.guestybookings.com']}}}});</script>\n")

def home_page(out, root, index=True, preview=False):
    """The redesigned home page (approved Dec 4). Body lives in _source/home.html; head and SEO are generated here."""
    body = (HERE / "_source" / "home.html").read_text(encoding="utf8")
    note = ' This is a review copy for partners; <a href="../">the live home page is here</a>.' if preview else ""
    for k, v in {"{root}": root, "{home}": root or "./", "{book_sunrise}": BOOK["sunrise"], "{book_sunset}": BOOK["sunset"],
                 "{tel}": TEL, "{phone}": PHONE, "{year}": str(datetime.date.today().year), "{preview_note}": note}.items():
        body = body.replace(k, v)
    assert "{" not in re.sub(r"<style.*?</style>|style=\"[^\"]*\"", "", body, flags=re.S), "unfilled placeholder in home.html"
    body = picturize(body, root)
    robots = "index,follow,max-image-preview:large" if (LIVE and index) else "noindex,nofollow"
    title = HOME_TITLE if not preview else "Preview: " + HOME_TITLE
    ld = json.dumps({"@context": "https://schema.org", "@graph": [WEBSITE, BUSINESS]}, ensure_ascii=False)
    doc = f"""<!doctype html>
<html lang="en" data-root="{root}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{htmllib.escape(title)}</title>
<meta name="description" content="{HOME_DESC}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{DOMAIN}/">
<meta name="theme-color" content="#f4efe6">
<meta property="og:type" content="website">
<meta property="og:locale" content="en_US">
<meta property="og:site_name" content="Signature Lake Reserve">
<meta property="og:url" content="{DOMAIN}/">
<meta property="og:title" content="{htmllib.escape(HOME_TITLE)}">
<meta property="og:description" content="{HOME_DESC}">
<meta property="og:image" content="{DOMAIN}/p/og-home.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Morning sun over the private lake from the patio lounge at Sunset">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{htmllib.escape(HOME_TITLE)}">
<meta name="twitter:description" content="{HOME_DESC}">
<meta name="twitter:image" content="{DOMAIN}/p/og-home.jpg">
<link rel="icon" href="{root}favicon.ico" sizes="48x48">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}apple-touch-icon.png">
<link rel="preload" as="font" type="font/woff2" href="{root}fonts/libre-caslon-display-latin-400-normal.woff2" crossorigin>
<link rel="preload" as="font" type="font/woff2" href="{root}fonts/hanken-grotesk-latin-wght-normal.woff2" crossorigin>
<link rel="preload" as="image" type="image/webp" imagesrcset="{root}p/t/ss-patio-sun.webp 900w, {root}p/ss-patio-sun.webp 1620w" imagesizes="100vw" fetchpriority="high">
<style>{(HERE / "css" / "home.css").read_text(encoding="utf8").replace("url(../fonts/", "url(" + root + "fonts/")}</style>
<script type="application/ld+json">{ld}</script>
{ga4_head() if (index and not preview) else ""}</head>
<body>
{body}
<script src="{root}js/home.js" defer></script>
</body>
</html>
"""
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf8")
    return f"{DOMAIN}/"

if CLASSIC_HOME:
    urls.append(page("", "Lake House Rentals Near Kansas City | Signature Lake Reserve",
         "Two lakefront vacation homes on a private, stocked 12-acre lake in Grain Valley, MO. Heated pool, hot tubs, fishing dock. Sleeps 30. 16 miles to Arrowhead.",
         home, [WEBSITE, BUSINESS], preload="p/ss-patio-sun.jpg"))
else:
    urls.append(home_page(HERE / "index.html", ""))
home_page(HERE / "preview" / "index.html", "../", index=False, preview=True)

# ---------- HOUSE PAGES ----------
def house_page(key, name, tone, hero_img, hero_alt, pos, h1, lede, specs, about, amenities, facts, quotes, qas, schema_obj, title, desc, photos_h2, rooms, rooms_sub, rooms_note=""):
    specs_html = "".join(f"<div><b{' class=\"word t-' + tone + '\"' if not v[0].isdigit() else ''}>{v}</b><span>{k}</span></div>" for k, v in specs)
    body = f"""<header class="phero">
  <img class="bg" src="p/{hero_img}.jpg" alt="{hero_alt}" fetchpriority="high" style="object-position:{pos}">
  <div class="hero-shade"></div>
  <div class="wrap phero-copy">
    <p class="crumbs"><a href="{{root}}">Home</a> / {name}</p>
    <p class="eyebrow">Signature Lake Reserve · Grain Valley, Missouri</p>
    <h1>{h1}</h1>
    <p class="lede">{lede}</p>
    <div class="hero-ctas"><a class="btn b-{tone}" href="{BOOK[key]}" target="_blank" rel="noopener">See dates &amp; book{NEWTAB} <span class="arr">→</span></a><a class="btn btn-ghost" href="#photos">See the photos</a></div>
  </div>
</header>
<div class="facts"><div class="wrap"><div class="specs" style="border:0;grid-template-columns:repeat(5,1fr)">{specs_html}</div></div></div>
<section class="sec"><div class="wrap split">
  <div class="prose rv">{about}</div>
  <div class="panel rv"><h3>Good to know</h3><div class="kv">{"".join(f"<div><span>{k}</span><span>{v}</span></div>" for k, v in facts)}</div></div>
</div></section>
<section class="sec tight" id="bedrooms"><div class="wrap">
  <div class="sec-head rv"><div><p class="eyebrow t-{tone}">Bedrooms</p><h2>Where everyone sleeps.</h2></div><p>{rooms_sub}</p></div>
  <ul class="rooms rv">{"".join(f"<li><span>{r}</span><b>{b}</b></li>" for r, b in rooms)}</ul>
  {f'<p class="rooms-note rv">{rooms_note}</p>' if rooms_note else ''}
</div></section>
<section class="sec tight"><div class="wrap">
  <div class="sec-head rv"><div><p class="eyebrow t-{tone}">Amenities</p><h2>What's at {name}.</h2></div><p>Everything listed here is at the house and included in your stay.</p></div>
  <ul class="list rv">{"".join(f"<li>{a}</li>" for a in amenities)}</ul>
</div></section>
<section class="sec tight" id="photos"><div class="wrap">
  <div class="sec-head rv"><div><p class="eyebrow t-{tone}">Photos</p><h2>{photos_h2}</h2></div><p>Tap any photo to open it full screen. <a href="{{root}}gallery/">See the full gallery</a>.</p></div>
  <div class="grid" id="grid" data-only="{key}">{figures(key)}</div>
</div></section>
<section class="sec tight"><div class="wrap">
  <div class="sec-head rv"><div><p class="eyebrow t-{tone}">Guest reviews</p><h2>What guests say about {name}.</h2></div><p>From past stays at {name}.</p></div>
  <div class="quotes rv">{quotes}</div>
</div></section>
<section class="sec tight"><div class="wrap faq">
  <div class="rv"><p class="eyebrow t-{tone}">Questions</p><h2>{name}, answered.</h2></div>
  <div>{faq_html(qas)}</div>
</div></section>
{cta(f"Book {name}, or take both homes.", "Sunrise and Sunset together sleep up to 30 across 11 bedrooms, with the whole lake to yourselves.")}"""
    urls.append(page(f"{key}/", title, desc, body, [schema_obj, crumbs(name, f"{key}/"), faq_schema(qas)], og=f"og-{key}", preload=f"p/{hero_img}.jpg", tone=tone))

sr_q = [("How many guests does Sunrise sleep?", "Sunrise sleeps up to 14 guests in 5 bedrooms with 7 beds and 3.5 bathrooms. There are three king bedrooms, including the primary, and two upstairs rooms that each have a full and a twin. A queen inflatable bed is also available."),
        ("Is the pool at Sunrise heated?", "Yes. Sunrise has a heated outdoor pool and a private hot tub beside the lake."),
        ("Can we fish from Sunrise?", "Yes. Sunrise has its own dock on the private 12-acre lake. Guests catch bass and crappie. Please release any fish longer than 15 inches."),
        ("Are pets allowed at Sunrise?", "No, Sunrise does not allow pets. Sunset, the second home on the same lake, is pet friendly."),
        ("How far is Sunrise from Arrowhead Stadium?", "About 16 miles. GEHA Field at Arrowhead and Kauffman Stadium are in the same sports complex.")]
house_page("sunrise", "Sunrise", "dawn", "sr-aerial-pool", "Aerial view of Sunrise lake house with its pool, hot tub and dock on the private lake", "50% 60%",
    "<em class='t-dawn'>Sunrise.</em> The lake house with the heated pool.",
    "A 5-bedroom lakefront home for up to 14 guests, with a heated pool, hot tub, fishing dock and home gym on a private 12-acre lake near Kansas City.",
    [("Bedrooms", "5"), ("Baths", "3.5"), ("Beds", "7"), ("Guests", "14"), ("Signature feature", "Heated pool")],
    """<h2>The resort side of the lake.</h2>
<p>Sunrise is a private lakefront vacation rental in Grain Valley, Missouri, about 16 miles from Arrowhead Stadium. The heated pool, hot tub, grill and outdoor bar sit a few steps from the dock, so the whole group stays together outside.</p>
<p>Inside there are five bedrooms, a great room with a stone fireplace, a full kitchen, a theater room, a bar and a home gym. Mornings start on the dock as the sun comes up over the water.</p>
<p>The house suits family reunions, group getaways and game weekends. Kids and infants are welcome. Bringing a dog? <a href="{root}sunset/">Sunset, the pet-friendly house</a>, is on the same lake.</p>""",
    ["Heated outdoor pool", "Private hot tub", "Fishing dock on the lake", "Fire pit lounge", "Covered patio", "Outdoor bar and grill", "Theater room", "Indoor bar", "Home gym", "Stone fireplace", "Full kitchen and coffee maker", "Washer and dryer", "WiFi and workspace", "Air conditioning and heating", "Garage"],
    [("Address", "30107 E Argo Rd, Grain Valley, MO 64029"), ("Check-in", "3 PM"), ("Check-out", "11 AM"), ("Sleeps", "14 guests"), ("Bedrooms", "5"), ("Bathrooms", "3.5"), ("Children", "Kids and infants welcome"), ("Pets", "Not allowed"), ("Smoking", "Not allowed"), ("Parties and events", "Not allowed")],
    quote("The heated pool was such a hit even in October!", "Courtney · Airbnb · Oct 2026", "h-sunrise", "Sunrise")
    + quote("One of the highlights was fishing right from the dock. We had so much fun and caught several bass and crappie!", "Stacey · Airbnb · Sep 2026", "h-sunrise", "Sunrise")
    + quote("The outdoor space felt like our own private resort, with a pool, hot tub, full grill, bar, and plenty of room to enjoy.", "Emalee · Airbnb · Aug 2026", "h-sunrise", "Sunrise"),
    sr_q,
    rental("sunrise", "Sunrise", "5-bedroom lakefront vacation rental with a heated pool, hot tub, fishing dock and gym on a private 12-acre lake in Grain Valley, Missouri. Sleeps 14.",
           "15:00", [{"@type": "BedDetails", "numberOfBeds": 3, "typeOfBed": "King"}, {"@type": "BedDetails", "numberOfBeds": 2, "typeOfBed": "Full"}, {"@type": "BedDetails", "numberOfBeds": 2, "typeOfBed": "Single"}, {"@type": "BedDetails", "numberOfBeds": 1, "typeOfBed": "Air mattress"}], 5, 3.5, 14, False,
           ["pool", ("poolType", "Outdoor"), "hotTub", "gymFitnessEquipment", "fireplace", "kitchen", "washerDryer", "wifi", "ac", "heating", "outdoorGrill", "childFriendly"]),
    "Sunrise Lake House with Heated Pool, Sleeps 14 | Near Kansas City",
    "Sunrise is a 5-bedroom lakefront rental in Grain Valley, MO with a heated pool, hot tub, fishing dock and gym. Sleeps 14. 16 miles from Arrowhead Stadium.",
    "Sunrise, inside and out.",
    [("Primary bedroom", "1 king"), ("Upstairs bedroom 1", "1 king"), ("Upstairs bedroom 2", "1 king"), ("Upstairs bedroom 3", "1 full and 1 twin"), ("Upstairs bedroom 4", "1 full and 1 twin")],
    "Five bedrooms and seven beds, for up to 14 guests.",
    "A queen inflatable bed is also at the house for extra guests.")

ss_q = [("How many guests does Sunset sleep?", "Sunset sleeps up to 16 guests in 6 bedrooms with 10 beds and 4 bathrooms. Four bedrooms have a king bed, one of them with a twin bunk bed as well, and two main-floor rooms each have a full and a twin."),
        ("Is Sunset pet friendly?", "Yes. Dogs are welcome at Sunset, and a pet fee applies."),
        ("Does Sunset have a pool?", "A new outdoor pool is under construction and is expected to open March 15, 2027, weather permitting. Sunset has a private hot tub now. If the pool matters for your dates, please check with us before you book."),
        ("Can we use the lake from Sunset?", "Yes. Sunset sits on the same private 12-acre lake as Sunrise. Fishing is welcome, with catch and release for fish longer than 15 inches. Outside watercraft are not allowed."),
        ("How far is Sunset from Kansas City?", "Sunset is in Grain Valley, about 16 miles from Arrowhead and Kauffman stadiums and roughly 25 miles from downtown Kansas City.")]
house_page("sunset", "Sunset", "dusk", "ss-deck-lounge", "The covered lake-view deck at Sunset with lounge seating above the water", "60% 50%",
    "<em class='t-dusk'>Sunset.</em> The big, pet-friendly lake house.",
    "A 6-bedroom lakefront home for up to 16 guests, with a covered balcony, private hot tub and indoor fireplace on a private 12-acre lake near Kansas City.",
    [("Bedrooms", "6"), ("Baths", "4"), ("Beds", "10"), ("Guests", "16"), ("Signature feature", "Dogs welcome")],
    """<h2>Built for golden hour.</h2>
<p>Sunset is the larger of the two homes at Signature Lake Reserve in Grain Valley, Missouri. Its covered balcony looks straight down the lake, with lounge and dining seating for the whole group.</p>
<p>The house has six bedrooms, four bathrooms, an indoor fireplace, a sound system and a private hot tub. Your dog is welcome too.</p>
<p>A new outdoor pool is under construction and is expected to open March 15, 2027. Want a pool now? <a href="{root}sunrise/">Sunrise has the heated pool</a>.</p>""",
    ["Covered lake-view balcony", "Covered patio lounge by the hot tub", "Private hot tub", "Pet friendly", "Indoor fireplace", "Sound system", "Full kitchen with dishwasher", "Washer and dryer", "Workspace", "Private stocked lake"],
    [("Address", "30301 E Argo Rd, Grain Valley, MO 64029"), ("Check-in", "4 PM"), ("Check-out", "11 AM"), ("Sleeps", "16 guests"), ("Bedrooms", "6"), ("Bathrooms", "4"), ("Pets", "Dogs welcome, pet fee applies"), ("Pool", "Expected March 15, 2027")],
    quote("Such a great stay for me and my friends. A beautiful view, everything was so cozy and welcoming, and very pet friendly with dog bowls ready.", "Beverly · Colorado", "h-sunset", "Sunset")
    + quote("Place was very beautiful inside and out!", "Wayne · Nebraska", "h-sunset", "Sunset")
    + quote("Good spot! Family had a great time.", "Damon · Texas", "h-sunset", "Sunset"),
    ss_q,
    rental("sunset", "Sunset", "6-bedroom pet-friendly lakefront vacation rental with a covered balcony, hot tub and indoor fireplace on a private 12-acre lake in Grain Valley, Missouri. Sleeps 16.",
           "16:00", [{"@type": "BedDetails", "numberOfBeds": 4, "typeOfBed": "King"}, {"@type": "BedDetails", "numberOfBeds": 2, "typeOfBed": "Full"}, {"@type": "BedDetails", "numberOfBeds": 4, "typeOfBed": "Single"}], 6, 4, 16, True, ["hotTub", "balcony", "fireplace", "kitchen", "washerDryer"]),
    "Sunset Lake House, Pet Friendly, Sleeps 16 | Near Kansas City",
    "Sunset is a 6-bedroom, pet-friendly lakefront rental in Grain Valley, MO with a covered balcony, hot tub and fireplace. Sleeps 16. 16 miles from Arrowhead.",
    "Sunset, inside and out.",
    [("Primary bedroom", "1 king"), ("Main floor bedroom 1", "1 king"), ("Main floor bedroom 2", "1 full and 1 twin"), ("Main floor bedroom 3", "1 full and 1 twin"), ("Lower level bedroom 1", "1 king and a twin bunk bed"), ("Lower level bedroom 2", "1 king")],
    "Six bedrooms and ten beds, for up to 16 guests.")

# ---------- LAKE ----------
lake_body = f"""<header class="phero">
  <img class="bg" src="p/ss-lake.jpg" alt="The private lake in the evening light, seen from the Sunset shoreline" fetchpriority="high" style="object-position:50% 60%">
  <div class="hero-shade"></div>
  <div class="wrap phero-copy">
    <p class="crumbs"><a href="{{root}}">Home</a> / The Lake</p>
    <p class="eyebrow">Private · stocked · 12 acres</p>
    <h1>A private fishing lake, all to yourselves.</h1>
    <p class="lede">Both homes sit on a 12-acre private lake in Grain Valley, Missouri. Guests catch bass and crappie from the dock and the shore, and no outside boats are allowed.</p>
  </div>
</header>
{S["lake"]}
{S["experiences"]}
<section class="sec tight"><div class="wrap split">
  <div class="prose rv"><h2>Fishing at the Reserve.</h2>
    <p>The lake is stocked and private to guests of Sunrise and Sunset. You can fish from the <a href="{{root}}sunrise/">Sunrise dock</a> or anywhere along the shoreline, and dusk and dawn are the best times.</p>
    <p>Bring your own rods and tackle. Please release any fish longer than 15 inches so the lake stays healthy for the next guests.</p></div>
  <div class="panel rv"><h3>Lake rules</h3><div class="kv">
    <div><span>Fishing</span><span>Welcome, bass and crappie</span></div>
    <div><span>Catch and release</span><span>Fish over 15 inches</span></div>
    <div><span>Outside watercraft</span><span>Not allowed</span></div>
    <div><span>Access</span><span>Guests of the Reserve only</span></div></div></div>
</div></section>
{cta("Stay on the water.", "Choose the house with the dock and pool, or the one with the balcony. Both face the lake.")}"""
urls.append(page("lake/", "Private Fishing Lake House Near Kansas City | Signature Lake Reserve",
     "Stay on a private, stocked 12-acre lake in Grain Valley, MO. Fish for bass and crappie from the dock at two lakefront vacation homes near Kansas City.",
     lake_body, [crumbs("The Lake", "lake/")], og="og-lake", preload="p/ss-lake.jpg"))

# ---------- LOCATION ----------
loc = swap(S["location"], 'style="padding-top:0"', "")
loc_q = [("How far is Signature Lake Reserve from Arrowhead Stadium?", "About 16 miles. GEHA Field at Arrowhead and Kauffman Stadium share the Truman Sports Complex."),
         ("How far is it from downtown Kansas City?", "Roughly 25 miles to downtown Kansas City, including the Power &amp; Light District and the Crossroads."),
         ("Where is Grain Valley, Missouri?", "Grain Valley is in Jackson County, just east of Kansas City. The Reserve is on East Argo Road.")]
loc_body = f"""<header class="phero">
  <img class="bg" src="p/sr-aerial-lake-2.jpg" alt="Aerial view of the private 12-acre lake and the woods around it in Grain Valley" fetchpriority="high" style="object-position:50% 45%">
  <div class="hero-shade"></div>
  <div class="wrap phero-copy">
    <p class="crumbs"><a href="{{root}}">Home</a> / Location</p>
    <p class="eyebrow">Grain Valley, Missouri · east of Kansas City</p>
    <h1>A lake house 16 miles from Arrowhead.</h1>
    <p class="lede">Signature Lake Reserve is a private lake retreat close to Kansas City. It works for Chiefs and Royals weekends, family reunions and group trips of up to 30.</p>
  </div>
</header>
{loc}
<section class="sec tight"><div class="wrap split">
  <div class="prose rv"><h2>Room for the whole group.</h2>
    <p>Book both homes and your group has 11 bedrooms, two hot tubs, a heated pool and a private lake, with nobody else on the water.</p>
    <p><a href="{{root}}sunrise/">Sunrise, the 5-bedroom house with the heated pool</a>, sleeps 14. <a href="{{root}}sunset/">Sunset, the pet-friendly 6-bedroom house</a>, sleeps 16. Each has its own kitchen and plenty of outdoor seating, a short walk apart.</p>
    <p><a class="more" href="{{root}}faq/#contact">Ask about both homes →</a></p></div>
  <div class="rv">{faq_html(loc_q)}</div>
</div></section>
{cta("Game day starts at the lake.", "Check live availability for your dates and book direct.")}"""
urls.append(page("location/", "Vacation Rental Near Arrowhead Stadium | Signature Lake Reserve",
     "Lakefront vacation homes in Grain Valley, MO, 16 miles from Arrowhead and Kauffman stadiums for Chiefs and Royals weekends. Sleeps up to 30.",
     loc_body, [crumbs("Location", "location/"), faq_schema(loc_q)], og="og-sunrise", preload="p/sr-aerial-lake-2.jpg"))

# ---------- GALLERY ----------
filters = must(r'(<div class="filters".*?</div>)', S["gallery"]).group(1)
gal_body = f"""<header class="phead"><div class="wrap">
  <p class="crumbs"><a href="{{root}}">Home</a> / Gallery</p>
  <p class="eyebrow">Gallery</p>
  <h1>Photos of Sunrise, Sunset and the lake.</h1>
  <p class="lede">Every photo was taken at Signature Lake Reserve, most by a professional photographer. Tap one to open it full screen. The Sunset pool is shown as a concept rendering until it opens.</p>
</div></header>
<section class="sec" style="padding-top:36px"><div class="wrap">{filters}
<div class="grid" id="grid">{figures()}</div></div></section>
{cta("Seen enough?", "Check live availability for Sunrise and Sunset and book direct.")}"""
urls.append(page("gallery/", "Photos | Signature Lake Reserve Lake Houses, Grain Valley MO",
     "Photos of the Sunrise and Sunset lake houses, the private 12-acre lake, pool, hot tubs, decks and interiors at Signature Lake Reserve near Kansas City.",
     gal_body, [crumbs("Gallery", "gallery/")]))

# ---------- FAQ + CONTACT ----------
all_q = [("Where exactly is Signature Lake Reserve?", "On East Argo Road in Grain Valley, Missouri, just east of Kansas City. Both homes are on the same private 12-acre lake, about 16 miles from Arrowhead and Kauffman stadiums."),
         ("How many guests can stay?", "Sunrise sleeps 14 in 5 bedrooms. Sunset sleeps 16 in 6 bedrooms. Booked together, the two homes sleep up to 30 across 11 bedrooms."),
         ("What are check-in and check-out times?", "Sunrise checks in at 3 PM and Sunset at 4 PM. Both check out at 11 AM."),
         ("Can I bring my dog?", "Yes, at Sunset, which is pet friendly. A pet fee applies. Sunrise does not allow pets."),
         ("Can we fish and use the lake?", "Yes. Fishing is welcome; please catch and release any fish longer than 15 inches. You're welcome to use the lake, but outside watercraft aren't allowed."),
         ("Do both houses have a pool and hot tub?", "Both homes have a private hot tub. Sunrise has a heated outdoor pool. Sunset's new pool is expected to open March 15, 2027, weather permitting. If the pool matters for your dates, please check with us before you book."),
         ("Are parties or events allowed?", "Sunrise does not allow parties or events. For Sunset, or for a group booking both homes, please ask us before you book."),
         ("Can I book directly on this site?", "Yes. Choose a house and select \"See dates &amp; book\" to check live availability and book directly.")]
contact = S["contact"]
contact = swap(contact, "Preview only: this form will be connected to your inbox when the site goes live.", "Sending opens your email app with these details filled in.")
contact = swap(contact, f'<span class="val" id="phone">{PHONE}</span>', f'<a class="val" id="phone" href="tel:{TEL}">{PHONE}</a>')
contact = swap(contact, f'<span class="val" id="email">{EMAIL}</span>', f'<a class="val" id="email" href="mailto:{EMAIL}">{EMAIL}</a>')
contact = swap(contact, '<label for="f-name">Name<input', '<label for="f-name">Name (required)<input')
contact = swap(contact, '<label for="f-email">Email<input', '<label for="f-email">Email (required)<input')
faq_body = f"""<header class="phead"><div class="wrap">
  <p class="crumbs"><a href="{{root}}">Home</a> / FAQ &amp; Contact</p>
  <p class="eyebrow">Plan your stay</p>
  <h1>Questions, answered.</h1>
  <p class="lede">The details guests ask about most. If yours isn't here, call or email and we'll help.</p>
</div></header>
<section class="sec" style="padding-block:36px clamp(56px,7vw,96px)"><div class="wrap"><div class="narrow">{faq_html(all_q)}</div></div></section>
{contact}"""
urls.append(page("faq/", "FAQ & Contact | Signature Lake Reserve, Grain Valley MO",
     "Answers about check-in times, pets, fishing, the pool and hot tubs, group size and booking at Signature Lake Reserve, plus how to reach us.",
     faq_body, [crumbs("FAQ & Contact", "faq/"), faq_schema(all_q)]))

# ---------- 404 (served by GitHub Pages at any depth, so it uses absolute paths), sitemap, robots ----------
page("404.html", "Page not found | Signature Lake Reserve", "That page isn't here.",
     '<header class="phead"><div class="wrap"><p class="eyebrow">404</p><h1>That page drifted off.</h1><p class="lede">Head back to the lake.</p><p style="margin-top:26px"><a class="btn btn-solid" href="{root}">Back to home <span class="arr">→</span></a></p></div></header><div style="height:120px"></div>',
     [], out=HERE / "404.html", root=BASE, index=False)
today = datetime.date.today().isoformat()
(HERE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
(HERE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /_source/\nDisallow: /build.py\nSitemap: {DOMAIN}/sitemap.xml\n")
(HERE / ".nojekyll").write_text("")
if LIVE:
    (HERE / "CNAME").write_text("www.signaturelake-reserve.com\n")
print("built", len(urls), "pages;", "LIVE" if LIVE else "STAGING (noindex)")
