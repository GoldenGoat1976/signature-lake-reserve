#!/usr/bin/env python3
"""Builds the Signature Lake Reserve static site into this folder.
Run: python3 build.py            (staging: pages carry noindex)
     python3 build.py --live     (production: indexable)
"""
import re, sys, json, pathlib, datetime

HERE = pathlib.Path(__file__).parent
SRC = (HERE / "_source" / "preview.html").read_text(encoding="utf8")
LIVE = "--live" in sys.argv
DOMAIN = "https://www.signaturelake-reserve.com"
PHONE = "(202) 276-7014"
EMAIL = "schermatt@gmail.com"
BOOK = {
    "sunrise": "https://signaturelakereserve.guestybookings.com/en/properties/6ae16d256dc53d005a17af46",
    "sunset": "https://signaturelakereserve.guestybookings.com/en/properties/6aa320a77f0d430019ee7854",
}

def must(pattern, text, flags=re.S):
    m = re.search(pattern, text, flags)
    assert m, f"pattern not found: {pattern[:60]}"
    return m

def swap(text, old, new, count=1):
    assert text.count(old) == count, f"expected {count} of {old[:50]!r}, found {text.count(old)}"
    return text.replace(old, new)

# ---------- pull design from the approved preview ----------
styles = re.findall(r"<style>(.*?)</style>", SRC, re.S)
css = styles[1]
js = must(r"<script>\n(\(function\(\)\{.*?\}\)\(\);)\n</script>", SRC).group(1)

def section(id_):
    return must(rf'(<section class="[^"]*" id="{id_}".*?</section>)', SRC).group(1)

S = {k: section(k) for k in ["houses", "lake", "experiences", "location", "reviews", "gallery", "faq", "contact"]}
HERO = must(r'(<header class="hero" id="top">.*?</header>)', SRC).group(1)
FACTS = must(r'(<div class="facts">.*?</div>\n</div>)', SRC).group(1)
BOOKBAR = must(r'(<div class="bookbar".*?</div>)', SRC).group(1)
LIGHTBOX = must(r'(<div class="lb".*?</div>)', SRC).group(1)

# ---------- extra css for the multi-page site ----------
css += r"""
/* ===== multi-page additions ===== */
[hidden]{display:none!important}
.skip{position:absolute;left:-999px;top:0;background:var(--mist);color:var(--ink);padding:10px 14px;z-index:99;border-radius:0 0 8px 0}
.skip:focus{left:0}
.nav-links a[aria-current="page"]{color:var(--mist)}
.nav-right{display:flex;align-items:center;gap:10px}
.menu{display:none;width:44px;height:44px;border-radius:999px;border:1px solid var(--line);background:transparent;color:var(--mist);cursor:pointer;font-size:18px;line-height:1}
@media (max-width:860px){
  .menu{display:inline-grid;place-items:center}
  .nav-links{display:none;position:absolute;top:68px;left:0;right:0;flex-direction:column;gap:4px;padding:14px var(--gut-r) 22px var(--gut-l);background:var(--ink);border-bottom:1px solid var(--line);font-size:18px}
  .nav-links.open{display:flex}
  .nav-links a{padding:10px 0;color:var(--mist)}
  .brand b{font-size:16px;white-space:nowrap}
  .nav .btn{white-space:nowrap;padding:.7em .95em;font-size:12.5px}
  .nav .btn .arr{display:none}
}
.house h3 a{text-decoration:none;color:inherit}
.more{font:600 14px/1 var(--f-body);text-decoration:none;border-bottom:1px solid currentColor;padding-bottom:3px;align-self:flex-start}
.phero{position:relative;margin-top:-68px;min-height:min(680px,80svh);display:flex;align-items:flex-end;overflow:hidden;isolation:isolate}
.phero .bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2}
.phero .hero-shade{z-index:-1}
.phero-copy{padding-block:130px 48px;width:100%}
.phero h1{font-size:clamp(42px,7.4vw,98px);max-width:14ch;text-shadow:0 2px 30px rgba(4,12,14,.55)}
.phero h1 em{font-style:italic}
.phero .lede{max-width:56ch;margin-top:20px;font-size:clamp(16px,1.7vw,19px);text-shadow:0 1px 14px rgba(4,12,14,.7)}
.phead{padding-block:clamp(56px,8vw,110px) clamp(8px,2vw,24px)}
.phead h1{font-size:clamp(42px,6.6vw,88px);max-width:16ch}
.phead p.lede{color:var(--mist-dim);max-width:60ch;margin-top:18px;font-size:clamp(16px,1.6vw,18px)}
.crumbs{font:500 11px/1.4 var(--f-mono);letter-spacing:.12em;text-transform:uppercase;color:var(--mist-dim);margin-bottom:18px}
.crumbs a{text-decoration:none}
.crumbs a:hover{color:var(--mist)}
.split{display:grid;grid-template-columns:1.1fr 1fr;gap:clamp(30px,5vw,80px);align-items:start}
@media (max-width:900px){.split{grid-template-columns:1fr}}
.prose h2{font-size:clamp(34px,4.4vw,58px);margin-bottom:18px}
.prose p{color:var(--mist-dim);max-width:60ch}
.prose p+p{margin-top:14px}
.panel{padding:clamp(22px,3vw,34px);border-radius:22px;background:var(--ink-2);border:1px solid var(--line)}
.panel h3{font-size:28px;margin-bottom:14px}
.list{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:0 24px}
.list li{padding:11px 0;border-bottom:1px solid var(--line);font-size:15px}
@media (max-width:520px){.list{grid-template-columns:1fr}}
.kv{display:grid;gap:0}
.kv div{display:flex;justify-content:space-between;gap:16px;padding:12px 0;border-bottom:1px solid var(--line);font-size:15px}
.kv div span:first-child{color:var(--mist-dim)}
.quotes{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px}
.quotes .q{width:auto}
.cta{display:flex;flex-wrap:wrap;gap:18px 40px;align-items:center;justify-content:space-between;padding:clamp(26px,4vw,48px);border-radius:26px;border:1px solid var(--line);background:linear-gradient(100deg, color-mix(in srgb,var(--dawn) 16%, var(--ink-2)), var(--ink-2) 45%, color-mix(in srgb,var(--dusk) 16%, var(--ink-2)))}
.cta h2{font-size:clamp(32px,4.4vw,56px);max-width:16ch}
.cta p{color:var(--mist-dim);max-width:52ch;margin-top:8px}
.cta-btns{display:flex;flex-wrap:wrap;gap:10px}
.t-dawn{color:var(--dawn)} .t-dusk{color:var(--dusk)}
.b-dawn{background:var(--dawn)!important;color:var(--ink)} .b-dusk{background:var(--dusk)!important;color:var(--ink)}
.foot-nav{display:flex;flex-wrap:wrap;gap:8px 22px;margin-bottom:26px;font-size:14px}
.foot-nav a{text-decoration:none;color:var(--mist-dim)}
.foot-nav a:hover{color:var(--mist)}
.sec.tight{padding-top:0}
"""

# ---------- patch the preview script so it runs on every page ----------
js = swap(js, "const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;",
          "const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;\nconst ROOT=document.documentElement.dataset.root||'';\n"
          "const menu=document.getElementById('menu'), links=document.getElementById('navLinks');\n"
          "if(menu&&links){menu.addEventListener('click',()=>{const o=links.classList.toggle('open');menu.setAttribute('aria-expanded',o);menu.textContent=o?'\\u00d7':'\\u2630';});}")
js = swap(js, "bar.classList.toggle('show',", "if(bar) bar.classList.toggle('show',")
js = swap(js, "const cv=document.createElement('canvas'); const gl=", "if(!host||!img) return;\n  const cv=document.createElement('canvas'); const gl=")
js = swap(js, "document.getElementById('touchHint').style.opacity=.4", "const th=document.getElementById('touchHint'); if(th) th.style.opacity=.4")
js = swap(js, "if(!window.THREE){fb.hidden=false;return}", "if(!stage) return;\n  if(!window.THREE){fb.hidden=false;return}")
js = swap(js, """<a href="#houses" style="color:${i.c}">View ${i.title}</a>`;}""", """<a href="${ROOT}${key}/" style="color:${i.c}">View ${i.title}</a>`;}""")
# gallery block -> guarded, root-aware, optional per-house filter
g0 = js.index("/* ---------- gallery ---------- */")
g1 = js.index("/* reviews: duplicate for seamless loop */")
gal = js[g0:g1]
gal = swap(gal, "const grid=document.getElementById('grid');", "const grid=document.getElementById('grid'); if(!grid) return; const only=grid.dataset.only||'';")
gal = swap(gal, "grid.innerHTML=photos.map((p,i)=>`", "grid.innerHTML=photos.map((p,i)=>(only&&!p[2].split(' ').includes(only))?'':`")
gal = swap(gal, 'src="p/${p[0]}.jpg"', 'src="${ROOT}p/${p[0]}.jpg"')
gal = swap(gal, "lbImg.src=`p/${photos[i][0]}.jpg`", "lbImg.src=`${ROOT}p/${photos[i][0]}.jpg`")
gal = swap(gal, "['sunset-hottub-night','Sunset hot tub at night','sunset']", "['sunset-hottub-night','The Sunrise hot tub under the pergola after dark','sunrise lake']")
gal = swap(gal, "['deck-lounge','Lake-view deck lounge','lake']", "['deck-lounge','Lake-view deck lounge at Sunset','sunset lake']")
tail = js[g1:]
tail = swap(tail, "const mq=document.getElementById('marquee'); if(!reduce) mq.innerHTML", "const mq=document.getElementById('marquee'); if(mq&&!reduce) mq.innerHTML")
f0 = tail.index("/* form (preview) */")
tail = tail[:f0] + """/* inquiry form: opens the guest's email app with the details filled in */
const inq=document.getElementById('inq');
if(inq) inq.addEventListener('submit',e=>{e.preventDefault(); const n=document.getElementById('formNote');
  const v=id=>document.getElementById(id).value.trim();
  if(!v('f-name')||!/^\\S+@\\S+\\.\\S+$/.test(v('f-email'))){n.textContent='Please add your name and a valid email so we can reply.';n.classList.remove('ok');return}
  const body=`Name: ${v('f-name')}\\nEmail: ${v('f-email')}\\nHouse: ${v('f-house')}\\nGuests: ${v('f-guests')}\\nArrive: ${v('f-in')}\\nDepart: ${v('f-out')}\\n\\n${v('f-msg')}`;
  location.href='mailto:%s?subject='+encodeURIComponent('Stay inquiry: '+v('f-house'))+'&body='+encodeURIComponent(body);
  n.textContent='Your email app should open with your details filled in. If it does not, email or call us using the details on this page.'; n.classList.add('ok');});
})();""" % EMAIL
js = js[:g0] + "(function(){\n" + gal + "})();\n" + tail

# ---------- palette: sampled from the property's own dawn and dusk photos ----------
DAWN, DUSK, TWILIGHT = "#f2bd77", "#ee8262", "#8f9fe0"   # apricot-gold sunrise, coral sunset, periwinkle twilight
def recolor(t):
    for old, new in [("#e9b766", DAWN), ("#d98c94", DUSK), ("#9fd0e0", "#bfe0f2"),
                     ("'#d8879a','#b98a99','#ff8f6b',.85,'#e6a0aa','#4a4a62'", "'#e98f6c','#a98aa6','#ff8a5c',.85,'#e8a58e','#484a68'")]:
        t = t.replace(old, new)
    return t
css = recolor(css) + """
:root{--twilight:%s}
.cta{background:linear-gradient(100deg, color-mix(in srgb,var(--dawn) 18%%, var(--ink-2)), var(--ink-2) 42%%, color-mix(in srgb,var(--dusk) 16%%, var(--ink-2)) 78%%, color-mix(in srgb,var(--twilight) 16%%, var(--ink-2)))}
.together{background:linear-gradient(100deg, color-mix(in srgb,var(--dawn) 16%%, var(--ink-2)), var(--ink-2) 42%%, color-mix(in srgb,var(--dusk) 14%%, var(--ink-2)) 78%%, color-mix(in srgb,var(--twilight) 14%%, var(--ink-2)))}
input[type=range]::-webkit-slider-runnable-track{background:linear-gradient(90deg,var(--dawn),#bfe0f2 45%%,var(--dusk) 86%%,var(--twilight))}
input[type=range]::-moz-range-track{background:linear-gradient(90deg,var(--dawn),#bfe0f2 45%%,var(--dusk) 86%%,var(--twilight))}
""" % TWILIGHT
js = recolor(js)
(HERE / "css").mkdir(exist_ok=True); (HERE / "js").mkdir(exist_ok=True)
(HERE / "css" / "site.css").write_text(css.strip() + "\n", encoding="utf8")
(HERE / "js" / "site.js").write_text(js.strip() + "\n", encoding="utf8")

# ---------- shared page chrome ----------
NAV = [("sunrise/", "Sunrise"), ("sunset/", "Sunset"), ("lake/", "The Lake"), ("location/", "Location"), ("gallery/", "Gallery"), ("faq/", "FAQ & Contact")]
FAVICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%2308161a'/%3E%3Ccircle cx='32' cy='30' r='12' fill='%23f2bd77'/%3E%3Crect y='34' width='64' height='30' fill='%2308161a'/%3E%3Cpath d='M10 42h44M16 50h32' stroke='%23ee8262' stroke-width='3' stroke-linecap='round'/%3E%3C/svg%3E"

def fix_paths(html, root):
    return html.replace('src="p/', f'src="{root}p/')

def page(path, title, desc, body, schema, image="p/sunrise-pergola.jpg", three=False, preload=None):
    depth = 0 if path == "" else path.strip("/").count("/") + 1
    root = "../" * depth
    url = f"{DOMAIN}/{path}"
    links = "".join(f'<a href="{root}{h}"{" aria-current=\"page\"" if h == path else ""}>{t}</a>' for h, t in NAV)
    robots = "index,follow,max-image-preview:large" if LIVE else "noindex,nofollow"
    graph = json.dumps({"@context": "https://schema.org", "@graph": schema}, ensure_ascii=False)
    pre = f'<link rel="preload" as="image" href="{root}{preload}" fetchpriority="high">\n' if preload else ""
    html = f"""<!doctype html>
<html lang="en" data-root="{root}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#08161a">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Signature Lake Reserve">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMAIN}/{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="geo.region" content="US-MO">
<meta name="geo.placename" content="Grain Valley">
<link rel="icon" href="{FAVICON}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400..700;1,6..96,400..600&family=Manrope:wght@400;500;600;700&family=DM+Mono:wght@400;500&display=swap">
{pre}<link rel="stylesheet" href="{root}css/site.css">
<script type="application/ld+json">{graph}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<nav class="nav" id="nav" aria-label="Primary">
  <div class="wrap nav-in">
    <a class="brand" href="{root or './'}" aria-label="Signature Lake Reserve, home"><b>Signature Lake Reserve</b><span>Grain Valley · Missouri</span></a>
    <div class="nav-links" id="navLinks">{links}</div>
    <div class="nav-right">
      <a class="btn btn-solid" href="{root}#houses">Check dates <span class="arr">→</span></a>
      <button class="menu" id="menu" type="button" aria-label="Menu" aria-expanded="false" aria-controls="navLinks">☰</button>
    </div>
  </div>
</nav>
<main id="main">
{fix_paths(body, root).replace("{root}", root)}
</main>
<footer class="site">
  <div class="wrap">
    <nav class="foot-nav" aria-label="Footer"><a href="{root or './'}">Home</a>{"".join(f'<a href="{root}{h}">{t}</a>' for h, t in NAV)}<a href="{BOOK['sunrise']}" target="_blank" rel="noopener">Book Sunrise</a><a href="{BOOK['sunset']}" target="_blank" rel="noopener">Book Sunset</a></nav>
    <div class="foot">
      <span>© {datetime.date.today().year} Signature Retreats LLC · Signature Lake Reserve</span>
      <span>E Argo Rd · Grain Valley, MO 64029 · {PHONE}</span>
    </div>
  </div>
</footer>
{BOOKBAR}
{LIGHTBOX}
{'<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js" defer></script>' if three else ''}
<script src="{root}js/site.js" defer></script>
</body>
</html>
"""
    out = HERE / path / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf8")
    return url

ADDRESS = {"@type": "PostalAddress", "streetAddress": "E Argo Rd", "addressLocality": "Grain Valley", "addressRegion": "MO", "postalCode": "64029", "addressCountry": "US"}
GEO = {"@type": "GeoCoordinates", "latitude": 39.065, "longitude": -94.226}
BUSINESS = {"@type": "LodgingBusiness", "@id": f"{DOMAIN}/#business", "name": "Signature Lake Reserve", "url": f"{DOMAIN}/",
            "description": "Two lakefront vacation homes, Sunrise and Sunset, on a private stocked 12-acre lake in Grain Valley, Missouri, 16 miles from Arrowhead and Kauffman stadiums.",
            "image": [f"{DOMAIN}/p/sunrise-pergola.jpg", f"{DOMAIN}/p/sunrise-aerial.jpg", f"{DOMAIN}/p/sunset-lakefront.jpg"],
            "telephone": "+1-202-276-7014", "email": EMAIL, "address": ADDRESS, "geo": GEO,
            "checkinTime": "15:00", "checkoutTime": "11:00", "petsAllowed": True,
            "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": n, "value": True} for n in ["Private lake", "Heated pool", "Hot tub", "Fishing dock", "Indoor fireplace", "Free WiFi"]]}
WEBSITE = {"@type": "WebSite", "@id": f"{DOMAIN}/#website", "url": f"{DOMAIN}/", "name": "Signature Lake Reserve"}

def crumbs(name, path):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{DOMAIN}/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": f"{DOMAIN}/{path}"}]}

def rental(key, name, desc, beds, rooms, baths, guests, pets, feats, img):
    return {"@type": "VacationRental", "@id": f"{DOMAIN}/{key}/#rental", "name": f"{name} at Signature Lake Reserve", "url": f"{DOMAIN}/{key}/",
            "description": desc, "image": [f"{DOMAIN}/p/{i}" for i in img], "address": ADDRESS, "geo": GEO, "telephone": "+1-202-276-7014",
            "petsAllowed": pets, "containedInPlace": {"@id": f"{DOMAIN}/#business"},
            "containsPlace": {"@type": "Accommodation", "additionalType": "EntirePlace", "numberOfBedrooms": rooms, "numberOfBathroomsTotal": baths,
                              "occupancy": {"@type": "QuantitativeValue", "value": guests},
                              "bed": {"@type": "BedDetails", "numberOfBeds": beds},
                              "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": f, "value": True} for f in feats]}}

def faq_schema(qas):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qas]}

def faq_html(qas):
    return "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in qas)

def quote(text, who, cls, house):
    return f'<figure class="q"><blockquote>“{text}”</blockquote><footer><span><b>{who}</b></span><span class="{cls}">{house}</span></footer></figure>'

def cta(root_h2, text):
    return f"""<section class="sec tight"><div class="wrap"><div class="cta rv">
  <div><h2>{root_h2}</h2><p>{text}</p></div>
  <div class="cta-btns"><a class="btn b-dawn" href="{BOOK['sunrise']}" target="_blank" rel="noopener">Book Sunrise <span class="arr">→</span></a><a class="btn b-dusk" href="{BOOK['sunset']}" target="_blank" rel="noopener">Book Sunset <span class="arr">→</span></a><a class="btn btn-ghost" href="{{root}}faq/#contact">Ask a question</a></div>
</div></div></section>"""

urls = []

# ---------- HOME ----------
houses = S["houses"]
houses = swap(houses, "<h3>Sunrise</h3>", '<h3><a href="{root}sunrise/">Sunrise</a></h3>')
houses = swap(houses, "<h3>Sunset</h3>", '<h3><a href="{root}sunset/">Sunset</a></h3>')
houses = swap(houses, '<li>Garage</li></ul>', '<li>Garage</li></ul>\n          <a class="more t-dawn" href="{root}sunrise/">Tour Sunrise →</a>')
houses = swap(houses, '<li>Workspace</li></ul>', '<li>Workspace</li></ul>\n          <a class="more t-dusk" href="{root}sunset/">Tour Sunset →</a>')
houses = swap(houses, 'href="#contact"', 'href="{root}faq/#contact"')
houses = swap(houses, '<li class="hl">', "<li>", count=4)
hero = swap(HERO, '<img id="heroImg" src="p/sunrise-pergola.jpg"', '<img id="heroImg" src="p/sunrise-pergola.jpg" width="1200" height="800"')
lake_home = swap(S["lake"], "<h2>Twelve private acres of water, stocked for you.</h2>", "<h2>Twelve private acres of water, stocked for you.</h2>")
home = "\n".join([hero, FACTS, houses, lake_home, S["reviews"],
                  '<div style="height:clamp(72px,10vw,140px)"></div>',
                  cta("Pick your dates. The lake is waiting.", "Check live availability and book direct, or ask us about taking both homes for your group.")])
urls.append(page("", "Lake House Rentals Near Kansas City | Signature Lake Reserve",
     "Two lakefront vacation homes on a private, stocked 12-acre lake in Grain Valley, MO. Heated pool, hot tubs, fishing dock. Sleeps 30. 16 miles to Arrowhead.",
     home, [WEBSITE, BUSINESS], three=True, preload="p/sunrise-pergola.jpg"))

# ---------- HOUSE PAGES ----------
def house_page(key, name, tone, hero_img, hero_alt, h1, lede, specs, about, amenities, facts, quotes, qas, schema_obj, title, desc):
    specs_html = "".join(f"<div><b>{v}</b><span>{k}</span></div>" for k, v in specs)
    body = f"""<header class="phero">
  <img class="bg" src="p/{hero_img}" alt="{hero_alt}" fetchpriority="high">
  <div class="hero-shade"></div>
  <div class="wrap phero-copy">
    <p class="crumbs"><a href="{{root}}">Home</a> / {name}</p>
    <p class="eyebrow t-{tone}">Signature Lake Reserve · Grain Valley, Missouri</p>
    <h1>{h1}</h1>
    <p class="lede">{lede}</p>
    <div class="hero-ctas"><a class="btn b-{tone}" href="{BOOK[key]}" target="_blank" rel="noopener">See dates &amp; book <span class="arr">→</span></a><a class="btn btn-ghost" href="#photos">See the photos</a></div>
  </div>
</header>
<div class="facts"><div class="wrap"><div class="specs" style="border:0">{specs_html}</div></div></div>
<section class="sec"><div class="wrap split">
  <div class="prose rv">{about}</div>
  <div class="panel rv"><h3>Good to know</h3><div class="kv">{"".join(f"<div><span>{k}</span><span>{v}</span></div>" for k, v in facts)}</div></div>
</div></section>
<section class="sec tight"><div class="wrap">
  <div class="sec-head rv"><div><p class="eyebrow t-{tone}">Amenities</p><h2>What's at {name}.</h2></div><p>Everything listed here is at the house and included in your stay.</p></div>
  <ul class="list rv">{"".join(f"<li>{a}</li>" for a in amenities)}</ul>
</div></section>
<section class="sec tight" id="photos"><div class="wrap">
  <div class="sec-head rv"><div><p class="eyebrow t-{tone}">Photos</p><h2>{name}, inside and out.</h2></div><p>Tap any photo to open it full screen. <a href="{{root}}gallery/">See the full gallery</a>.</p></div>
  <div class="grid" id="grid" data-only="{key}"></div>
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
    urls.append(page(f"{key}/", title, desc, body, [schema_obj, crumbs(name, f"{key}/"), faq_schema(qas)], image=f"p/{hero_img}", preload=f"p/{hero_img}"))

sr_q = [("How many guests does Sunrise sleep?", "Sunrise sleeps up to 14 guests in 5 bedrooms with 7 beds and 3.5 bathrooms. Four bedrooms have king beds, and three of those also have a bunk bed."),
        ("Is the pool at Sunrise heated?", "Yes. Sunrise has a heated outdoor pool and a private hot tub beside the lake."),
        ("Can we fish from Sunrise?", "Yes. Sunrise has its own dock on the private 12-acre lake. Guests catch bass and crappie. Please release any fish longer than 15 inches."),
        ("Are pets allowed at Sunrise?", "No, Sunrise does not allow pets. Sunset, the second home on the same lake, is pet friendly."),
        ("How far is Sunrise from Arrowhead Stadium?", "About 16 miles. GEHA Field at Arrowhead and Kauffman Stadium are in the same sports complex.")]
house_page("sunrise", "Sunrise", "dawn", "sunrise-aerial.jpg", "Aerial view of Sunrise lake house with its pool, hot tub and dock on the private lake",
    "<em class='t-dawn'>Sunrise.</em> The lake house with the heated pool.",
    "A 5-bedroom lakefront home for up to 14 guests, with a heated pool, hot tub, fishing dock and home gym on a private 12-acre lake near Kansas City.",
    [("Bedrooms", "5"), ("Baths", "3.5"), ("Beds", "7"), ("Guests", "14")],
    """<h2>The resort side of the lake.</h2>
<p>Sunrise is a private lakefront vacation rental in Grain Valley, Missouri, about 16 miles from Arrowhead Stadium. The heated pool, hot tub, grill and outdoor bar sit a few steps from the dock, so the whole group stays together outside.</p>
<p>Inside there are five bedrooms, an indoor fireplace, a full kitchen and a home gym. Mornings start under the pergola as the sun comes up over the water.</p>
<p>The house suits family reunions, group getaways and game weekends. Kids and infants are welcome.</p>""",
    ["Heated outdoor pool", "Private hot tub", "Fishing dock on the lake", "Pergola lounge facing the water", "Outdoor bar and grill", "Home gym", "Indoor fireplace", "Full kitchen and coffee maker", "Washer and dryer", "WiFi and workspace", "Air conditioning and heating", "Garage"],
    [("Check-in", "3 PM"), ("Check-out", "11 AM"), ("Sleeps", "14 guests"), ("Bedrooms", "4 king rooms, 3 with bunks, plus a 5th bedroom"), ("Children", "Kids and infants welcome"), ("Pets", "Not allowed"), ("Smoking", "Not allowed"), ("Parties and events", "Not allowed")],
    quote("The heated pool was such a hit even in October!", "Courtney · Airbnb · Oct 2026", "h-sunrise", "Sunrise")
    + quote("One of the highlights was fishing right from the dock. We had so much fun and caught several bass and crappie!", "Stacey · Airbnb · Sep 2026", "h-sunrise", "Sunrise")
    + quote("The outdoor space felt like our own private resort, with a pool, hot tub, full grill, bar, and plenty of room to enjoy.", "Emalee · Airbnb · Aug 2026", "h-sunrise", "Sunrise"),
    sr_q,
    rental("sunrise", "Sunrise", "5-bedroom lakefront vacation rental with a heated pool, hot tub, fishing dock and gym on a private 12-acre lake in Grain Valley, Missouri. Sleeps 14.", 7, 5, 3.5, 14, False,
           ["Heated pool", "Hot tub", "Fishing dock", "Gym", "Indoor fireplace", "Kitchen", "Washer", "Dryer", "WiFi", "Air conditioning", "Garage"], ["sunrise-aerial.jpg", "sunrise-pergola.jpg"]),
    "Sunrise Lake House with Heated Pool, Sleeps 14 | Near Kansas City",
    "Sunrise is a 5-bedroom lakefront rental in Grain Valley, MO with a heated pool, hot tub, fishing dock and gym. Sleeps 14. 16 miles from Arrowhead Stadium.")

ss_q = [("How many guests does Sunset sleep?", "Sunset sleeps up to 16 guests in 6 bedrooms with 8 beds and 4 bathrooms."),
        ("Is Sunset pet friendly?", "Yes. Dogs are welcome at Sunset, and a pet fee applies."),
        ("Does Sunset have a pool?", "A new outdoor pool is under construction and is expected to open March 15, 2027, weather permitting. Sunset has a private hot tub now. If the pool matters for your dates, please check with us before you book."),
        ("Can we use the lake from Sunset?", "Yes. Sunset sits on the same private 12-acre lake as Sunrise. Fishing is welcome, with catch and release for fish longer than 15 inches. Outside watercraft are not allowed."),
        ("How far is Sunset from Kansas City?", "Sunset is in Grain Valley, about 16 miles from Arrowhead and Kauffman stadiums and roughly 25 miles from downtown Kansas City.")]
house_page("sunset", "Sunset", "dusk", "sunset-lakefront.jpg", "Sunset lake house seen from across the water, with its covered balcony reflected in the lake",
    "<em class='t-dusk'>Sunset.</em> The big, pet-friendly lake house.",
    "A 6-bedroom lakefront home for up to 16 guests, with a covered balcony, private hot tub and indoor fireplace on a private 12-acre lake near Kansas City.",
    [("Bedrooms", "6"), ("Baths", "4"), ("Beds", "8"), ("Guests", "16")],
    """<h2>Built for golden hour.</h2>
<p>Sunset is the larger of the two homes at Signature Lake Reserve in Grain Valley, Missouri. Its covered balcony looks straight down the lake, with lounge and dining seating for the whole group.</p>
<p>The house has six bedrooms, four bathrooms, an indoor fireplace, a sound system and a private hot tub. Your dog is welcome too.</p>
<p>A new outdoor pool is under construction and is expected to open March 15, 2027.</p>""",
    ["Covered lake-view balcony", "Private hot tub", "Pet friendly", "Indoor fireplace", "Sound system", "Full kitchen with dishwasher", "Washer and dryer", "Workspace", "Private stocked lake", "New pool expected March 2027"],
    [("Check-in", "4 PM"), ("Check-out", "11 AM"), ("Sleeps", "16 guests"), ("Bedrooms", "6"), ("Bathrooms", "4"), ("Pets", "Dogs welcome, pet fee applies"), ("Pool", "Expected March 15, 2027")],
    quote("Such a great stay for me and my friends. A beautiful view, everything was so cozy and welcoming, and very pet friendly with dog bowls ready.", "Beverly · Colorado", "h-sunset", "Sunset")
    + quote("Place was very beautiful inside and out!", "Wayne · Nebraska", "h-sunset", "Sunset")
    + quote("Good spot! Family had a great time.", "Damon · Texas", "h-sunset", "Sunset"),
    ss_q,
    rental("sunset", "Sunset", "6-bedroom pet-friendly lakefront vacation rental with a covered balcony, hot tub and indoor fireplace on a private 12-acre lake in Grain Valley, Missouri. Sleeps 16.", 8, 6, 4, 16, True,
           ["Hot tub", "Balcony", "Indoor fireplace", "Kitchen", "Dishwasher", "Washer", "Dryer", "Pets allowed"], ["sunset-lakefront.jpg", "sunset-balcony.jpg", "deck-lounge.jpg"]),
    "Sunset Lake House, Pet Friendly, Sleeps 16 | Near Kansas City",
    "Sunset is a 6-bedroom, pet-friendly lakefront rental in Grain Valley, MO with a covered balcony, hot tub and fireplace. Sleeps 16. 16 miles from Arrowhead.")

# ---------- LAKE ----------
lake_body = f"""<header class="phero">
  <img class="bg" src="p/sunset-balcony.jpg" alt="View over the private lake from the covered balcony" fetchpriority="high">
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
    <p>The lake is stocked and private to guests of Sunrise and Sunset. You can fish from the Sunrise dock or anywhere along the shoreline, and dusk and dawn are the best times.</p>
    <p>Bring your own rods and tackle. Please release any fish longer than 15 inches so the lake stays healthy for the next guests.</p></div>
  <div class="panel rv"><h3>Lake rules</h3><div class="kv">
    <div><span>Fishing</span><span>Welcome, bass and crappie</span></div>
    <div><span>Catch and release</span><span>Fish over 15 inches</span></div>
    <div><span>Outside watercraft</span><span>Not allowed</span></div>
    <div><span>Access</span><span>Guests of the Reserve only</span></div></div></div>
</div></section>
{cta("Stay on the water.", "Choose the house with the dock and pool, or the one with the balcony. Both face the lake.")}"""
urls.append(page("lake/", "Private Fishing Lake Rental in Missouri | Signature Lake Reserve",
     "Stay on a private, stocked 12-acre lake in Grain Valley, MO. Fish for bass and crappie from the dock at two lakefront vacation homes near Kansas City.",
     lake_body, [crumbs("The Lake", "lake/")], image="p/sunset-balcony.jpg", three=True, preload="p/sunset-balcony.jpg"))

# ---------- LOCATION ----------
loc = swap(S["location"], 'style="padding-top:0"', "")
loc_q = [("How far is Signature Lake Reserve from Arrowhead Stadium?", "About 16 miles. GEHA Field at Arrowhead and Kauffman Stadium share the Truman Sports Complex."),
         ("How far is it from downtown Kansas City?", "Roughly 25 miles to downtown Kansas City, including the Power &amp; Light District and the Crossroads."),
         ("Where is Grain Valley, Missouri?", "Grain Valley is in Jackson County, just east of Kansas City. The Reserve is on East Argo Road.")]
loc_body = f"""<header class="phero">
  <img class="bg" src="p/sunrise-aerial.jpg" alt="Aerial view of the lake, the Sunrise house and the surrounding woods in Grain Valley" fetchpriority="high">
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
    <p>Book Sunrise and Sunset together and your group has 11 bedrooms, two hot tubs, a heated pool and a private lake, with nobody else on the water.</p>
    <p>Each house has its own kitchen and plenty of outdoor seating, so large groups can spread out and still be a short walk apart.</p>
    <p><a class="more" href="{{root}}faq/#contact">Ask about both homes →</a></p></div>
  <div class="rv">{faq_html(loc_q)}</div>
</div></section>
{cta("Game day starts at the lake.", "Check live availability for your dates and book direct.")}"""
urls.append(page("location/", "Vacation Rental Near Arrowhead Stadium | Signature Lake Reserve",
     "Lakefront vacation homes in Grain Valley, MO, 16 miles from Arrowhead and Kauffman stadiums and about 25 miles from downtown Kansas City. Sleeps up to 30.",
     loc_body, [crumbs("Location", "location/"), faq_schema(loc_q)], image="p/sunrise-aerial.jpg", preload="p/sunrise-aerial.jpg"))

# ---------- GALLERY ----------
gal_sec = must(r'(<div class="filters".*?<div class="grid" id="grid"></div>)', S["gallery"]).group(1)
gal_body = f"""<header class="phead"><div class="wrap">
  <p class="crumbs"><a href="{{root}}">Home</a> / Gallery</p>
  <p class="eyebrow">Gallery</p>
  <h1>Photos of Sunrise, Sunset and the lake.</h1>
  <p class="lede">Every photo was taken at Signature Lake Reserve. Tap one to open it full screen. The Sunset pool is shown as a concept rendering until it opens.</p>
</div></header>
<section class="sec" style="padding-top:36px"><div class="wrap">{gal_sec}</div></section>
{cta("Seen enough?", "Check live availability for Sunrise and Sunset and book direct.")}"""
urls.append(page("gallery/", "Photo Gallery | Signature Lake Reserve Lake Houses, Grain Valley MO",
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
contact = swap(S["contact"], 'style="padding-top:0"', "")
contact = swap(contact, "Preview only: this form will be connected to your inbox when the site goes live.", "Sending opens your email app with these details filled in.")
faq_body = f"""<header class="phead"><div class="wrap">
  <p class="crumbs"><a href="{{root}}">Home</a> / FAQ &amp; Contact</p>
  <p class="eyebrow">Plan your stay</p>
  <h1>Questions, answered.</h1>
  <p class="lede">The details guests ask about most. If yours isn't here, call or email and we'll help.</p>
</div></header>
<section class="sec" style="padding-top:36px"><div class="wrap">{faq_html(all_q)}</div></section>
{contact}"""
urls.append(page("faq/", "FAQ & Contact | Signature Lake Reserve, Grain Valley MO",
     "Answers about check-in times, pets, fishing, the pool and hot tubs, group size and booking at Signature Lake Reserve, plus how to reach us.",
     faq_body, [crumbs("FAQ & Contact", "faq/"), faq_schema(all_q)]))

# ---------- 404, sitemap, robots ----------
page("404/", "Page not found | Signature Lake Reserve", "That page isn't here.",
     '<header class="phead"><div class="wrap"><p class="eyebrow">404</p><h1>That page drifted off.</h1><p class="lede">Head back to the lake.</p><p style="margin-top:26px"><a class="btn btn-solid" href="{root}">Back to home <span class="arr">→</span></a></p></div></header><div style="height:120px"></div>', [])
today = datetime.date.today().isoformat()
(HERE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
(HERE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
(HERE / ".nojekyll").write_text("")
print("built", len(urls), "pages;", "LIVE" if LIVE else "STAGING (noindex)")
