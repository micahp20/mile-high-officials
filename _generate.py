import re
#!/usr/bin/env python3
from pathlib import Path
from html import escape
import json

SITE = "https://www.milehighofficials.com"

# Main MHO phone number for Call buttons. Empty string hides the Call button on sport pages.
MHO_PHONE = "720-432-0354"
MHO_TEL = "".join(c for c in MHO_PHONE if c.isdigit())

ROOT = Path(__file__).resolve().parent

BOOT = """<script>
(function () {
  try {
    var saved = localStorage.getItem("mho-theme");
    var theme = saved === "light" || saved === "dark"
      ? saved
      : (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    document.documentElement.setAttribute("data-theme", theme);
  } catch (e) {}
})();
</script>"""

TOGGLE = """
      <button type="button" class="theme-toggle" aria-label="Switch to dark theme" title="Switch to dark theme" aria-pressed="false">
        <svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
          <circle cx="12" cy="12" r="4"></circle>
          <path d="M12 3v2M12 19v2M5.2 5.2l1.4 1.4M17.4 17.4l1.4 1.4M3 12h2M19 12h2M5.2 18.8l1.4-1.4M17.4 6.6l1.4-1.4"></path>
        </svg>
        <svg class="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M21 14.5A8.5 8.5 0 1 1 9.5 3 7 7 0 0 0 21 14.5z"></path>
        </svg>
      </button>"""

SPORTS = [
    ("/youth-sports-officials/", "Overview"),
    ("/youth-sports-officials/youth-basketball/", "Basketball"),
    ("/youth-sports-officials/youth-soccer/", "Soccer"),
    ("/youth-sports-officials/youth-wrestling/", "Wrestling"),
    ("/youth-sports-officials/youth-football/", "Football"),
    ("/youth-sports-officials/youth-baseball/", "Baseball"),
    ("/youth-sports-officials/youth-volleyball/", "Volleyball"),
    ("/youth-sports-officials/youth-flag-football/", "Flag Football"),
]

NAV_GUIDES = [
    ("/become-a-referee-colorado/", "How to become a referee"),
    ("/become-a-baseball-umpire-colorado/", "How to become an umpire"),
    ("/become-a-soccer-referee-colorado/", "How to become a soccer referee"),
    ("/become-a-flag-football-referee-colorado/", "How to become a flag football referee"),
    ("/become-a-football-referee-colorado/", "How to become a football referee"),
    ("/become-a-basketball-referee-colorado/", "How to become a basketball referee"),
    ("/become-a-wrestling-referee-colorado/", "How to become a wrestling referee"),
    ("/hire-officials/", "Hire officials"),
]

ORG = {
    "@type": ["NGO", "SportsOrganization"],
    "@id": SITE + "/#organization",
    "name": "Mile High Officials Inc",
    "alternateName": "Mile High Officials",
    "url": SITE + "/",
    "logo": SITE + "/assets/img/logo-mark-256.png",
    "email": "admin@milehighofficials.com",
    "telephone": "+1-720-432-0354",
    "taxID": "45-5183098",
    "nonprofitStatus": "Nonprofit501c3",
    "foundingDate": "2008",
    "areaServed": [{"@type": "AdministrativeArea", "name": "Denver metropolitan area, Colorado"},
                   {"@type": "City", "name": "Boulder, Colorado"}, {"@type": "City", "name": "Longmont, Colorado"}],
    "address": {"@type": "PostalAddress", "addressLocality": "Erie", "addressRegion": "CO", "addressCountry": "US"},
    "description": "Mile High Officials Inc is a Colorado 501(c)(3) nonprofit, founded in 2008, that recruits, trains, mentors, and assigns sports officials for youth and amateur sports. There is no fee to join as an official.",
    "sport": ["Basketball", "Soccer", "Wrestling", "American football", "Flag football", "Baseball", "Volleyball"],
    "knowsAbout": ["Youth sports officiating", "Referee training", "Umpire training", "Sports officials assigning", "Referee mentorship"],
    "contactPoint": {"@type": "ContactPoint", "contactType": "customer service", "telephone": "+1-720-432-0354",
                     "email": "admin@milehighofficials.com", "areaServed": "US-CO", "availableLanguage": "English"},
}

# Full <title> overrides (about 50-60 characters) keyed by path. Pages not listed use "<title> | Mile High Officials".
SEO_TITLES = {
    "/": "Mile High Officials | Youth Sports Officials in Colorado",
    "/about-us/": "About Mile High Officials | Colorado Nonprofit Since 2008",
    "/donate/": "Donate to Mile High Officials | Colorado 501(c)(3)",
    "/board-of-directors/": "Board of Directors | Mile High Officials, Colorado",
    "/youth-sports-officials/": "Youth Sports Officials in Colorado | Mile High Officials",
    "/youth-sports-officials/youth-basketball/": "Youth Basketball Referees & Certification in Colorado | MHO",
    "/youth-sports-officials/youth-soccer/": "Youth Soccer Referees & Training in Colorado | MHO",
    "/youth-sports-officials/youth-wrestling/": "High School & Youth Wrestling Officials in Colorado | MHO",
    "/youth-sports-officials/youth-football/": "Youth Football Referees & Certification in Colorado | MHO",
    "/youth-sports-officials/youth-baseball/": "Youth Baseball Umpires & Umpire Training in Colorado | MHO",
    "/youth-sports-officials/youth-volleyball/": "Youth Volleyball Referees in Colorado | Mile High Officials",
    "/youth-sports-officials/youth-flag-football/": "Youth Flag Football Officials & Referees in Colorado | MHO",
    "/contact-us/": "Contact Mile High Officials | Colorado Sports Officials",
    "/apply/": "Apply to Become a Referee in Colorado | Mile High Officials",
    "/privacy-policy/": "Privacy Policy | Mile High Officials, Colorado Nonprofit",
}

# Service nodes for sport pages (MHO assigns officials to leagues, schools and tournaments; see related_section text).
SPORT_SERVICE = {
    "youth-basketball": "Youth basketball officiating", "youth-soccer": "Youth soccer officiating",
    "youth-wrestling": "Youth wrestling officiating", "youth-football": "Youth football officiating",
    "youth-baseball": "Youth baseball umpiring", "youth-volleyball": "Youth volleyball officiating",
    "youth-flag-football": "Youth flag football officiating",
}

BOARD = [("josh-cochran", "Josh Cochran", "Executive Director, Stargate Charter School"),
         ("jon-sanders", "Jon Sanders", "Founder/CEO, 50-Allstars"),
         ("drew-holm", "Drew Holm", "Independent Director"),
         ("micah-pauldino", "Micah Pauldino", "Founder & President"),
         ("cassidy-pauldino", "Cassidy Pauldino", "Director & Financial/Billing Administrator")]

import datetime as _dtm
YEAR = _dtm.date.today().year
INDEXABLE = []  # filled by page(); used to write sitemap.xml and llms.txt
ALL_PATHS = []  # every generated page path; used for no-slash -> slash 308s in vercel.json

GUIDE_HEADLINES = {
    "/become-a-referee-colorado/": "How to become a referee or sports official in Colorado",
    "/become-a-baseball-umpire-colorado/": "How to become a baseball umpire in Colorado",
    "/become-a-basketball-referee-colorado/": "How to become a basketball referee in Colorado",
    "/become-a-soccer-referee-colorado/": "How to become a soccer referee in Colorado",
    "/become-a-flag-football-referee-colorado/": "How to become a flag football referee in Colorado",
    "/become-a-football-referee-colorado/": "How to become a football referee in Colorado",
    "/become-a-wrestling-referee-colorado/": "How to become a wrestling referee in Colorado",
}

def head_seo(path, full_title, description, crumb_name=None):
    """Canonical, og:url and JSON-LD for every indexable page."""
    if path.endswith(".html"):
        return ""
    url = SITE + path
    page_type = "AboutPage" if path == "/about-us/" else ("ContactPage" if path == "/contact-us/" else "WebPage")
    page_node = {
        "@type": page_type,
        "@id": url + "#webpage",
        "url": url,
        "name": full_title,
        "description": description,
        "isPartOf": {"@id": SITE + "/#website"},
        "publisher": {"@id": SITE + "/#organization"},
    }
    if path in LASTMODS:
        page_node["dateModified"] = LASTMODS[path]["date"]
    graph = [ORG,
             {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "Mile High Officials",
              "publisher": {"@id": SITE + "/#organization"}},
             page_node]
    if path.startswith("/youth-sports-officials/"):
        crumbs = [("Home", SITE + "/"), ("Youth Sports Officials", SITE + "/youth-sports-officials/")]
        if path != "/youth-sports-officials/":
            crumbs.append((crumb_name or full_title.split(" | ")[0], url))
            slug = path.rstrip("/").split("/")[-1]
            if slug in SPORT_SERVICE:
                graph.append({"@type": "Service", "@id": url + "#service", "name": SPORT_SERVICE[slug],
                              "serviceType": "Sports officiating and officials assigning",
                              "provider": {"@id": SITE + "/#organization"},
                              "areaServed": DENVER_METRO, "url": url})
        page_node["breadcrumb"] = {"@id": url + "#breadcrumb"}
        graph.append({"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]})
    if path.startswith("/locations/") or path in ("/hire-officials/", "/become-a-referee-colorado/", "/become-a-baseball-umpire-colorado/", "/become-a-basketball-referee-colorado/", "/become-a-soccer-referee-colorado/", "/become-a-flag-football-referee-colorado/", "/become-a-football-referee-colorado/", "/become-a-wrestling-referee-colorado/", "/about-us/", "/board-of-directors/", "/apply/", "/contact-us/", "/donate/", "/privacy-policy/"):
        crumbs = [("Home", SITE + "/")]
        if path.startswith("/locations/"):
            crumbs.append(("Denver Metro Locations", SITE + "/locations/"))
        if path != "/locations/":
            crumbs.append((crumb_name or full_title.split(" | ")[0], url))
        page_node["breadcrumb"] = {"@id": url + "#breadcrumb"}
        graph.append({"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]})
        city = CITY_BY_SLUG.get(path.strip("/").split("/")[-1]) if path.startswith("/locations/") else None
        if city or path == "/hire-officials/":
            graph.append({"@type": "Service", "@id": url + "#service",
                          "name": f"Youth sports officials in {city['name']}, Colorado" if city else "Sports officiating services and officials assigning",
                          "serviceType": "Sports officiating and officials assigning",
                          "provider": {"@id": SITE + "/#organization"},
                          "areaServed": ({"@type": "City", "name": city["name"] + ", Colorado"} if city else DENVER_METRO),
                          "url": url})
    if path == "/hire-officials/":
        _svc = next(n for n in graph if n.get("@id") == url + "#service")
        _svc["description"] = description
        _svc["hasOfferCatalog"] = {
            "@type": "OfferCatalog",
            "name": "Sports officiating services by sport",
            "itemListElement": [
                {"@type": "Service", "name": name, "url": f"{SITE}/youth-sports-officials/{slug}/"}
                for slug, name in SPORT_SERVICE.items()
            ],
        }
    if path == "/about-us/":
        page_node["about"] = {"@id": SITE + "/#organization"}
        page_node["mainEntity"] = {"@id": SITE + "/#organization"}
    if path == "/youth-sports-officials/":
        page_node["mainEntity"] = {"@id": url + "#sports"}
        graph.append({
            "@type": "ItemList",
            "@id": url + "#sports",
            "name": "Youth sports officiated by Mile High Officials",
            "numberOfItems": len(SPORT_SERVICE),
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": name, "url": f"{SITE}/youth-sports-officials/{slug}/"}
                for i, (slug, name) in enumerate(SPORT_SERVICE.items())
            ],
        })
    if path.startswith("/youth-sports-officials/youth-"):
        for _node in graph:
            if _node.get("@id") == url + "#service":
                _node["description"] = description
    if path == "/locations/":
        graph.append({
            "@type": "ItemList",
            "@id": url + "#cities",
            "name": "Denver metro cities served by Mile High Officials",
            "numberOfItems": len(CITIES),
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": f"{c['name']}, Colorado", "url": f"{SITE}/locations/{c['slug']}/"}
                for i, c in enumerate(CITIES)
            ],
        })
    if path == "/board-of-directors/":
        people = []
        for slug, name, role in BOARD:
            people.append({"@type": "Person", "@id": url + "#" + slug, "name": name, "jobTitle": role,
                           "memberOf": {"@type": "OrganizationRole", "roleName": "Board member",
                                        "memberOf": {"@id": SITE + "/#organization"}}})
        graph.extend(people)
        page_node["about"] = [{"@id": x["@id"]} for x in people]
    if path in PAGE_FAQS:
        import re as _re
        graph.append({"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": _re.sub(r"<[^>]+>", "", a)}}
            for q, a in PAGE_FAQS[path]]})
    if path.startswith("/become-a-"):
        _h1 = GUIDE_HEADLINES.get(path) or full_title.split(" | ")[0]
        graph.append({
            "@type": "Article",
            "@id": url + "#article",
            "headline": _h1,
            "description": description,
            "url": url,
            "mainEntityOfPage": {"@id": url + "#webpage"},
            "image": SITE + "/assets/img/og-default.jpg",
            "author": {"@id": SITE + "/#organization"},
            "publisher": {"@id": SITE + "/#organization"},
            "inLanguage": "en-US",
            **({"dateModified": LASTMODS[path]["date"]} if path in LASTMODS else {}),
        })
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)
    ld = ld.replace("</", "<\\/")
    return f"""  <link rel="canonical" href="{url}">
  <meta property="og:url" content="{url}">
  <meta property="og:site_name" content="Mile High Officials">
  <script type="application/ld+json">
{ld}
  </script>
"""

def nav_html(active):
    def item(href, label, key):
        cur = ' aria-current="page"' if active == key else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    parts = []
    for href, label in SPORTS:
        cur = ' aria-current="page"' if active == href else ""
        parts.append(f'<a href="{href}"{cur}>{label}</a>')
    # Guides and hire page also sit in the menu so Google and visitors can reach them from every page.
    for href, label in NAV_GUIDES:
        parts.append(f'<a href="{href}">{label}</a>')
    drop_links = "\n            ".join(parts)
    drop_open = " is-open" if active.startswith("/youth-sports-officials") else ""
    return f"""    <nav class="nav" id="site-nav" aria-label="Primary">
      {item("/", "Home", "/")}
      {item("/about-us/", "About Us", "/about-us/")}
      {item("/donate/", "Donate", "/donate/")}
      {item("/board-of-directors/", "Board of Directors", "/board-of-directors/")}
      <div class="drop{drop_open}">
        <button type="button" class="drop-btn" aria-expanded="false" aria-haspopup="true">Youth Sports Officials</button>
        <div class="drop-menu">
            {drop_links}
        </div>
      </div>
      <a class="nav-cta" href="/contact-us/">Contact Us</a>
      <a class="nav-cta" href="/apply/"{' aria-current="page"' if active == "/apply/" else ""}>Apply</a>
    </nav>"""

HOME_TITLE = "Mile High Officials | Nonprofit Sports Officials Training in Colorado"

GTAG = """  <script async src="https://www.googletagmanager.com/gtag/js?id=G-36Q1TS3G0M"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag('js', new Date());
    gtag('config', 'G-36Q1TS3G0M');
    gtag('config', 'AW-830189329');
  </script>"""

def fix_heading_order(html):
    """Card titles that sit between the H1 and the first H2 become H2s (styled the same as card H3s),
    so headings never skip a level (H1 -> H3). Added Dec 4 2026 (checklist W1-3)."""
    m = re.search(r"<main.*?</main>", html, re.S)
    if not m:
        return html
    main = m.group(0)
    i = main.find("</h1>")
    if i < 0:
        return html
    j = main.find("<h2", i)
    j = len(main) if j < 0 else j
    span = main[i:j]
    if "<h3" not in span:
        return html
    span = span.replace("<h3>", "<h2>").replace("</h3>", "</h2>")
    return html.replace(main, main[:i] + span + main[j:])

def _minify_css(raw):
    s = re.sub(r"/\*.*?\*/", "", raw, flags=re.S)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s*([{};,])\s*", r"\1", s)
    s = s.replace(";}", "}")
    return s.strip()

INLINE_CSS = _minify_css((ROOT / "assets/css/styles.css").read_text())

# path -> {"hash", "date"}; a page's date moves only when its own title, meta or main content changes.
LASTMOD_FILE = ROOT / "_lastmod.json"
LASTMODS = json.loads(LASTMOD_FILE.read_text()) if LASTMOD_FILE.exists() else {}

def page_lastmod(path, full_title, description, content):
    import datetime as _dt, hashlib as _hl
    h = _hl.sha256("\n".join((full_title, description, content)).encode()).hexdigest()[:16]
    if LASTMODS.get(path, {}).get("hash") != h:
        LASTMODS[path] = {"hash": h, "date": _dt.date.today().isoformat()}
    return LASTMODS[path]["date"]

def page(path, title, description, active, content, extra_head=""):
    full_title = SEO_TITLES.get(path) or (HOME_TITLE if title == "Home" else f"{title} | Mile High Officials")
    if not path.endswith(".html") and "noindex" not in extra_head:
        INDEXABLE.append((path, full_title, description))
        page_lastmod(path, full_title, description, content)
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  {BOOT}
  <title>{escape(full_title)}</title>
  <meta name="description" content="{escape(description)}">
  <meta name="theme-color" content="#d4690f">
  <meta property="og:title" content="{escape(full_title)}">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:image" content="https://www.milehighofficials.com/assets/img/og-default.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Mile High Officials: youth sports referees and umpires for the Denver metro area">
  <meta property="og:type" content="website">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="https://www.milehighofficials.com/assets/img/og-default.jpg">
{head_seo(path, full_title, description, title)}  <link rel="icon" href="/assets/img/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/png" href="/assets/img/favicon.png">
  <link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
  <link rel="preload" as="font" type="font/woff2" href="/assets/fonts/source-sans-3-v20-core-1230.woff2" crossorigin>
  <link rel="preload" as="font" type="font/woff2" href="/assets/fonts/outfit-v15-latin-core-1230.woff2" crossorigin>
  <style>{INLINE_CSS}</style>
{GTAG}
  {extra_head}
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="/">
        <picture><source srcset="/assets/img/logo-mark-96.webp" type="image/webp"><img src="/assets/img/logo-mark-96.png" width="48" height="48" alt="Mile High Officials logo"></picture>
        <span class="brand-text">
          <span class="brand-name">Mile High Officials</span>
          <span class="brand-tag">Colorado · Since 2008</span>
        </span>
      </a>
{nav_html(active)}
      <div class="header-tools">
        {TOGGLE}
        <button type="button" class="nav-toggle" aria-expanded="false" aria-controls="site-nav" aria-label="Open menu"><span></span></button>
      </div>
    </div>
  </header>
  <main id="main">
{content}
  </main>
  <footer class="site-footer">
    <div class="wrap">
      <div class="footer-grid">
        <div class="footer-brand">
          <picture><source srcset="/assets/img/logo-mark-128.webp" type="image/webp"><img src="/assets/img/logo-mark-128.png" width="64" height="64" alt="Mile High Officials logo" loading="lazy"></picture>
          <h2>Mile High Officials</h2>
          <p>Mile High Officials Inc is a 501(c)(3) nonprofit that recruits, trains, mentors, and assigns sports officials for youth and amateur sports across the Denver metro area in Colorado, including football, soccer, volleyball, basketball, wrestling, baseball, and flag football.</p>
          <p class="footer-legal">501(c)(3) nonprofit · EIN 45-5183098</p>
        </div>
        <div class="footer-col">
          <h3>Quick links</h3>
          <a href="/">Home</a>
          <a href="/about-us/">About Us</a>
          <a href="/board-of-directors/">Board of Directors</a>
          <a href="/donate/">Donate</a>
          <a href="/hire-officials/">Hire officials</a>
          <a href="/locations/">Denver metro locations</a>
          <a href="/privacy-policy/">Privacy Policy</a>
        </div>
        <div class="footer-col">
          <h3>Officials</h3>
          <a href="/apply/">Become an official</a>
          <a href="/become-a-referee-colorado/">How to become a referee</a>
          <a href="/contact-us/">Request more info</a>
          <a href="mailto:admin@milehighofficials.com">Email MHO</a>
          <a href="tel:7204320354">Call 720-432-0354</a>
        </div>
        <div class="footer-col">
          <h3>Contact</h3>
          <a href="tel:7204320354">720-432-0354</a>
          <a href="mailto:admin@milehighofficials.com">admin@milehighofficials.com</a>
          <p>Erie, Colorado</p>
        </div>
      </div>
      <div class="footer-bottom">
        <div>© {YEAR} Mile High Officials Inc. Mile High Officials Inc is a 501(c)(3) nonprofit organization. EIN 45-5183098. Donations are tax-deductible to the extent allowed by law.</div>
        <div><a href="/privacy-policy/">Privacy Policy</a> · <a href="/contact-us/">Contact</a></div>
      </div>
    </div>
  </footer>
  <script src="/assets/js/main.js?v=np3"></script>
</body>
</html>
"""
    ALL_PATHS.append(path)
    dest = ROOT / path.lstrip("/")
    if path.endswith("/"):
        dest = dest / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(fix_heading_order(html))
    print("wrote", dest.relative_to(ROOT))

def sport_nav(current):
    links = []
    for href, label in SPORTS:
        cur = ' aria-current="page"' if href == current else ""
        links.append(f'<a href="{href}"{cur}>{label}</a>')
    return '<nav class="subnav" aria-label="Youth sports">\n          ' + "\n          ".join(links) + "\n        </nav>"

def cards_html(items, cols="cards"):
    out = [f'<div class="{cols}">']
    for item in items:
        num = f'<div class="card-num">{escape(item["num"])}</div>' if item.get("num") else ""
        out.append(f"""        <article class="card">
          {num}
          <h3>{item['title']}</h3>
          <p>{item['text']}</p>
        </article>""")
    out.append("      </div>")
    return "\n".join(out)

SEASONS = [
    ("Fall", "fall", ["youth-football", "youth-soccer", "youth-volleyball"]),
    ("Winter", "winter", ["youth-basketball", "youth-wrestling"]),
    ("Spring", "spring", ["youth-baseball", "youth-soccer", "youth-flag-football"]),
]
SPORT_LABEL = {h.rstrip("/").split("/")[-1]: l for h, l in SPORTS}

def sport_link(slug):
    return f'<a href="/youth-sports-officials/{slug}/">{SPORT_LABEL[slug]}</a>'

def season_cards():
    out = ['<div class="cards cards-3">']
    for name, _, slugs in SEASONS:
        links = ", ".join(sport_link(x) for x in slugs[:-1]) + (", and " if len(slugs) > 2 else " and ") + sport_link(slugs[-1])
        out.append(f"""        <article class="card">
          <div class="card-num">{name}</div>
          <h3>{name} sports</h3>
          <p>{links} officials.</p>
        </article>""")
    out.append("      </div>")
    return "\n".join(out)

SEASON_CARDS = season_cards()

APPLY_SLUG = {
    "youth-basketball": "basketball", "youth-soccer": "soccer", "youth-wrestling": "wrestling",
    "youth-football": "football", "youth-baseball": "baseball", "youth-volleyball": "volleyball",
    "youth-flag-football": "flag-football",
}

def sport_hero_actions(apply_label, sport=None):
    href = "/apply/" + (f"?sport={sport}" if sport else "")
    btns = [f'<a class="btn btn-primary" href="{href}">{escape(apply_label)}</a>']
    if MHO_PHONE:
        btns.append(f'<a class="btn btn-secondary" href="tel:{MHO_TEL}">Call {escape(MHO_PHONE)}</a>')
    btns.append('<a class="btn btn-secondary" href="mailto:admin@milehighofficials.com">Email admin@milehighofficials.com</a>')
    return '<div class="actions">\n          ' + "\n          ".join(btns) + "\n        </div>"

# ----- Batch 2 (Dec 1 2026): shared facts, how-to steps, FAQs, hire page, guide, Denver metro locations -----
# Verified facts only (Micah, Dec 1 2026): service area = Denver metro area; officials paid $25-$60 per game;
# minimum age 14 for high school games. Do NOT state a training schedule. No client names (none on site).
PAY = "$25 to $60 per game"
DENVER_METRO = [{"@type": "AdministrativeArea", "name": "Denver metropolitan area, Colorado"},
                {"@type": "City", "name": "Boulder, Colorado"}, {"@type": "City", "name": "Longmont, Colorado"}]
PAGE_FAQS = {}   # path -> [(question, answer_html)]; rendered visibly AND as FAQPage JSON-LD

def faq_section(path, heading="Frequently asked questions", alt=True):
    items = PAGE_FAQS[path]
    cls = "section section-alt" if alt else "section"
    cards = "\n".join(f"""          <article class="card">
            <h3>{escape(q)}</h3>
            <p>{a}</p>
          </article>""" for q, a in items)
    return f"""
    <section class="{cls}" id="faq">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">FAQ</p>
          <h2>{escape(heading)}</h2>
        </div>
        <div class="cards">
{cards}
        </div>
      </div>
    </section>
"""

def howto_section(sport_label=None, apply_slug=None, alt=False):
    what = f"{sport_label.lower()} official" if sport_label else "sports official"
    href = "/apply/" + (f"?sport={apply_slug}" if apply_slug else "")
    pick = f"choose {sport_label.lower()}" if sport_label else "choose the sports you want to work"
    cls = "section section-alt" if alt else "section"
    return f"""
    <section class="{cls}">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">How to join</p>
          <h2>How to become a {escape(what)} with MHO.</h2>
          <p>There is no fee to join Mile High Officials as an official.</p>
        </div>
        <div class="steps">
          <div class="step"><div class="step-num">Step 1</div><h3>Apply online</h3><p>Fill out the <a href="{href}">MHO application</a> and {escape(pick)}. Experience helps, but it is not required.</p></div>
          <div class="step"><div class="step-num">Step 2</div><h3>Hear back from MHO</h3><p>Mile High Officials reviews every application and contacts you within 2–3 business days about next steps and training.</p></div>
          <div class="step"><div class="step-num">Step 3</div><h3>Get trained and mentored</h3><p>Learn rules, mechanics, positioning, and game management with guidance from experienced officials.</p></div>
          <div class="step"><div class="step-num">Step 4</div><h3>Work games and get paid</h3><p>Officials are paid {PAY} for the games they work across the Denver metro area.</p></div>
        </div>
      </div>
    </section>
"""

COMMON_PAY_Q = ("How much do officials get paid?", f"Mile High Officials pays officials {PAY} for the games they work.")
COMMON_AGE_Q = ("How old do I have to be?", "You must be at least 14 years old to officiate high school games with Mile High Officials.")
COMMON_FEE_Q = ("Does it cost anything to join MHO?", "No. There is no fee to join Mile High Officials as an official.")
COMMON_AREA_Q = ("Where are the games?", "Mile High Officials assigns officials to games across the Denver metro area.")

PAGE_FAQS["/youth-sports-officials/"] = [
    COMMON_PAY_Q, COMMON_AGE_Q, COMMON_FEE_Q,
    ("Do I need officiating experience?", "No. Former athletes, parents, teachers, students, and fans can all become youth sports officials. MHO provides training and mentorship on rules, mechanics, positioning, and professionalism."),
    ("Which sports does MHO need officials for, and when?", "Fall: football, soccer, and volleyball. Winter: basketball and wrestling. Spring: baseball, soccer, and youth flag football."),
    COMMON_AREA_Q,
    ("Can I apply for more than one sport?", 'Yes. The MHO application lets you check every sport you want to officiate and separately choose the sports you want training in.'),
    ("How does a league find more youth sports officials?", 'Share our <a href="/apply/">free application</a> with former athletes, coaches, parents, and students who know the sport. If your league needs officials assigned to its games, <a href="/hire-officials/">request sports officiating services from MHO</a>.'),
    ("How do I apply?", 'Complete the online <a href="/apply/">application</a>. MHO contacts applicants within 2–3 business days about next steps and training.'),
]

SPORT_FAQS = {
    "youth-basketball": [
        ("When is basketball season for MHO officials?", "Basketball is a winter sport for Mile High Officials."),
        ("What will I learn as a new basketball referee?", 'Youth basketball rules, positioning, game flow, mechanics, and how to communicate with coaches and players under pressure. MHO is guided by our <a href="/board-of-directors/">Board of Directors</a>.'),
        ("How old do you have to be to referee basketball?", 'With Mile High Officials, you must be at least 14 to referee high school basketball games. You do not need experience to <a href="/apply/?sport=basketball">apply</a>, and there is no fee to join.'),
        ("Can I also officiate volleyball?", 'Yes. Many basketball officials also work <a href="/youth-sports-officials/youth-volleyball/">volleyball</a>, which is a fall sport for MHO, so you can stay busy across seasons.'),
        ("How do I become a high school basketball referee in Colorado?", 'Colorado certifies high school basketball officials through the International Association of Approved Basketball Officials (IAABO). New officials register for an online course and pass the IAABO certification exam; the <a href="https://chsaanow.com/officials/basketball" rel="noopener">CHSAA basketball officials page</a> has the registration link. MHO officials must be at least 14 to work high school games. Our guide on <a href="/become-a-basketball-referee-colorado/">how to become a basketball referee in Colorado</a> has the steps, cost, and dates.'),
        ("Can MHO provide basketball officials for our league or tournament?", 'Yes. Leagues, schools, and tournaments in the Denver metro area can <a href="/hire-officials/">request basketball officials from MHO</a>, with schedules in Arbiter Sports and site supervisors on game days.'),
    ],
    "youth-soccer": [
        ("When does MHO need soccer referees?", "Soccer is played in both the fall and spring seasons, so MHO needs soccer referees twice a year."),
        ("What will I learn as a new soccer referee?", "Rules, positioning, signals, and how to manage a match with calm, clear communication."),
        ("Is soccer certification different from high school officiating?", 'Colorado Soccer Association runs referee education for club soccer, while high school sports are sanctioned by CHSAA. See our <a href="/become-a-referee-colorado/">Colorado referee guide</a> for the paths.'),
        ("How do I become a high school soccer referee in Colorado?", 'High school soccer referees register with CHSAA and join <a href="https://hsso-colorado.org/" rel="noopener">Colorado High School Soccer Officials (HSSO)</a>; new members need a current U.S. Soccer referee registration and start with the HSSO new officials form. Boys play in the fall and girls in the spring. MHO officials must be at least 14 to work high school games, and there is no fee to join MHO. Our guide on <a href="/become-a-soccer-referee-colorado/">how to become a soccer referee in Colorado</a> has the steps, cost, and dates.'),
        ("Can MHO provide soccer referees for our league or tournament?", 'Yes. Leagues, schools, and tournaments in the Denver metro area can <a href="/hire-officials/">request soccer referees from MHO</a>, with schedules in Arbiter Sports and site supervisors on game days.'),
    ],
    "youth-wrestling": [
        ("When is wrestling season for MHO officials?", "Wrestling is a winter sport for Mile High Officials."),
        ("What makes a good wrestling official?", "Discipline, composure, sharp positioning, and the confidence to make close calls and manage the mat."),
        ("Can I work another winter sport too?", 'Yes. <a href="/youth-sports-officials/youth-basketball/">Basketball</a> is also a winter sport for MHO.'),
        ("Can MHO provide wrestling officials for our event?", 'Yes. Leagues, schools, and tournaments in the Denver metro area can <a href="/hire-officials/">request wrestling officials from MHO</a>. Assignments run through Arbiter Sports, and MHO carries $3M in insurance coverage.'),
        ("How do I become a high school wrestling referee in Colorado?", 'High school wrestling in Colorado is sanctioned by CHSAA. To officiate CHSAA-sanctioned events, wrestling officials register with the <a href="https://cwoa.us/becomeofficial.html" rel="noopener">Colorado Wrestling Officials Association (CWOA)</a>: pass the rules test and attend a rules clinic plus two work sessions. MHO officials must be at least 14 to work high school games, there is no fee to join MHO, and MHO trains and mentors new wrestling officials. Our guide on <a href="/become-a-wrestling-referee-colorado/">how to become a wrestling referee in Colorado</a> has the steps, dates, and scoring basics.'),
    ],
    "youth-football": [
        ("When does MHO need football officials?", "Football is a fall sport for Mile High Officials."),
        ("What will I learn as a new football official?", "Mechanics, crew communication, rule enforcement, and game management so you arrive prepared every week."),
        ("Is there a spring football option?", 'Yes. <a href="/youth-sports-officials/youth-flag-football/">Youth flag football</a> is a spring sport for MHO and a good way to build experience.'),
        ("How do I get football referee certification in Colorado?", 'You do not need a certification to apply with MHO, which trains new football officials. For high school football, the <a href="https://cfoaonline.com/" rel="noopener">Colorado Football Officials Association (CFOA)</a> is the officials association for CHSAA games, and its registered officials take annual rules and mechanics exams each summer. Our guide on <a href="/become-a-football-referee-colorado/">how to become a football referee in Colorado</a> has the steps, tests, and dates.'),
        ("Can MHO provide football officials for our league?", 'Yes. Leagues, schools, and tournaments in the Denver metro area can <a href="/hire-officials/#plan">request football officials for high school and youth games</a>. Send each level separately (varsity, junior varsity, freshman, or youth) and the crew size you want. Assignments run through Arbiter Sports, and MHO carries $3M in insurance coverage.'),
    ],
    "youth-baseball": [
        ("When does MHO need baseball umpires?", 'Baseball is a spring sport for Mile High Officials. Apply before the season starts so you have time for training and mentoring. MHO contacts applicants within 2–3 business days about next steps.'),
        ("How do I become a baseball umpire in Colorado?", 'Decide which level you want to work, learn the rules and two-umpire mechanics, and sign up before the spring season. Our guide on <a href="/become-a-baseball-umpire-colorado/">how to become a baseball umpire in Colorado</a> compares the youth, Little League, and high school paths.'),
        ("What will I learn as a new umpire?", "Mechanics, positioning, strike zone consistency, and professional communication with coaches."),
        ("Do I need to be certified to become a baseball umpire?", 'Not to apply with MHO. Mile High Officials trains and mentors new umpires. For high school baseball, the <a href="https://www.chsbua.com/" rel="noopener">Colorado High School Baseball Umpires Association</a> handles umpire training and development, and CHSAA registers officials by sport.'),
        ("Are there umpire classes near me in the Denver area?", 'After you <a href="/apply/?sport=baseball">apply</a>, MHO contacts you within 2–3 business days about next steps and training in the Denver metro area. High school umpires can also find area meetings and clinics on the CHSBUA website. Our <a href="/become-a-baseball-umpire-colorado/#umpire-classes">baseball umpire guide</a> lists the 2027 Denver-area meetings.'),
        ("Can MHO provide umpires for our baseball league or tournament?", 'Yes. Leagues, schools, and tournaments in the Denver metro area can <a href="/hire-officials/">request baseball umpires from MHO</a>, with schedules in Arbiter Sports and site supervisors on game days.'),
         ("Is MHO an umpire association for youth baseball?", 'Mile High Officials is a nonprofit that recruits, trains, mentors, and assigns baseball umpires for youth and amateur games in the Denver metro area. Former players, coaches, students, parents, and fans can <a href="/apply/?sport=baseball">apply to umpire baseball</a>; experience and certification are not required to apply. High school umpires in Colorado also register through CHSBUA and CHSAA.'),
    ("What should umpires know about 2027 high school baseball rules?", 'New NFHS rules for 2027 include a choice between an 18-inch and a double first base and allow coaches to send electronic pitch calls to the pitcher or catcher. Our umpire guide covers the <a href="/become-a-baseball-umpire-colorado/#rules-2027">2027 changes and Colorado rules</a>.'),
    ("Can I umpire in another season too?",  'Yes. Many umpires also officiate fall or winter sports, such as <a href="/youth-sports-officials/youth-football/">football</a> or <a href="/youth-sports-officials/youth-basketball/">basketball</a>.'),
    ],
    "youth-volleyball": [
        ("When is volleyball season for MHO officials?", "Volleyball is a fall sport for Mile High Officials."),
        ("What will I learn as a new volleyball referee?", "Youth volleyball rules, positioning, signals, and match flow with guidance from experienced officials."),
        ("Can I officiate basketball in the winter?", 'Yes. <a href="/youth-sports-officials/youth-basketball/">Basketball</a> is a winter sport for MHO, so volleyball and basketball pair well.'),
    ],
    "youth-flag-football": [
        ("When is flag football season for MHO officials?", "Youth flag football is a spring sport for Mile High Officials."),
        ("What will I learn as a new flag football referee?", "Flag football rules, positioning, signals, and game flow from experienced officials."),
        ("Can flag football lead to tackle football officiating?", 'Yes. Many officials move on to <a href="/youth-sports-officials/youth-football/">youth football</a>, a fall sport for MHO.'),
        ("Can I officiate high school girls flag football in Colorado?", 'Yes. CHSAA sanctioned girls flag football in 2024, and it is played in the fall. High school flag football officials register through <a href="https://www.coflagfbofficials.org/become-an-official.html" rel="noopener">Colorado Flag Football Officials (CFFO)</a> and CHSAA, complete online training, and pass a rules test. Youth flag football with MHO is in the spring, so you can work both. Our guide on <a href="/become-a-flag-football-referee-colorado/">how to become a flag football referee in Colorado</a> has the steps, dates, and rules.'),
        ("Can MHO provide flag football officials for our league?", 'Yes. Leagues, schools, and tournaments in the Denver metro area can <a href="/hire-officials/">request flag football officials from MHO</a>; assignments run through Arbiter Sports.'),
    ],
}
# FAQs added Jan 1, 2027.
for _s, _f in {'youth-soccer': [('Can I apply to referee spring soccer in January?', 'Yes. Apply online and choose soccer before the spring season. There is no fee to join, and MHO contacts applicants within 2–3 business days about next steps and training.'), ('Do all youth soccer games have the same number of players?', 'No. Younger players usually play with fewer players on smaller fields. Your league’s rules decide the format; see <a href="/become-a-soccer-referee-colorado/#age-groups">how youth soccer changes by age group</a>.')], 'youth-flag-football': [('Does youth flag football use the same rules as high school flag football?', 'Not always. Youth leagues may use their own rules or NFL FLAG rules, while Colorado high school girls flag football uses NFHS rules. Read <a href="/become-a-flag-football-referee-colorado/#rules">flag football rules to know</a>.')], 'youth-basketball': [('What does a basketball league need to tell MHO when requesting referees?', 'Send the age groups, dates and times, gym and number of courts, officials wanted per game, and any youth rule changes. You can <a href="/contact-us/?topic=assigning&amp;sport=basketball#contact-form">send MHO your schedule</a> through the contact form.')], 'youth-wrestling': [('How many wrestling officials should we request for a tournament?', 'Plan for the number of mats that will be running at the same time. Include your start time, estimated finish, and the style of wrestling or youth rule changes so MHO can review the whole event.')]}.items():
    SPORT_FAQS[_s].extend(_f)

for _slug, _qs in SPORT_FAQS.items():
    PAGE_FAQS[f"/youth-sports-officials/{_slug}/"] = _qs + [COMMON_PAY_Q, COMMON_AGE_Q, COMMON_FEE_Q]

PAGE_FAQS["/hire-officials/"] = [
    ("What sports can MHO provide officials for?", "Football, soccer, volleyball, basketball, wrestling, baseball, and flag football."),
    ("What area does MHO serve?", 'Mile High Officials assigns officials across the Denver metro area, including Boulder and Longmont. See the <a href="/locations/">Denver metro locations</a>.'),
    ("How do schedules and assignments work?", "MHO uses Arbiter Sports, so your schedule and officials’ assignments are visible and accessible 24/7."),
    ("Are MHO officials insured?", "Mile High Officials carries $3M in insurance coverage for contracted officials, staff members, and the groups it assigns for."),
    ("Can MHO provide officials for high school and school games?", "Yes. Mile High Officials provides officials for schools as well as youth leagues and tournaments, and its staff of 250+ officials includes many who work high school and collegiate levels. Officials must be at least 14 to work high school games."),
    ("How much does it cost to hire officials?", 'It depends on the sport, level, crew size, number of games, and location, so MHO answers with details for your schedule. <a href="/contact-us/">Send your dates</a> or call 720-432-0354.'),
    ("Can we request officials for a single tournament or event?", "Yes. MHO assigns officials for tournaments as well as league and school schedules. Site supervisors are available to address concerns at events."),
    ("How do I request officials?", 'Call 720-432-0354, email admin@milehighofficials.com, or send a message through our <a href="/contact-us/?topic=assigning#contact-form">contact page</a> with your sport, dates, and number of games.'),
    ("How many officials should we request for a tournament?", 'Multiply the number of fields, courts, or mats in use at the same time by the number of officials you want per game. Include championship games and any later time slots, and send the result to MHO. <a href="#tournament-staffing">See tournament planning details</a>.'),
    ("When should we request officials for spring 2027?", 'As soon as your dates are set. For Colorado high school baseball and girls soccer, the first contests of 2027 can be played from March 6. Include your youth league dates separately if they differ.'),
]

PAGE_FAQS["/become-a-referee-colorado/"] = [
    ("Do I need to be certified to start officiating youth sports?", "Not to apply with MHO. Mile High Officials trains and mentors new officials. High school sports in Colorado are sanctioned by CHSAA, which has its own registration process for officials."),
    COMMON_AGE_Q,
    ("Can teenagers become referees?", "Yes. Teens who are at least 14 can officiate high school games with Mile High Officials, with the same training and mentorship as adult officials. Officials are paid for the games they work, and there is no fee to join."),
    COMMON_PAY_Q, COMMON_FEE_Q,
    ("Which sports can I officiate with MHO?", "Basketball and wrestling in winter; football, soccer, and volleyball in fall; baseball, soccer, and youth flag football in spring."),
    ("Who certifies high school officials in Colorado?", 'CHSAA sanctions high school sports and registers officials, and each sport has its own officials association: IAABO for basketball, CWOA for wrestling, CFOA for football, CFFO for girls flag football, HSSO for soccer, CVOA for volleyball, and CHSBUA for baseball. See the <a href="#by-sport">list by sport</a> on this page.'),
]

# Denver metro city pages: facts below are public and were checked Dec 1 2026 (city/district websites).
# They describe the local youth-sports landscape; they are NOT MHO clients. Never add client or venue claims without Micah.
CITIES = [
    dict(slug="denver", roads="I-25 and I-70, which cross in Denver", name="Denver", county="the City and County of Denver",
         intro="Denver is the center of the metro area, with youth and school sports in every season.",
         schools="Denver Public Schools", rec="Denver Parks &amp; Recreation",
         local="Because Denver sits in the middle of the metro, officials based here can reach games in every direction, from Aurora and Lakewood to Thornton and Centennial.",
         nearby=["aurora", "lakewood", "englewood", "westminster", "greenwood-village", "edgewater"]),
    dict(slug="aurora", roads="I-225 through the city and E-470 along its east side", name="Aurora", county="Arapahoe, Adams, and Douglas counties",
         intro="Aurora is Colorado’s third-largest city and spreads across three counties on the east side of the metro.",
         schools="Aurora Public Schools and Cherry Creek School District", rec="Aurora Parks, Recreation &amp; Open Space",
         local="With neighborhoods from the original city near Denver out past E-470, Aurora offers a lot of games close to home for officials on the east side.",
         nearby=["denver", "commerce-city", "parker"]),
    dict(slug="lakewood", roads="US-6 (6th Avenue), Wadsworth Boulevard, and C-470", name="Lakewood", county="Jefferson County",
         intro="Lakewood is the largest city in Jefferson County, on the west side of the metro at the foot of the foothills.",
         schools="Jeffco Public Schools", rec="Foothills Park &amp; Recreation District (which serves parts of Lakewood) and the City of Lakewood",
         local="Officials in Lakewood are well placed for west-metro games and a short drive from Denver and Arvada.",
         nearby=["denver", "arvada", "littleton", "wheat-ridge", "golden", "edgewater", "sheridan"]),
    dict(slug="thornton", roads="I-25 through the city and E-470 on its north side", name="Thornton", county="Adams County",
         intro="Thornton is a large north-metro city in Adams County, served by three public school districts.",
         schools="Adams 12 Five Star Schools, Mapleton Public Schools, and 27J Schools", rec="the City of Thornton and Hyland Hills Park &amp; Recreation District (which serves part of Thornton)",
         local="Thornton is a natural base for officials covering north-metro games in Westminster, Northglenn, and Denver.",
         nearby=["northglenn", "westminster", "commerce-city", "denver", "brighton"]),
    dict(slug="arvada", roads="Wadsworth Boulevard, I-76, and Highway 93 on the west", name="Arvada", county="Jefferson and Adams counties",
         intro="Arvada sits in the northwest metro between Denver, Westminster, and the foothills.",
         schools="Jeffco Public Schools", rec="Apex Park and Recreation District, which says it supports hundreds of youth sports teams",
         local="Arvada officials can easily reach games in Westminster, Lakewood, and Denver.",
         nearby=["westminster", "lakewood", "boulder", "wheat-ridge", "golden"]),
    dict(slug="westminster", roads="US-36 and I-25", name="Westminster", county="Adams and Jefferson counties",
         intro="Westminster straddles Adams and Jefferson counties along the US-36 corridor in the north metro.",
         schools="Westminster Public Schools, Adams 12 Five Star Schools, and Jeffco Public Schools", rec="the City of Westminster and Hyland Hills Park &amp; Recreation District (which serves part of Westminster)",
         local="Westminster’s central north-metro location puts Thornton, Arvada, and Denver within a short drive.",
         nearby=["thornton", "northglenn", "broomfield", "boulder", "federal-heights"]),
    dict(slug="centennial", roads="I-25, Arapahoe Road, and Parker Road", name="Centennial", county="Arapahoe County",
         intro="Centennial is a south-metro city between Littleton, Aurora, and the Denver Tech Center.",
         schools="Cherry Creek School District and Littleton Public Schools", rec="South Suburban Park and Recreation District (Centennial west of I-25) and Trails Park and Recreation District (generally east of Parker Road)",
         local="Centennial officials are close to south-metro games and can reach Aurora and Lakewood easily.",
         nearby=["littleton", "highlands-ranch", "aurora", "lone-tree", "greenwood-village"]),
    dict(slug="boulder", roads="US-36 (the Denver-Boulder Turnpike), Highway 119, and Highway 93", name="Boulder", county="Boulder County",
         intro="Boulder sits at the base of the Flatirons in Boulder County, connected to Denver by the US-36 corridor.",
         schools="Boulder Valley School District, whose middle schools run interscholastic seasons in sports including basketball, flag football, volleyball, soccer, and wrestling",
         rec="City of Boulder Parks &amp; Recreation, which contracts with outside organizations for non-competitive, skills-based youth sports at its recreation centers and parks",
         local="Officials based in Boulder are a short drive from Longmont and the US-36 cities of Westminster and Broomfield.",
         nearby=["longmont", "westminster", "arvada", "louisville", "superior"]),
    dict(slug="longmont", roads="Highway 119 (the Diagonal) to Boulder, US-287, and Highway 66 toward I-25", name="Longmont", county="Boulder County (with part of the city extending into Weld County)",
         intro="Longmont is the largest city in the St. Vrain Valley, northeast of Boulder.",
         schools="St. Vrain Valley Schools",
         rec="Longmont Recreation Services, which runs a winter youth basketball league for grades 3–12, fall and spring youth volleyball for grades 3–8, and a middle school soccer league with participating St. Vrain Valley schools",
         local="That mix of recreation leagues and school sports makes Longmont a busy place for basketball, volleyball, and soccer officials.",
         nearby=["boulder", "erie", "westminster"]),
    # Batch 2 (Dec 2 2026): checked on erieco.gov (Youth Sports, Schools, Community Profile), broomfield.org (Schools,
    # Youth Athletics, Fall 2025 program guide), highlandsranch.org (About, Youth Sports) and dcsdk12.org (Athletics).
    dict(slug="erie", roads="Highway 7, Highway 52, US-287 on the west, and I-25 just to the east", name="Erie", county="Boulder and Weld counties",
         intro="Erie is a growing town just west of I-25 in the northern Denver metro, and it is where Mile High Officials is based.",
         schools="St. Vrain Valley Schools, including Erie High School and Erie Middle School, with Boulder Valley School District’s Meadowlark PreK-8 also in town",
         rec="Erie Parks &amp; Recreation, whose recreational leagues include youth basketball for ages 4–12 (the 3rd–6th grade season runs mid-January to early March), youth flag football in spring and fall, soccer, volleyball for ages 8–12, and baseball",
         local="As MHO’s hometown, Erie is a natural starting point for officials, with Longmont, Boulder, Broomfield, and Thornton all within a short drive.",
         nearby=["longmont", "broomfield", "boulder", "louisville", "lafayette"]),
    dict(slug="broomfield", roads="US-36, the Northwest Parkway, US-287, and I-25 on its east side", name="Broomfield", county="the City and County of Broomfield, which became Colorado’s newest county in 2001",
         intro="Broomfield sits on the US-36 corridor between Denver and Boulder and is its own consolidated city and county.",
         schools="six public school districts, according to the City and County of Broomfield: Adams 12 Five Star Schools, Boulder Valley, Jeffco, St. Vrain Valley, Brighton, and Fort Lupton",
         rec="Broomfield Recreation, whose youth basketball program for grades 3–8 plays Saturday games in January and February with volunteer coaches and youth officials, and whose fall youth volleyball serves grades 2–8",
         local="With US-36 and the Northwest Parkway, Broomfield officials can reach games in Westminster, Boulder, Erie, and Thornton quickly.",
         nearby=["westminster", "erie", "boulder", "louisville", "superior"]),
    dict(slug="highlands-ranch", roads="C-470, Santa Fe Drive (US-85), and University Boulevard", name="Highlands Ranch", county="Douglas County, about 12 miles south of Denver",
         intro="Highlands Ranch is a master-planned community of about 103,000 people in Douglas County, founded in 1981.",
         schools="Douglas County School District, whose high schools are CHSAA members; Canvas Credit Union Stadium at Highlands Ranch is the home stadium for several of them, including Highlands Ranch, Mountain Vista, and ThunderRidge",
         rec="the Highlands Ranch Metro District, which runs recreation-level youth sports such as baseball and flag football with volunteer coaches, and the Highlands Ranch Community Association, which operates the recreation centers",
         local="Highlands Ranch borders Littleton and Centennial, so officials here are well placed for south-metro games.",
         nearby=["centennial", "littleton", "parker", "castle-rock", "lone-tree", "castle-pines"]),
    # Batch 3 (Dec 3 2026): checked on c3gov.com (Leagues, Schools & Education), littletonco.gov (New to Littleton),
    # ssprd.org (About Us) + southsuburbansports.com (Youth Basketball), chsaanow.com (Arapahoe, Heritage, Littleton),
    # parkerrec.com (Youth Sports, Basketball, Volleyball, Gymnasium, Seasonal Sports At-A-Glance) and dcsdk12.org (Parker region).
    dict(slug="commerce-city", roads="I-76, I-270, US-85, and E-470 on the north side", name="Commerce City", county="Adams County, just northeast of Denver",
         intro="Commerce City sits just northeast of Denver in Adams County and is home to Dick’s Sporting Goods Park, the Colorado Rapids’ stadium.",
         schools="two public school districts, according to the city: Adams County School District 14 in the historic southern part of the city (including Adams City High School) and 27J Schools in the fast-growing northern area",
         rec="Commerce City Parks, Recreation &amp; Golf, whose youth leagues include basketball (grades K–2 in the fall and grades 3–6 from January to March), soccer and volleyball in the spring, fall volleyball, and summer baseball",
         local="Commerce City’s spot between I-76 and I-270 puts officials minutes from Denver, Thornton, and Aurora games.",
         nearby=["denver", "thornton", "aurora", "brighton"]),
    dict(slug="littleton", roads="Santa Fe Drive (US-85), C-470, and Bowles Avenue", name="Littleton", county="Arapahoe County, where it is the county seat, with small parts of the city in Douglas and Jefferson counties",
         intro="Littleton is a historic south-metro city along the South Platte River and the county seat of Arapahoe County.",
         schools="Littleton Public Schools, whose three high schools (Arapahoe, Heritage, and Littleton) are CHSAA members and field a combined boys volleyball team",
         rec="South Suburban Parks and Recreation District, which serves Littleton and runs youth basketball leagues, including a winter recreational league for grades K–8 from November to February",
         local="Littleton officials can reach Centennial, Highlands Ranch, and Lakewood games in a short drive.",
         nearby=["englewood", "centennial", "highlands-ranch", "castle-rock", "sheridan"]),
    dict(slug="parker", roads="Parker Road (Highway 83), E-470, and Lincoln Avenue", name="Parker", county="Douglas County, southeast of Denver",
         intro="Parker is a fast-growing town in Douglas County on the southeast edge of the Denver metro.",
         schools="Douglas County School District, whose Parker-area high schools include Chaparral, Legend, and Ponderosa",
         rec="Parker Recreation, whose volunteer-coached youth leagues include basketball in winter (roughly January to February), spring, and late fall, volleyball and flag football in spring and fall, and outdoor soccer; the Parker Fieldhouse gym splits into four youth-size courts for basketball and volleyball",
         local="Parker officials are a short drive from Aurora, Centennial, and Highlands Ranch games.",
         nearby=["castle-rock", "aurora", "centennial", "highlands-ranch", "castle-pines"]),
    # Batch 4 (Dec 4 2026): checked on englewoodco.gov (Youth Sports, Athletics), pirateyouthsports.com (Current Programs),
    # nces.ed.gov (Englewood High School), northglenn.org (Sports), teamsideline.com/sites/Northglenn (Junior Nuggets),
    # adams12.org (About us), crgov.com (Youth Sports), recreation.crgov.com (Basketball K-8), dcsdk12.org (Castle Rock
    # region) and chsaanow.com (Englewood, Northglenn, Castle View, Douglas County).
    dict(slug="englewood", roads="US-285 (Hampden Avenue), Santa Fe Drive (US-85), and Broadway", name="Englewood", county="Arapahoe County, directly south of Denver",
         intro="Englewood is a close-in suburb on Denver’s south edge, with its own school district and two city recreation centers.",
         schools="Englewood Schools, whose Englewood High School (the Pirates, serving the community since 1913) competes in CHSAA’s Pioneer League",
         rec="Englewood Parks &amp; Recreation, which runs Intro to Sports classes for ages 5–8 and sport camps from the Englewood and Malley recreation centers; Pirate Youth Sports also runs a K–6 recreational 3v3 basketball league in Englewood elementary-school gyms each winter",
         local="Englewood’s spot between Denver and Littleton means officials here are only minutes from games in either direction.",
         nearby=["denver", "littleton", "centennial", "greenwood-village", "sheridan"]),
    dict(slug="northglenn", roads="I-25, 120th Avenue, and E-470 to the north, plus the RTD N Line commuter rail", name="Northglenn", county="Adams County, with a small part in Weld County",
         intro="Northglenn is a north-metro city along I-25, planned in 1959 and incorporated in 1969.",
         schools="Adams 12 Five Star Schools, whose Northglenn High School (the Norse, the district’s oldest high school) competes in CHSAA’s Rocky Mountain League",
         rec="the City of Northglenn, whose Junior Nuggets youth basketball leagues (a partnership with the Denver Nuggets) run in winter, spring, and fall for grades 1–8 with Saturday games at the Northglenn Recreation Center or a local school, along with CARA youth volleyball and girls flag football",
         local="Northglenn sits between Thornton and Westminster, so officials here have a short drive to north-metro games all season.",
         nearby=["thornton", "westminster", "broomfield", "federal-heights"]),
    dict(slug="castle-rock", roads="I-25, Founders Parkway (Highway 86), and US-85", name="Castle Rock", county="Douglas County, where it is the county seat",
         intro="Castle Rock is the county seat of Douglas County, on I-25 at the south end of the Denver metro.",
         schools="Douglas County School District, whose two Castle Rock high school feeders are Castle View and Douglas County High School, both CHSAA members in the Continental League",
         rec="Town of Castle Rock Parks &amp; Recreation, whose youth basketball league for grades K–8 plays Saturday games at local schools and the recreation center (grades 4–8 add playoffs and a skills competition), with youth flag football, volleyball, and baseball leagues as well",
         local="Castle Rock officials can reach Parker, Highlands Ranch, and Littleton games up I-25 and Highway 83.",
         nearby=["parker", "highlands-ranch", "littleton", "castle-pines"]),
    # Batch 5 (Dec 5 2026): checked on ci.wheatridge.co.us (Parks & Recreation news releases: Prospect Park, department
    # facts), cityofgolden.gov + the city's registration site cogoldenweb.myvscloud.com (Youth and Teen Athletics, CARA
    # volleyball), cityoflonetree.com (City History, Recreation, Schools), brightonco.gov (Youth Sports: Basketball, Flag
    # Football, Volleyball) and chsaanow.com (Wheat Ridge, Golden, Brighton).
    dict(slug="wheat-ridge", roads="I-70, Kipling Street, and Wadsworth Boulevard", name="Wheat Ridge", county="Jefferson County, just west of Denver",
         intro="Wheat Ridge is a Jefferson County city along I-70 and Clear Creek, tucked between Denver, Arvada, and Lakewood.",
         schools="Jeffco Public Schools, whose Wheat Ridge High School competes in CHSAA’s Jeffco League",
         rec="Wheat Ridge Parks &amp; Recreation, a nationally accredited city department that runs youth athletics and camps across 20 parks and three recreation facilities; its renovated Prospect Park on West 44th Avenue has two ballfields and a football field",
         local="Wheat Ridge’s central west-side location lets officials reach Arvada, Lakewood, and Denver games in minutes on I-70 or Kipling.",
         nearby=["arvada", "lakewood", "golden", "denver", "edgewater"]),
    dict(slug="golden", roads="US-6, Highway 58, and Highway 93", name="Golden", county="Jefferson County, where it is the county seat",
         intro="Golden is the Jefferson County seat, set where Clear Creek leaves the foothills on the far west edge of the metro.",
         schools="Jeffco Public Schools, whose Golden High School is a CHSAA member in the Jeffco League",
         rec="the City of Golden Recreation Department, whose youth and teen athletics include CARA youth volleyball each fall, with weeknight practices at the Tony Grampsas Gym &amp; Sports Complex and Saturday tournaments, plus middle school sports programs",
         local="Golden officials have a short drive to Wheat Ridge, Lakewood, and Arvada games, and Highway 93 leads north toward Boulder.",
         nearby=["wheat-ridge", "lakewood", "arvada", "boulder"]),
    dict(slug="lone-tree", roads="I-25, C-470, Lincoln Avenue, and RTD light rail", name="Lone Tree", county="northern Douglas County",
         intro="Lone Tree is one of the metro’s younger cities: residents voted to incorporate in November 1995, when about 3,000 people lived there.",
         schools="Douglas County School District, Colorado’s third-largest district, with Highlands Ranch High School among the schools serving the Lone Tree community",
         rec="South Suburban Parks and Recreation District, which operates the 55,000-square-foot Lone Tree Recreation Center with a gym, basketball and volleyball courts, and an indoor track",
         local="Sitting at the I-25 and C-470 interchange, Lone Tree puts officials close to Centennial, Highlands Ranch, and Parker games.",
         nearby=["centennial", "highlands-ranch", "parker", "littleton", "castle-pines"]),
    dict(slug="brighton", roads="I-76, US-85, and E-470", name="Brighton", county="Adams County, where it is the county seat",
         intro="Brighton is the Adams County seat on the northeast edge of the metro, where suburbs meet farmland along the South Platte River.",
         schools="School District 27J, whose Brighton High School competes in CHSAA’s Rocky Mountain League",
         rec="the City of Brighton Recreation Center, whose youth basketball league plays Saturday games from mid-January through late February for ages 6–12, with youth flag football (ages 6–12) and volleyball (ages 8–13) on Saturdays from late September through October",
         local="Brighton officials can head down I-76 or E-470 to Commerce City, Thornton, and Northglenn games.",
         nearby=["commerce-city", "thornton", "northglenn"]),
    # Batch 6 (Dec 6 2026): checked on louisvilleco.gov (Youth Sports, Basketball; city history in the comprehensive plan),
    # superiorcolorado.gov (About Us, Athletic Fields & Courts, recreation news), greenwoodvillage.com (Village History,
    # Recreation, Village Greens Park), fedheights.org (About), hylandhills.gov (About, Youth & Adult Sports),
    # adams12.org (Federal Heights Elementary), bvsd.org and chsaanow.com (Monarch, Cherry Creek). Sheridan skipped:
    # too few official local sources (CHSAA lists Sheridan High School under Englewood).
    dict(slug="louisville", roads="US-36, South Boulder Road, McCaslin Boulevard, and Highway 42", name="Louisville", county="eastern Boulder County",
         intro="Louisville began as a coal-mining town: the Welch Mine opened in 1877, and the city incorporated in 1882.",
         schools="Boulder Valley School District, whose Monarch High School in Louisville is a CHSAA member in the Granite Peaks League",
         rec="the Louisville Recreation &amp; Senior Center, whose youth basketball leagues for grades 1–12 start each January (registration opens in December), along with youth flag football, soccer, and tennis; the city also co-sponsors local groups such as Monarch Little League",
         local="Louisville sits between Boulder, Superior, Lafayette, and Broomfield, so officials here are close to games across Boulder County and the north metro.",
         nearby=["superior", "boulder", "broomfield", "erie", "lafayette"]),
    dict(slug="superior", roads="US-36, McCaslin Boulevard, and Coalton Road", name="Superior", county="Boulder County, with a small part in Jefferson County",
         intro="Superior is a town of about 13,000 on the US-36 corridor between Boulder and Denver, founded in 1896 as a coal camp and incorporated in 1904.",
         schools="Boulder Valley School District, which runs Superior Elementary and Eldorado PK–8 in town; Monarch High School is next door in Louisville",
         rec="the Town of Superior Parks, Recreation &amp; Open Space team at the Superior Community Center, with youth tennis, outdoor sports, and summer sports camps; Community Park on Coalton Road has the Williams Turf Field, sized for regulation football and soccer, and the identical Stewart and Scanlan baseball fields",
         local="Superior officials are minutes from Louisville and Broomfield games and a short drive up US-36 to Boulder.",
         nearby=["louisville", "broomfield", "boulder", "westminster", "lafayette"]),
    dict(slug="greenwood-village", roads="I-25, I-225, Arapahoe Road, and RTD light rail", name="Greenwood Village", county="Arapahoe County, just south of Denver",
         intro="Greenwood Village started as a farming community: on September 8, 1950, residents voted 74–64 to incorporate it as a town named for the historic Greenwood Ranch.",
         schools="Cherry Creek School District, whose Cherry Creek High School in Greenwood Village competes in CHSAA’s Centennial League",
         rec="Greenwood Village Parks, Trails &amp; Recreation, whose youth offerings include Pee Wee basketball and intro-to-sports classes; Village Greens Park, the city’s largest park, is home to Cherry Creek High School athletics and several youth leagues on its multi-use and baseball fields",
         local="Greenwood Village sits along I-25 between Denver and Centennial, so officials here are close to games in the Denver Tech Center area and the south metro.",
         nearby=["centennial", "englewood", "denver", "aurora"]),
    dict(slug="federal-heights", roads="Federal Boulevard (US-287), US-36, and I-25", name="Federal Heights", county="southwest Adams County",
         intro="Federal Heights is a 1.78-square-mile home-rule city about 12 miles northwest of downtown Denver, incorporated in 1940 and home to the Water World water park.",
         schools="Adams 12 Five Star Schools, which runs Federal Heights Elementary School (grades K–5) in the city",
         rec="Hyland Hills Park and Recreation District, set up in 1955 as one of Colorado’s first park and recreation districts, which covers all of Federal Heights; its youth basketball league (ages 6–13) plays Saturday games at the Hyland Hills Sports Center from January through March, and its youth flag football league plays at Clear Creek Valley Park in the fall",
         local="Federal Heights is wedged between Westminster, Northglenn, and Thornton, so officials here can reach north-metro games in minutes.",
         nearby=["westminster", "northglenn", "thornton", "arvada"]),
    # Batch 7 (Dec 7 2026): checked on lafayetteco.gov (Youth athletics, Bob L. Burger Recreation Center, History of Lafayette),
    # coloradoencyclopedia.org (Miller House), chsaanow.com (Centaurus: Granite Peaks League; Rock Canyon: Continental League),
    # castlepinesco.gov (History of Castle Pines), castlepinesathletics.com, DCSD school list (Buffalo Ridge, Timber Trail).
    dict(slug="lafayette", roads="US-287, South Boulder Road, Baseline Road, and Highway 7", name="Lafayette", county="eastern Boulder County",
         intro="Lafayette was founded as a coal town: Mary Miller platted the townsite on her farm in 1888, named it for her late husband, and the town incorporated in 1889.",
         schools="Boulder Valley School District, whose Centaurus High School in Lafayette is a CHSAA member in the Granite Peaks League, playing Class 4A football and Class 6A basketball",
         rec="Lafayette Recreation at the Bob L. Burger Recreation Center, which calls youth athletics one of its largest program areas: youth basketball for grades K–8 and indoor soccer in winter, youth soccer for grades K–8 in spring and fall, and flag football for grades 1–8 in the fall, all run with volunteer coaches",
         local="Lafayette borders Louisville and Erie, so officials here are minutes from games in both towns and a short drive from Boulder and Broomfield.",
         nearby=["louisville", "erie", "boulder", "broomfield", "superior"]),
    dict(slug="castle-pines", roads="I-25, Castle Pines Parkway, and Happy Canyon Road", name="Castle Pines", county="northern Douglas County",
         intro="Castle Pines is one of Colorado’s newest cities: voters approved incorporation in November 2007, the City of Castle Pines North seated its first council in 2008, and residents dropped “North” from the name in 2010.",
         schools="Douglas County School District, which runs Buffalo Ridge and Timber Trail elementary schools in the city; older students in the newer neighborhoods east of I-25 are assigned to Rock Canyon High School, a CHSAA Continental League school in neighboring Highlands Ranch",
         rec="Castle Pines Athletics, a recreational program of non-competitive, co-ed youth sports for ages 3–12 held in the city, alongside city parks such as Elk Ridge Park and about 14 miles of paved trails",
         local="Castle Pines sits on I-25 between Lone Tree and Castle Rock, so officials here can reach Highlands Ranch, Lone Tree, Parker, and Castle Rock games quickly.",
         nearby=["castle-rock", "lone-tree", "highlands-ranch", "parker"]),
    # Batch 8 (Dec 8 2026): checked on Wikipedia/City of Sheridan history (incorporated April 14, 1890), chsaanow.com/schools/sheridan
    # (Foothills League), South Suburban Parks and Recreation Sheridan story map (Sheridan Recreation Center, gym uses),
    # edgewaterco.gov (Programs and Activities), coloradogives.org (Edgewater youth sports ages 4-14), Edgewater Elementary (Jeffco).
    dict(slug="sheridan", roads="US-285, US-85 (Santa Fe Drive), and Federal Boulevard (Highway 88)", name="Sheridan", county="Arapahoe County, just southwest of Denver",
         intro="Sheridan is a small home-rule city of about 2.3 square miles; the town was incorporated on April 14, 1890, and takes its name from General Philip H. Sheridan, who founded nearby Fort Logan.",
         schools="Sheridan School District 2, whose Sheridan High School is a CHSAA member in the Foothills League with teams in football, basketball, wrestling, baseball, and soccer",
         rec="South Suburban Parks and Recreation, which runs the Sheridan Recreation Center next to Sheridan High School; its gymnasium hosts basketball, volleyball, and soccer groups",
         local="Sheridan sits between Denver and Englewood along US-285 and Federal Boulevard, so officials here can reach southwest-metro games quickly.",
         nearby=["englewood", "denver", "lakewood", "littleton"]),
    dict(slug="edgewater", roads="Sheridan Boulevard and West 25th Avenue", name="Edgewater", county="Jefferson County, surrounded by Denver, Lakewood, and Wheat Ridge",
         intro="Edgewater is a compact home-rule city of about 0.7 square miles, named for its lakefront location at Sloan\u2019s Lake and incorporated on November 5, 1904.",
         schools="Jeffco Public Schools, which runs Edgewater Elementary, Lumberg Elementary, and Jefferson High School in the city",
         rec="Edgewater Parks and Recreation, whose low-cost youth sports serve ages 4–14 and have grown from 240 kids in 2012 to a projected nearly 1,200 in 2026, with drop-in basketball and volleyball at the Edgewater Civic Center",
         local="Edgewater sits between Denver, Lakewood, and Wheat Ridge, so officials here are minutes from games on all three sides.",
         nearby=["wheat-ridge", "lakewood", "denver", "golden"]),
]
CITY_BY_SLUG = {c["slug"]: c for c in CITIES}

def city_card_links(slugs):
    return ", ".join(f'<a href="/locations/{s}/">{CITY_BY_SLUG[s]["name"]}</a>' for s in slugs)
for _c in CITIES:
    PAGE_FAQS[f"/locations/{_c['slug']}/"] = [
        (f"Do I need to live in {_c['name']} to officiate with MHO?", f"No. Mile High Officials assigns officials across the Denver metro area, and officials based in {_c['name']} can work games throughout the metro."),
        (f"Which school districts and recreation providers serve {_c['name']}?", f"{_c['name']} is served by {_c['schools']}. Community recreation comes from {_c['rec']}."),
        (f"Can my {_c['name']} league or school request officials?", 'Yes. Call 720-432-0354, email admin@milehighofficials.com, or see <a href="/hire-officials/">how to hire officials</a>.'),
    ]

LOCATIONS_TITLES = {f"/locations/{c['slug']}/": f"Sports Officials in {c['name']}, CO | Mile High Officials" for c in CITIES}
LOCATIONS_TITLES["/locations/erie/"] = "Youth Sports Officials in Erie, CO | Mile High Officials"
LOCATIONS_TITLES["/locations/highlands-ranch/"] = "Sports Officials in Highlands Ranch | Mile High Officials"
LOCATIONS_TITLES["/locations/greenwood-village/"] = "Sports Officials in Greenwood Village | Mile High Officials"
LOCATIONS_TITLES["/locations/federal-heights/"] = "Sports Officials in Federal Heights | Mile High Officials"
SEO_TITLES.update(LOCATIONS_TITLES)
SEO_TITLES.update({
    "/hire-officials/": "Hire Officials for High School & Youth Games in Denver | MHO",
    "/become-a-referee-colorado/": "How to Become a Referee in Colorado: Free to Join | MHO",
    "/become-a-baseball-umpire-colorado/": "How to Become a Baseball Umpire in Colorado (2027) | MHO",
    "/become-a-basketball-referee-colorado/": "How to Become a Basketball Referee in Colorado | MHO",
    "/become-a-soccer-referee-colorado/": "How to Become a Soccer Referee in Colorado (2027) | MHO",
    "/become-a-flag-football-referee-colorado/": "How to Become a Flag Football Referee in Colorado | MHO",
    "/become-a-football-referee-colorado/": "How to Become a Football Referee in Colorado | MHO",
    "/become-a-wrestling-referee-colorado/": "How to Become a Wrestling Referee in Colorado | MHO",
    "/locations/": "Denver Metro Sports Officials | Mile High Officials",
})

# ----- Pages -----

page("/", "Home",
     "Mile High Officials Inc is a 501(c)(3) nonprofit that recruits, trains, mentors, and assigns youth sports officials across the Denver metro area, Colorado.",
     "/",
"""    <section class="hero">
      <div class="wrap hero-grid">
        <div>
          <p class="eyebrow">501(c)(3) nonprofit · Colorado</p>
          <h1>Growing the next generation of sports officials.</h1>
          <p class="lead">Mile High Officials Inc is a nonprofit that recruits, trains, mentors, and assigns sports officials for youth and amateur sports across the Denver metro area in Colorado. Our mission is to grow and develop the next generation of officials so youth games are safe and well run.</p>
          <div class="actions">
            <a class="btn btn-primary" href="tel:7204320354">Call 720-432-0354</a>
            <a class="btn btn-secondary" href="/apply/">Become an official</a>
          </div>
        </div>
        <aside class="hero-panel">
          <picture><source srcset="/assets/img/logo-mark-440.webp" type="image/webp"><img src="/assets/img/logo-mark-256.png" width="220" height="220" alt="Mile High Officials logo" fetchpriority="high"></picture>
          <p>Nationwide shortages mean youth sports need more trained, prepared officials right now.</p>
        </aside>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap">
        """ + cards_html([
            {"title": "Get trained", "text": "Learn positioning, communication, mechanics, and game management from experienced officials."},
            {"title": "Get mentored", "text": "Grow with guidance from experienced officials who help new referees and umpires build confidence."},
            {"title": "Stay in the game", "text": "Keep your connection to youth sports while helping athletes compete in the right environment."},
            {"title": "Build respect", "text": "Develop discipline, communication, and leadership skills that carry beyond the court."},
        ]) + """
        <div class="actions">
          <a class="btn btn-primary" href="/apply/">Become an official</a>
          <a class="btn btn-secondary" href="/donate/">Support the mission</a>
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Recruit. Train. Mentor. Assign.</p>
          <h2>A reputation built on consistency and preparation.</h2>
        </div>
        <div class="stats">
          <div class="stat"><strong>Since 2008</strong><p>Serving the Denver metro area with a focus on consistency, communication, and professionalism.</p></div>
          <div class="stat"><strong>250+ officials</strong><p>Supported by a deep network of qualified officials working high school and collegiate levels.</p></div>
          <div class="stat"><strong>Game ready</strong><p>Training, standards, site supervision, and assignment support built to prepare officials for each game.</p></div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Why officials join</p>
          <h2>A path with purpose in youth sports.</h2>
          <p>If you want to work hard, grow fast, and stay close to the game, officiating gives you a path with purpose. Mile High Officials offers training, structure, and mentorship. Officials are paid for the games they work, and there is no fee to join Mile High Officials as an official. MHO’s program and assigning fees support our nonprofit mission of developing new officials.</p>
        </div>
        """ + cards_html([
            {"num": "01", "title": "Flexible schedule", "text": "Choose assignments that fit your availability and stay active without being locked into a rigid weekly routine."},
            {"num": "02", "title": "Leadership on court", "text": "Officiating builds poise under pressure, clear communication, and the confidence to make difficult decisions in real time."},
            {"num": "03", "title": "Give back", "text": "Help youth sports run the right way by creating safer, more organized, and more competitive game environments."},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Mission in action</p>
          <h2>MHO trains officials to be fundamentally prepared.</h2>
          <p>The mission centers on development, conditioning, education, and professionalism. Every official is expected to arrive ready, know the rules, move with purpose, communicate well, and manage the game from tip-off to final whistle.</p>
        </div>
        <div class="split">
          <div class="list-block">
            <h3>What MHO brings</h3>
            <ul class="plain-list">
              <li>Structured assignment support and up-to-date scheduling.</li>
              <li>Professional expectations backed by site supervision.</li>
              <li>A reputation built on consistency and communication.</li>
              <li>A staff culture that values preparation, accountability, and growth.</li>
            </ul>
          </div>
          <div class="list-block">
            <h3>What we need from you</h3>
            <ul class="plain-list">
              <li>Professional conduct before, during, and after every game.</li>
              <li>Willingness to learn mechanics, rules, and positioning.</li>
              <li>Strong communication and calm under pressure.</li>
              <li>Commitment to showing up early and staying ready.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Simple path in</p>
          <h2>From sports fan to trusted official.</h2>
        </div>
        <div class="steps">
          <div class="step"><div class="step-num">Step 1</div><h3>Reach out</h3><p>Call or submit an inquiry so MHO can learn your background, availability, and sports experience.</p></div>
          <div class="step"><div class="step-num">Step 2</div><h3>Get guided</h3><p>Receive direction on expectations, training, assignments, and what it takes to work games the MHO way.</p></div>
          <div class="step"><div class="step-num">Step 3</div><h3>Take the floor</h3><p>Start building confidence and game presence while serving youth sports in your community.</p></div>
        </div>
      </div>
    </section>

    <section class="section section-alt" id="spring-2027">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Spring 2027</p>
          <h2>Get ready to officiate spring sports.</h2>
          <p>Mile High Officials needs baseball umpires, soccer referees, and flag football officials for spring games in the Denver metro area. Officials are paid $25 to $60 per game, and there is no fee to join.</p>
        </div>
        <div class="cards cards-3">
        <article class="card"><h3>Spring baseball umpires</h3><p>Learn plate work, base coverage, and positioning with mentoring from experienced officials. <a href="/youth-sports-officials/youth-baseball/">Become a baseball umpire</a> or read the <a href="/become-a-baseball-umpire-colorado/">2027 umpire guide</a>.</p></article>
        <article class="card"><h3>Spring soccer referees</h3><p>MHO needs soccer referees in both spring and fall. <a href="/youth-sports-officials/youth-soccer/">Become a soccer referee</a> or read the <a href="/become-a-soccer-referee-colorado/">soccer referee guide</a>.</p></article>
        <article class="card"><h3>Spring flag football officials</h3><p>Start with youth flag football in the spring. <a href="/youth-sports-officials/youth-flag-football/">Become a flag football official</a> or read the <a href="/become-a-flag-football-referee-colorado/">flag football referee guide</a>.</p></article>
      </div>
        <p style="margin-top:1.25rem">New to officiating? Read <a href="/become-a-referee-colorado/">how to become a referee in Colorado</a>. Need officials for your organization? See our <a href="/hire-officials/">sports officiating services</a>.</p>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">For leagues, schools, and tournaments</p>
          <h2>Sports officiating services for Denver metro schools and leagues.</h2>
          <p>Mile High Officials provides sports officiating services and assigning support across the Denver metro area for football, soccer, volleyball, basketball, wrestling, baseball, and flag football. Schedules run through Arbiter Sports, site supervisors support game days, and MHO carries $3M in insurance coverage. Athletic directors and league organizers can <a href="/hire-officials/">hire officials for high school games</a>, youth leagues, and tournaments.</p>
          <p>We assign officials across the metro, including """ + city_card_links(["denver", "aurora", "lakewood", "boulder", "longmont", "englewood", "parker", "castle-rock", "commerce-city", "thornton"]) + """, and <a href="/locations/">more Denver metro communities</a>.</p>
        </div>
        <div class="actions">
          <a class="btn btn-primary" href="/hire-officials/">Hire officials</a>
          <a class="btn btn-secondary" href="/locations/">See our service area</a>
        </div>
      </div>
    </section>

    <section class="cta-band">
      <div class="wrap">
        <h2>Youth sports need more strong officials.</h2>
        <p>Become an official, or support the training and mentorship that prepare new officials for youth games across the Denver metro area.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/">Become an official</a>
          <a class="btn btn-secondary" href="/donate/">Support the mission</a>
        </div>
      </div>
    </section>
""", extra_head='<link rel="preload" as="image" href="/assets/img/hero-court.svg" type="image/svg+xml" fetchpriority="high">')

PAGE_FAQS["/about-us/"] = [('Who is Mile High Officials Inc?', 'Mile High Officials Inc is a Colorado 501(c)(3) nonprofit founded in 2008 and based in Erie, Colorado. It recruits, trains, mentors, and assigns sports officials for youth and amateur sports.'), ('Where does Mile High Officials provide sports officiating services?', 'MHO serves the Denver metro area, including Boulder and Longmont. See our <a href="/locations/">Denver metro locations</a>.'), ('Which sports does Mile High Officials officiate?', 'Basketball and wrestling in winter; football, soccer, and volleyball in fall; baseball, soccer, and youth flag football in spring. See all <a href="/youth-sports-officials/">sports officiated by MHO</a>.'), ('How is Mile High Officials funded?', 'Program and assigning fees and charitable gifts support MHO’s mission. Learn about <a href="/donate/">ways to support MHO</a>, or <a href="/board-of-directors/">meet our Board of Directors</a>.')]

page("/about-us/", "About Us",
     "Mile High Officials Inc (501(c)(3), EIN 45-5183098) has recruited, trained, and assigned Denver metro sports officials since 2008. 250+ officials, free to join.",
     "/about-us/",
"""    <section class="page-hero">
      <div class="wrap">
        <p class="eyebrow">About Mile High Officials</p>
        <h1>Built for the game. Driven by standards.</h1>
        <p class="lead">Mile High Officials Inc is a 501(c)(3) nonprofit organization that recruits, trains, mentors, and assigns sports officials for youth and amateur sports across the Denver metro area in Colorado. Our mission is to grow and develop the next generation of sports officials so youth games are safe and well run.</p>
        <p class="lead">This is not just about filling games. It is about building a reliable, professional, and organized sports environment where leagues, tournaments, athletes, and families can trust the people on the floor.</p>
        <div class="actions">
          <a class="btn btn-primary" href="tel:7204320354">Call 720-432-0354</a>
          <a class="btn btn-secondary" href="/contact-us/">Contact MHO</a>
        </div>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap">
        <article class="card nonprofit-card" id="nonprofit-status">
          <div class="card-num">Nonprofit status</div>
          <h3>Mile High Officials Inc</h3>
          <p>501(c)(3) nonprofit organization · EIN 45-5183098</p>
          <p>Erie, Colorado</p>
          <p>Program and assigning fees and charitable gifts support our mission of recruiting, training, and mentoring new sports officials. Donations are tax-deductible to the extent allowed by law. <a href="/donate/">Ways to give</a> · Meet our <a href="/board-of-directors/">Board of Directors</a>.</p>
        </article>
        <div class="stats" style="margin-top:1.5rem">
          <div class="stat"><strong>Since 2008</strong><p>Serving the Denver metro area with a focus on consistency, preparation, and reputation.</p></div>
          <div class="stat"><strong>250+ officials</strong><p>A large staff of highly qualified officials working high school and collegiate levels.</p></div>
          <div class="stat"><strong>$3M coverage</strong><p>Insurance protection covering contracted officials, staff members, and assigned groups.</p></div>
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Who we are</p>
          <h2>A mission-driven nonprofit with real accountability.</h2>
        </div>
        """ + cards_html([
            {"num": "01", "title": "Mission first", "text": "MHO exists to grow and develop sports officials, with a hands-on standard of training, mentorship, communication, and long-term relationships."},
            {"num": "02", "title": "Professional standards", "text": "Officials are expected to arrive early, know the rules, communicate well, and manage each contest with professionalism."},
            {"num": "03", "title": "Organized support", "text": "From assignments to site supervision, the system is designed to reduce confusion and keep programs running smoothly."},
        ], "cards cards-3") + """
        <blockquote class="quote" style="margin-top:1.5rem">“The mission of Mile High Officials is to develop, condition, supply, and educate officials to be fundamentally prepared for each game assignment.”</blockquote>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">What we offer</p>
          <h2>More than officials. A full system.</h2>
        </div>
        <div class="split">
          <div class="list-block">
            <h3>For leagues and tournaments</h3>
            <ul class="plain-list">
              <li>Reliable <a href="/hire-officials/">sports officiating services and game assigning</a> built around consistency.</li>
              <li>Constant communication between clients, assignors, and officials.</li>
              <li>Site supervisors available to address concerns and issues.</li>
              <li>Program and assigning fees that support our nonprofit mission of developing officials.</li>
              <li>Up-to-date scheduling through Arbiter Sports with 24/7 access.</li>
            </ul>
          </div>
          <div class="list-block">
            <h3>For officials</h3>
            <ul class="plain-list">
              <li>There is no fee to join Mile High Officials as an official.</li>
              <li>Clear expectations and monitored professional standards.</li>
              <li>A development-focused environment built around preparation.</li>
              <li>Access to organized assignments and support.</li>
              <li>A team culture that values communication and accountability.</li>
              <li>A pathway to represent the organization with pride and discipline.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">At a glance</p>
          <h2>Why organizations trust MHO.</h2>
        </div>
        <div class="stats">
          <div class="stat"><strong>24/7</strong><p>Schedule visibility and assignment access through Arbiter Sports.</p></div>
          <div class="stat"><strong>Early</strong><p>Officials are expected to arrive ahead of game time and be ready.</p></div>
          <div class="stat"><strong>Clear</strong><p>Strong communication between assignor, client, and officiating staff.</p></div>
        </div>
        <p style="margin-top:1.25rem;color:var(--ink-2)">Reliable. Built to support a smooth, organized, and well-managed sports program.</p>
      </div>
    </section>
""" + faq_section("/about-us/", "About Mile High Officials: FAQ", alt=False) + """
    <section class="cta-band">
      <div class="wrap">
        <h2>Need officials who show up ready?</h2>
        <p>Mile High Officials is ready to discuss assigning services, answer questions, and support your organization with a dependable, professional officiating program. Learn how to <a href="/hire-officials/" style="color:inherit;text-decoration:underline">hire officials for high school games</a> and youth leagues in the Denver metro area. Want to officiate? Read <a href="/become-a-referee-colorado/" style="color:inherit;text-decoration:underline">how to become a referee in Colorado</a> or <a href="/apply/" style="color:inherit;text-decoration:underline">apply online</a>.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/contact-us/">Talk with MHO</a>
          <a class="btn btn-secondary" href="mailto:admin@milehighofficials.com">Email admin@milehighofficials.com</a>
        </div>
      </div>
    </section>
""")

page("/donate/", "Support MHO",
     "Support Mile High Officials Inc, a 501(c)(3) nonprofit that trains and mentors youth sports officials in Colorado. Give by check or send a donation inquiry.",
     "/donate/",
"""    <section class="page-hero">
      <div class="wrap">
        <p class="eyebrow">Support the mission</p>
        <h1>Help grow the next generation of sports officials.</h1>
        <p class="lead">Mile High Officials sees youth sports officiating as more than game coverage. It develops work ethic, discipline, confidence, leadership, and long-term opportunity for young people stepping into responsibility.</p>
        <p class="lead">Your support helps strengthen the pipeline of youth sports officials and supports the training, development, and mentorship that make that path possible.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/contact-us/?topic=donation#contact-form">Send a donation inquiry</a>
          <a class="btn btn-secondary" href="#give-by-check">Give by check</a>
        </div>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap">
        """ + cards_html([
            {"title": "Shortage", "text": "The current shortage of youth sports officials means more opportunity and greater need for development support."},
            {"title": "Training", "text": "New officials need classroom learning, field training, and self-study before they ever step onto the court or field."},
            {"title": "Mentorship", "text": "Young officials benefit from guidance by experienced referees, coordinators, coaches, and sports leaders."},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Why donate</p>
          <h2>Support youth sports. Build future leaders.</h2>
          <p>Officiating is not just a job. It is character-building work that teaches accountability, decision-making, professionalism, and confidence in high-pressure environments.</p>
        </div>
        """ + cards_html([
            {"num": "01", "title": "Work development", "text": "Young people gain real-world experience through commitment, preparation, communication, and performance under pressure."},
            {"num": "02", "title": "Long-term opportunity", "text": "Officiating opens doors to employment, networking, mentorship, and future leadership roles in and beyond sports."},
            {"num": "03", "title": "Character and confidence", "text": "Refereeing helps young men and women develop authority, resilience, judgment, and the confidence to lead."},
        ], "cards cards-3") + """
        <blockquote class="quote" style="margin-top:1.5rem">“All of this is time well spent, and time building skills and character, all essential for success in the increasingly complex world of the 21st century.”</blockquote>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">What donations help support</p>
          <h2>Back the people who keep youth sports moving.</h2>
        </div>
        <div class="split">
          <div class="list-block">
            <h3>Impact areas</h3>
            <ul class="plain-list">
              <li>Training and development for new youth sports officials.</li>
              <li>Mentorship from experienced referees and coordinators.</li>
              <li>Pathways for boys and girls to step into positions of authority early.</li>
              <li>Opportunities that keep young people connected to the sports they love.</li>
              <li>Growth of a stronger pipeline of officials for the future.</li>
            </ul>
          </div>
          <div class="list-block">
            <h3>Why it matters</h3>
            <ul class="plain-list">
              <li>Shortages in officiating affect the quality and consistency of youth sports programs.</li>
              <li>Refereeing offers flexible work while still leaving room for school, family, and other jobs.</li>
              <li>Young officials build valuable contacts and professional references early.</li>
              <li>The responsibility of officiating creates leadership skills that carry into adult life.</li>
              <li>For many, officiating becomes a lifelong passion and calling.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section class="section" id="how-to-give">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">How to give</p>
          <h2>Ways to support Mile High Officials.</h2>
          <p>Gifts support the officials pipeline: recruiting new officials, training them in rules and mechanics, and pairing them with experienced mentors so they are ready for youth games. MHO does not take online payments on this website at this time.</p>
        </div>
        <div class="split">
          <div class="list-block" id="give-by-check">
            <h3>Give by check</h3>
            <ul class="plain-list">
              <li>Make your check payable to <strong>Mile High Officials Inc</strong>.</li>
              <li>Email <a href="mailto:admin@milehighofficials.com">admin@milehighofficials.com</a> for mailing details.</li>
              <li>Include your name and email address so we can acknowledge your gift.</li>
            </ul>
          </div>
          <div class="list-block">
            <h3>Ask about giving</h3>
            <ul class="plain-list">
              <li>Have a question about donating or other ways to help? Send us a donation inquiry and we will follow up within 24–48 hours.</li>
              <li>You can also email <a href="mailto:admin@milehighofficials.com?subject=Donation%20inquiry">admin@milehighofficials.com</a> or call <a href="tel:7204320354">720-432-0354</a>.</li>
            </ul>
            <div class="actions">
              <a class="btn btn-primary" href="/contact-us/?topic=donation#contact-form">Send a donation inquiry</a>
            </div>
          </div>
        </div>
        <p style="margin-top:1.25rem;color:var(--ink-2)">Mile High Officials Inc is a 501(c)(3) nonprofit organization, EIN 45-5183098. Gifts are tax-deductible to the extent allowed by law.</p>
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">At a glance</p>
          <h2>The value of early responsibility.</h2>
        </div>
        <div class="stats">
          <div class="stat"><strong>Real</strong><p>Work experience at an early age.</p></div>
          <div class="stat"><strong>Strong</strong><p>Leadership and management skills.</p></div>
          <div class="stat"><strong>Wide</strong><p>Networking and reference-building opportunities.</p></div>
        </div>
        <p style="margin-top:1.25rem;color:var(--ink-2)">Lasting: a foundation for future employment and confidence.</p>
      </div>
    </section>

    <section class="cta-band">
      <div class="wrap">
        <h2>Every gift helps prepare new officials.</h2>
        <p>Help support the next generation of youth sports officials and the training, guidance, and mentorship that make youth games safe and well run.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/contact-us/?topic=donation#contact-form">Send a donation inquiry</a>
          <a class="btn btn-secondary" href="#give-by-check">Give by check</a>
        </div>
      </div>
    </section>
""")

page("/board-of-directors/", "Board of Directors",
     "Meet the Mile High Officials Board of Directors: Josh Cochran, Jon Sanders, Drew Holm, Micah Pauldino, and Cassidy Pauldino. Colorado nonprofit since 2008.",
     "/board-of-directors/",
"""    <section class="page-hero">
      <div class="wrap">
        <p class="eyebrow">Board of Directors</p>
        <h1>Leadership with game-level experience.</h1>
        <p class="lead">The Mile High Officials Board of Directors reflects a strong blend of officiating experience, school leadership, and sports organization insight. That mix matters in this industry, where credibility, standards, and relationships shape every assignment.</p>
        <p class="lead">In youth and amateur sports, strong leadership behind the scenes helps create consistency on the court. A knowledgeable board supports standards, development, and partnerships that leagues, schools, and families can trust.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/contact-us/">Connect with MHO</a>
          <a class="btn btn-secondary" href="tel:7204320354">Call 720-432-0354</a>
        </div>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap">
        """ + cards_html([
            {"title": "Industry perspective", "text": "Leadership connected to officiating, education, and organized sports administration."},
            {"title": "Credibility", "text": "Board representation that signals professionalism and confidence to schools, leagues, and event partners."},
            {"title": "Standards", "text": "Support for the kind of accountability and consistency that strong officiating programs need."},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Board members</p>
          <h2>Meet the board: Josh Cochran, Jon Sanders, Drew Holm, Micah Pauldino, and Cassidy Pauldino.</h2>
          <p>The Board of Directors brings together three independent directors, including a charter school executive director and a youth sports founder, with Mile High Officials’ founder and president and its director and financial administrator.</p>
        </div>
        <div class="people">
          <article class="person" id="josh-cochran">
            <h3>Josh Cochran</h3>
            <div class="role">Executive Director, Stargate Charter School</div>
            <p>Offers an educational leadership perspective that aligns with youth development, organizational structure, and the importance of dependable support for student-athletes and school-based programs.</p>
          </article>
          <article class="person" id="jon-sanders">
            <h3>Jon Sanders</h3>
            <div class="role">Founder/CEO, 50-Allstars</div>
            <p>Contributes sports business and program-building experience, helping connect operations, community relationships, and strategic growth within the youth sports space.</p>
          </article>
          <article class="person" id="drew-holm">
            <h3>Drew Holm</h3>
            <div class="role">Independent Director</div>
            <p>Serves as an independent director on the Mile High Officials Board of Directors, supporting the organization’s governance, standards, and youth sports officiating in Colorado.</p>
          </article>
          <article class="person" id="micah-pauldino">
            <h3>Micah Pauldino</h3>
            <div class="role">Founder &amp; President</div>
            <p>Founder and president of Mile High Officials. Sets the organization’s officiating standards and recruits and mentors officials.</p>
          </article>
          <article class="person" id="cassidy-pauldino">
            <h3>Cassidy Pauldino</h3>
            <div class="role">Director &amp; Financial/Billing Administrator</div>
            <p>Serves as a director and as financial and billing administrator for Mile High Officials, maintaining the organization’s bookkeeping and financial records.</p>
          </article>
        </div>
        <p style="margin-top:1.5rem;color:var(--ink-2);max-width:44rem">Mile High Officials’ Board of Directors represents the kind of leadership that matters in the officiating industry: experienced, connected, and grounded in real sports environments.</p>
      </div>
    </section>

    <section class="cta-band">
      <div class="wrap">
        <h2>Serious leadership for a serious sports program.</h2>
        <p>Mile High Officials is guided by leaders who understand the demands of officiating, the needs of youth sports organizations, and the importance of building trust across every level of competition.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/about-us/">Learn more about MHO</a>
          <a class="btn btn-secondary" href="mailto:admin@milehighofficials.com">Email MHO</a>
        </div>
      </div>
    </section>
""")

page("/youth-sports-officials/", "Youth Sports Officials",
     "Become a youth sports official in Colorado with MHO: free to join, training and mentoring for new referees and umpires, $25–$60 per game in Denver metro.",
     "/youth-sports-officials/",
"""    <section class="page-hero">
      <div class="wrap">
        """ + sport_nav("/youth-sports-officials/") + """
        <p class="eyebrow">Youth sports referee recruiting</p>
        <h1>Youth sports officials in Colorado: referees and umpires needed.</h1>
        <p class="lead">Mile High Officials is recruiting youth sports referees, umpires, and officials across the Denver metro area. If you love sports, want to give back, and are ready to lead with confidence, this is a real opportunity. Officials are paid for the games they work. There is no fee to join Mile High Officials as an official.</p>
        <p class="lead">Sports officials play a vital role in shaping the quality of youth athletic programs. It is a challenging job, but when handled the right way, it is rewarding, respected, and deeply connected to the sports you love.</p>
        """ + sport_hero_actions("Apply to officiate youth sports") + """
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap">
        """ + cards_html([
            {"title": "All sports need officials", "text": "Football, soccer, volleyball, basketball, wrestling, baseball, flag football, and more all depend on trained youth sports referees and umpires."},
            {"title": "Flexible work", "text": "Officiating can fit around school, work, family life, and other responsibilities while keeping you close to sports."},
            {"title": "Real growth", "text": "Officials build confidence, communication, decision-making, and leadership under pressure."},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Why this matters</p>
          <h2>Officials shape the game experience.</h2>
        </div>
        """ + cards_html([
            {"num": "01", "title": "Instant decision-making", "text": "Sports officials must make fast judgments, stay calm, and manage game situations with professionalism and authority."},
            {"num": "02", "title": "Conflict resolution", "text": "Referees and umpires help keep games organized by communicating clearly and resolving tension in real time."},
            {"num": "03", "title": "Fitness and focus", "text": "Depending on the sport, officials need awareness, mobility, and the ability to keep up with the action from start to finish."},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Officials by season</p>
          <h2>Which youth sports need officials, and when.</h2>
          <p>Mile High Officials recruits and trains officials ahead of each youth sports season in Colorado. Pick the sport you know best.</p>
        </div>
        """ + SEASON_CARDS + """
        <p style="margin-top:1.25rem"><strong>Staffing a league or school schedule?</strong> Athletic directors and league directors can use MHO’s <a href="/hire-officials/">sports officiating and youth sports referee staffing services</a> for a full season or a single tournament.</p>
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Who can become an official</p>
          <h2>You don’t need a perfect background. You need the right mindset.</h2>
        </div>
        <div class="list-block">
          <ul class="plain-list">
            <li>Former athletes, ex-competitors, parents, teachers, students, and fans can all become youth sports referees.</li>
            <li>You can start by learning the rules of the sport, attending clinics, and getting experience at the local level.</li>
            <li>From there, officials can advance into high school and college sports, and in some cases pursue elite-level opportunities.</li>
            <li>What matters most is professionalism, consistency, communication, and a real passion for officiating.</li>
          </ul>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Why join Mile High Officials</p>
          <h2>Training, opportunity, and a path forward.</h2>
        </div>
        """ + cards_html([
            {"num": "01", "title": "Learn the role", "text": "Get guidance on rules, mechanics, professionalism, and the real expectations of working youth sports events."},
            {"num": "02", "title": "Stay in sports", "text": "Keep your connection to the games you love while helping young athletes compete in a structured environment."},
            {"num": "03", "title": "Build a future", "text": "Officiating can begin as part-time work and grow into a serious long-term lane for skilled, dependable officials."},
        ], "cards cards-3") + """
      </div>
    </section>

""" + howto_section() + f"""
    <section class="section section-alt" id="before-you-apply">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Before you apply</p>
          <h2>What to have ready for your officials application.</h2>
          <p>The online application takes about three minutes. Having these details ready makes it easier to finish in one sitting.</p>
        </div>
        {cards_html([
          {"title":"Your sports and experience","text":"Choose every sport you want to officiate, and list any current certifications. If you have never officiated, choose the sports you would like training in. Certifications are optional on the MHO application."},
          {"title":"A transportation and background check answer","text":"The application asks which city or ZIP code you live in, whether you are 18 or older, whether you have reliable transportation, and whether you are OK with passing a background check."},
          {"title":"At least one reference","text":"Have the name, phone number, and relationship of one reference ready. You can add up to three. A résumé is optional; if you attach one, use a PDF, DOC, or DOCX file of up to 4 MB."}
        ], "cards cards-3")}
        <p style="margin-top:1.25rem">Ready? <a href="/apply/">Start your free MHO application</a>. If you are recruiting officials for your own league or school, you can share this page with former players, coaches, and parents, or <a href="/hire-officials/">request officials from MHO</a>.</p>
      </div>
    </section>
""" + faq_section("/youth-sports-officials/", "Youth sports officiating FAQ", alt=False) + """
    <section class="section">
      <div class="wrap">
        <p>New to officiating? Read our guide: <a href="/become-a-referee-colorado/">how to become a referee in Colorado</a>. For spring, see <a href="/become-a-baseball-umpire-colorado/">how to become a baseball umpire in Colorado</a>, <a href="/become-a-soccer-referee-colorado/">a soccer referee</a>, or <a href="/become-a-flag-football-referee-colorado/">a flag football referee</a>. For fall, see <a href="/become-a-football-referee-colorado/">how to become a football referee in Colorado</a>. For winter, see <a href="/become-a-basketball-referee-colorado/">how to become a basketball referee in Colorado</a> or <a href="/become-a-wrestling-referee-colorado/">a wrestling referee</a>. Officiating near you: <a href="/locations/">Denver metro locations</a>. Need officials for your program? <a href="/hire-officials/">Hire officials for high school games</a> and youth leagues.</p>
      </div>
    </section>

    <section class="cta-band">
      <div class="wrap">
        <h2>Youth sports need more strong officials.</h2>
        <p>If you are ready to become a youth sports referee, youth sports umpire, or youth sports official in Colorado, contact Mile High Officials today and start the process.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/">Apply to become an official</a>
          <a class="btn btn-secondary" href="/hire-officials/">Hire officials</a>
        </div>
      </div>
    </section>
""")

# Sport detail pages
SPORT_PAGES = {
    "youth-basketball": dict(
        title="Youth Basketball Officials",
        kicker="Youth basketball officials",
        h1="Become a youth basketball referee in Colorado.",
        desc="Become a basketball referee in Colorado: free to join MHO, training and mentoring, how IAABO high school certification works, and $25–$60 per game in Denver.",
        leads=[
            "Mile High Officials is recruiting youth basketball officials, new basketball referees, and experienced sports officials who want to stay in the game, get trained, and give back to youth basketball. If you love basketball, there is a place for you here.",
            "We help youth basketball referees build confidence, learn mechanics, improve communication, and step onto the court ready to manage the game the right way.",
        ],
        cta=("Apply to officiate basketball", "mailto:admin@milehighofficials.com?subject=Youth%20Basketball%20Official%20Interest"),
        highlights=[
            {"title": "Train fast", "text": "Learn youth basketball rules, positioning, game flow, and mechanics from experienced officials."},
            {"title": "Work flexible", "text": "Choose opportunities that fit your schedule while staying close to the sport you love."},
            {"title": "Lead games", "text": "Build poise, decision-making, and court presence in live game environments."},
        ],
        why_kicker="Why basketball officials join",
        why_title="The best seat in the gym. The most important job on the floor.",
        why=[
            {"num": "01", "title": "Stay in basketball", "text": "Youth basketball officiating keeps you connected to the game, and officials are paid for the games they work."},
            {"num": "02", "title": "Develop leadership", "text": "Basketball referees learn communication, confidence, conflict management, and decision-making under pressure."},
            {"num": "03", "title": "Serve the game", "text": "Strong youth basketball officials help create fair, organized, and competitive experiences for players and families."},
        ],
        looking_title="Officials who show up ready.",
        looking=[
            "People interested in becoming youth basketball referees in Colorado.",
            "Former players, coaches, parents, students, and sports fans who know the game.",
            "Officials willing to learn rules, mechanics, positioning, and professionalism.",
            "Applicants who can communicate clearly and stay composed under pressure.",
            "Reliable people who want to grow with a mission-driven nonprofit.",
        ],
        band_title="Youth basketball needs more strong officials.",
        band_text="If you are ready to become a youth basketball official, basketball referee, or game official in Colorado, contact Mile High Officials today and take the first step.",
        band_primary=("Call 720-432-0354 now", "tel:7204320354"),
    ),
    "youth-soccer": dict(
        title="Youth Soccer Referees",
        kicker="Youth soccer referees",
        h1="Become a youth soccer referee in Colorado.",
        desc="Become a soccer referee in Colorado: free to join MHO, fall and spring games, U.S. Soccer and high school (HSSO) paths, and $25–$60 per game in Denver.",
        leads=[
            "Mile High Officials is recruiting youth soccer referees, soccer officials, and new referees who want to stay active in the sport and give back to youth soccer. If you know soccer and want to lead matches with confidence, we want to hear from you.",
            "We help youth soccer officials learn positioning, match control, communication, and professional standards so they can walk onto the field prepared.",
        ],
        cta=("Apply to officiate soccer", "mailto:admin@milehighofficials.com?subject=Youth%20Soccer%20Referee%20Interest"),
        highlights=[
            {"title": "Stay in soccer", "text": "Keep your connection to youth soccer while supporting fair, organized competition."},
            {"title": "Learn match control", "text": "Build confidence with rules knowledge, communication, and on-field presence."},
            {"title": "Flexible schedule", "text": "Soccer officiating can fit around school, work, and family life, and referees are paid for the matches they work."},
        ],
        why_kicker="Why soccer officials join",
        why_title="Run the match. Support the game.",
        why=[
            {"num": "01", "title": "Get trained", "text": "Learn youth soccer referee expectations, rules, match flow, and professional conduct."},
            {"num": "02", "title": "Get experience", "text": "Develop leadership skills, communication, and decision-making that carry beyond sports."},
            {"num": "03", "title": "Get involved", "text": "Make a real impact in youth soccer by helping games stay safe, fair, and competitive."},
        ],
        looking_title="Who should apply",
        looking=[
            "People interested in becoming youth soccer referees in Colorado.",
            "Former soccer players, coaches, fans, students, and parents.",
            "Applicants who want to give back and stay connected to the sport.",
            "Officials ready to learn, communicate, and show professionalism on the field.",
        ],
        band_title="Soccer needs more reliable referees.",
        band_text="If you are ready to become a youth soccer referee or soccer official in Colorado, contact Mile High Officials today.",
        band_primary=("Call to join soccer officiating", "tel:7204320354"),
    ),
    "youth-wrestling": dict(
        title="Youth Wrestling Officials",
        kicker="Youth wrestling officials",
        h1="Become a youth wrestling official in Colorado.",
        desc="Become a wrestling official in Colorado: free to join MHO, training and mentoring, how high school wrestling officiating works, and $25–$60 per game in Denver.",
        leads=[
            "Mile High Officials is recruiting youth wrestling officials, wrestling referees, and sports officials who understand the pace, discipline, and control required in wrestling. If you want to stay involved in the sport, this is a meaningful way to do it.",
            "We help wrestling officials develop mat awareness, rules knowledge, confidence, and the composure needed to manage every match professionally.",
        ],
        cta=("Apply to officiate wrestling", "mailto:admin@milehighofficials.com?subject=Youth%20Wrestling%20Official%20Interest"),
        highlights=[
            {"title": "Know the rules", "text": "Train on wrestling rules, positioning, control, and proper match administration."},
            {"title": "Build confidence", "text": "Develop the authority and presence needed for youth wrestling events."},
            {"title": "Stay connected", "text": "Keep your place in wrestling while helping young athletes compete in the right environment."},
        ],
        why_kicker="Why wrestling officials matter",
        why_title="Discipline, control, and match integrity.",
        why=[
            {"num": "01", "title": "Structured training", "text": "Learn how to manage youth wrestling matches with consistency and rule-based confidence."},
            {"num": "02", "title": "Real leadership", "text": "Wrestling officials must stay sharp, decisive, and calm under pressure in every situation."},
            {"num": "03", "title": "Community impact", "text": "Help young wrestlers compete in safe, organized, and professionally managed events."},
        ],
        looking_title="Who should apply",
        looking=[
            "People interested in becoming youth wrestling referees in Colorado.",
            "Former wrestlers, coaches, parents, and fans who know the sport.",
            "Applicants who value discipline, professionalism, and preparation.",
            "Officials willing to learn mat control, mechanics, and consistent communication.",
        ],
        band_title="Wrestling needs more prepared officials.",
        band_text="If you want to become a youth wrestling official or wrestling referee in Colorado, contact Mile High Officials today and take the next step.",
        band_primary=("Call to join wrestling officiating", "tel:7204320354"),
    ),
    "youth-football": dict(
        title="Youth Football Officials",
        kicker="Youth football officials",
        h1="Become a youth football official in Colorado.",
        desc="Become a football referee in Colorado: free to join MHO, training and mentoring, how CFOA high school certification works, and $25–$60 per game in Denver.",
        leads=[
            "Mile High Officials is recruiting youth football officials, football referees, and game officials who want to stay involved in football and work in a role that requires confidence, awareness, and strong communication. If you know the game, there is a place for you here.",
            "We help new and experienced football officials learn mechanics, crew communication, rule enforcement, and game management so they arrive prepared every week.",
        ],
        cta=("Apply to officiate football", "mailto:admin@milehighofficials.com?subject=Youth%20Football%20Official%20Interest"),
        highlights=[
            {"title": "Crew-based training", "text": "Learn football mechanics, positioning, signals, and communication with the full crew in mind."},
            {"title": "Flexible opportunity", "text": "Football officiating offers meaningful work for people who want to stay connected to the sport."},
            {"title": "Game-day leadership", "text": "Take ownership of pace, control, and professionalism on the field."},
        ],
        why_kicker="Why football officials join",
        why_title="Know the game. Lead the field.",
        why=[
            {"num": "01", "title": "Stay in football", "text": "Youth football officiating keeps former players, coaches, and fans active in the sport they know best."},
        ],
        looking_title=None,
        looking=None,
        band_title="Ready to officiate youth football in Colorado?",
        band_text="If you know the game and want to work as a youth football official, contact Mile High Officials to talk about training, expectations, and next steps.",
        band_primary=("Call 720-432-0354", "tel:7204320354"),
        truncated=True,
    ),
    "youth-baseball": dict(
        title="Youth Baseball Umpires",
        kicker="Youth baseball umpires",
        h1="Become a youth baseball umpire in Colorado.",
        desc="Become a youth baseball umpire with Mile High Officials: free to join, umpire training and mentoring, $25–$60 per game, spring games in the Denver metro area.",
        leads=[
            "Mile High Officials is recruiting youth baseball umpires, baseball officials, and dependable sports-minded people who want to stay involved in baseball, give back to youth sports, and develop leadership skills.",
            "We train youth baseball umpires in rules, positioning, mechanics, game flow, and professional communication so they can step on the field prepared.",
        ],
        cta=("Apply to officiate baseball", "mailto:admin@milehighofficials.com?subject=Youth%20Baseball%20Umpire%20Interest"),
        highlights=[
            {"title": "Baseball mechanics", "text": "Train on plate work, base coverage, positioning, signals, and game control."},
            {"title": "Flexible schedule", "text": "Baseball umpiring can fit around your schedule, and umpires are paid for the games they work."},
            {"title": "Professional growth", "text": "Develop confidence, communication, and leadership every time you take the field."},
        ],
        why_kicker="Why baseball umpires join",
        why_title="Call it clean. Run it right.",
        why=[
            {"num": "01", "title": "Stay in baseball", "text": "Youth baseball umpiring keeps you around the game while helping the next generation compete."},
            {"num": "02", "title": "Build authority", "text": "Umpires sharpen judgment, calm communication, and the ability to manage pressure professionally."},
            {"num": "03", "title": "Support fair play", "text": "Reliable baseball officials are essential to organized, fair, and well-run youth games."},
        ],
        looking_title="Who should apply",
        looking=[
            "People interested in becoming youth baseball umpires in Colorado.",
            "Former players, coaches, students, parents, and baseball fans.",
            "Applicants willing to learn rules, rotations, mechanics, and game management.",
            "Dependable people who want to represent baseball with professionalism.",
        ],
        band_title="Baseball needs more reliable umpires.",
        band_text="If you are ready to become a youth baseball umpire or baseball official in Colorado, contact Mile High Officials today.",
        band_primary=("Request more info", "/contact-us/"),
    ),
    "youth-volleyball": dict(
        title="Youth Volleyball Officials",
        kicker="Youth volleyball officials",
        h1="Become a youth volleyball official in Colorado.",
        desc="Become a youth volleyball referee in Colorado: free to join Mile High Officials, training and mentoring, fall games in the Denver metro, $25–$60/game.",
        leads=[
            "Mile High Officials is recruiting youth volleyball officials, new volleyball referees, and experienced sports officials across the Denver metro area who want to stay close to the game. Volleyball is a fall sport for MHO, and officials are paid for the games they work.",
            "We help youth volleyball officials learn rules, positioning, signals, and match management so they step onto the court prepared and ready to run every set the right way.",
        ],
        cta=("Apply to officiate volleyball", "mailto:admin@milehighofficials.com?subject=Youth%20Volleyball%20Official%20Interest"),
        highlights=[
            {"title": "Learn the court", "text": "Train on youth volleyball rules, positioning, signals, and match flow with guidance from experienced officials."},
            {"title": "Work flexible", "text": "Choose matches that fit your schedule while staying connected to the sport you love."},
            {"title": "Lead with poise", "text": "Build the focus, judgment, and communication needed to manage fast rallies and close sets."},
        ],
        why_kicker="Why volleyball officials join",
        why_title="Every rally needs a steady official.",
        why=[
            {"num": "01", "title": "Stay in volleyball", "text": "Youth volleyball officiating keeps former players, coaches, and fans connected to the sport, and officials are paid for the games they work."},
            {"num": "02", "title": "Develop leadership", "text": "Volleyball officials sharpen judgment, clear communication, and calm decision-making under pressure."},
            {"num": "03", "title": "Serve the game", "text": "Prepared volleyball officials help create fair, organized, and well-run matches for players and families."},
        ],
        looking_title="Who should apply",
        looking=[
            "People interested in becoming youth volleyball referees in Colorado.",
            "Former volleyball players, coaches, parents, students, and fans.",
            "Applicants willing to learn rules, mechanics, signals, and professionalism.",
            "Reliable people who communicate clearly and stay composed under pressure.",
        ],
        band_title="Volleyball needs more strong officials.",
        band_text="If you are ready to become a youth volleyball official or volleyball referee in Colorado, contact Mile High Officials today and take the first step.",
        band_primary=("Call 720-432-0354", "tel:7204320354"),
    ),
    "youth-flag-football": dict(
        title="Youth Flag Football Officials",
        kicker="Youth flag football officials",
        h1="Become a youth flag football referee in Colorado.",
        desc="Become a flag football referee in Colorado: free to join MHO, spring youth games, the high school girls flag football (CFFO) path, and $25–$60 per game.",
        leads=[
            "Mile High Officials is recruiting youth flag football officials, flag football referees, and game officials across the Denver metro area. Youth flag football is a spring sport for MHO, and officials are paid for the games they work.",
            "We help flag football officials learn rules, positioning, signals, and game management so they arrive ready to keep every game fair, safe, and moving.",
        ],
        cta=("Apply to officiate flag football", "mailto:admin@milehighofficials.com?subject=Youth%20Flag%20Football%20Official%20Interest"),
        highlights=[
            {"title": "Know the rules", "text": "Learn youth flag football rules, positioning, signals, and game flow from experienced officials."},
            {"title": "Flexible schedule", "text": "Flag football officiating can fit around school, work, and family life while keeping you close to football."},
            {"title": "Game-day leadership", "text": "Build confidence, clear communication, and control on the field."},
        ],
        why_kicker="Why flag football officials join",
        why_title="Keep the game fair and moving.",
        why=[
            {"num": "01", "title": "Stay in football", "text": "Flag football officiating keeps former players, coaches, and fans active in the game they know, and officials are paid for the games they work."},
            {"num": "02", "title": "Build confidence", "text": "Flag football referees sharpen judgment, communication, and composure every time they take the field."},
            {"num": "03", "title": "Support young athletes", "text": "Prepared flag football officials help young players learn the game in a safe, organized environment."},
        ],
        looking_title="Who should apply",
        looking=[
            "People interested in becoming youth flag football referees in Colorado.",
            "Former football and flag football players, coaches, parents, students, and fans.",
            "Applicants willing to learn rules, mechanics, signals, and game management.",
            "Dependable people who want to represent the game with professionalism.",
        ],
        band_title="Flag football needs more reliable referees.",
        band_text="If you are ready to become a flag football referee or youth flag football official in Colorado, contact Mile High Officials today.",
        band_primary=("Call 720-432-0354", "tel:7204320354"),
    ),
}

# Sport-specific deep dives (Dec 15 2026, from GSC queries). Outside facts checked Dec 15 2026 on chsbua.com, cwoa.us, officials.chsaa.org.
SPORT_DEEP = {
    "youth-baseball": dict(
        kicker="Umpire training",
        h2="Baseball umpire training, certification, and staffing in the Denver metro.",
        intro="Baseball is a spring sport for Mile High Officials, so the time to apply is before the season starts. In 2027, CHSAA lists March 1 as the first high school baseball practice and March 6 as the first scrimmage or contest.",
        cards=[
            {"title": "Umpire training with MHO", "text": "You do not need a certification to apply. MHO trains new umpires on plate and base mechanics, positioning, strike zone consistency, and calm communication with coaches, with mentoring from experienced officials."},
            {"title": "High school umpire certification", "text": 'High school baseball in Colorado is a spring sport sanctioned by CHSAA. The <a href="https://www.chsbua.com/" rel="noopener">Colorado High School Baseball Umpires Association</a> runs umpire training and development and takes interest forms from new umpires, and the <a href="https://officials.chsaa.org/" rel="noopener">CHSAA Officials Center</a> handles registration by sport. MHO officials must be at least 14 to work high school games.'},
            {"title": "Gear and uniform", "text": "Plate umpires wear protective gear such as a mask, chest protector, and shin guards. CHSBUA lists an MLB-style black shirt with gray panels as its official uniform and asks partners to match."},
            {"title": "Pay and cost", "text": f"Officials are paid {PAY} for the games they work. There is no fee to join Mile High Officials."},
            {"title": "Baseball umpire staffing for leagues", "text": 'Running a league, school, or tournament? <a href="/hire-officials/#baseball-staffing">Send MHO your baseball schedule</a>. Tell us the levels, the number of umpires per game, and how many fields run at once. Schedules run through Arbiter Sports, site supervisors support game days, and MHO carries $3M in insurance coverage.'},
            {"title": "Pair it with other seasons", "text": 'Many umpires also officiate <a href="/youth-sports-officials/youth-football/">football</a> in the fall or <a href="/youth-sports-officials/youth-basketball/">basketball</a> in the winter.'},
        ],
    ),
    "youth-wrestling": dict(
        kicker="High school wrestling",
        h2="How high school wrestling officiating works in Colorado.",
        intro="Wrestling is a winter sport for MHO. If you want to officiate high school wrestling as well as youth events, here is how the paths fit together.",
        cards=[
            {"title": "Start with MHO", "text": "MHO trains and mentors new wrestling officials on rules, mat positioning, match control, and administration. Experience helps, but it is not required, and there is no fee to join MHO."},
            {"title": "CHSAA wrestling registration", "text": 'To officiate CHSAA-sanctioned wrestling, officials register with the <a href="https://cwoa.us/becomeofficial.html" rel="noopener">Colorado Wrestling Officials Association (CWOA)</a>: pass the rules test, then attend a rules clinic and two work sessions. CWOA sets its own registration fee and dates; as of December 2026 its site says 2026–27 registration is closed and reopens in April 2027. <a href="/become-a-wrestling-referee-colorado/#high-school">See each step</a>.'},
            {"title": "Age and pay", "text": f"MHO officials must be at least 14 to work high school games, and officials are paid {PAY} for the games they work."},
            {"title": "Wrestling officials for events", "text": 'Hosting duals or a tournament in the Denver metro area? <a href="/hire-officials/">Request wrestling officials from MHO</a>; assignments run through Arbiter Sports.'},
        ],
    ),
}

# Dec 16 2026 deep dives (W4-1 spring push + GSC certification queries). Outside facts checked Dec 16 2026 on
# coloradosoccer.org, hsso-colorado.org, coflagfbofficials.org, breakawaydata.com/denverpost.com (CHSAA flag football sanctioning),
# chsaanow.com/officials/basketball (IAABO, Board 4, Denver Area 8), cfoaonline.com and the CSFOA FAQ (CFOA recognized by CHSAA).
SPORT_DEEP.update({
    "youth-soccer": dict(
        kicker="Spring soccer",
        h2="Soccer referee certification and seasons in Colorado.",
        intro="Soccer runs in both the fall and spring with MHO. Spring is also when Colorado high school girls soccer is played, so now is a good time to get started.",
        cards=[
            {"title": "Start with MHO", "text": "You do not need a license to apply. MHO trains new soccer referees on the rules, positioning, signals, and calm match management, with mentoring from experienced officials. There is no fee to join."},
            {"title": "U.S. Soccer referee license", "text": 'Club and recreational soccer in Colorado uses U.S. Soccer referee licenses. <a href="https://www.coloradosoccer.org/become-a-referee" rel="noopener">Colorado Soccer Association</a> runs the courses, and its first-time referee training combines online learning with an on-field session. As of December 2026, its site says 2026–27 classes are open.'},
            {"title": "High school soccer (CHSAA)", "text": 'High school referees register with CHSAA and join <a href="https://hsso-colorado.org/" rel="noopener">Colorado High School Soccer Officials (HSSO)</a>. HSSO requires a current U.S. Soccer referee registration first. Boys play in the fall and girls in the spring; HSSO lists March 6, 2027 as the first competition of the spring 2027 girls season. <a href="/become-a-soccer-referee-colorado/#high-school">See each step and the cost</a>.'},
            {"title": "Age and pay", "text": f"MHO officials must be at least 14 to work high school games, and officials are paid {PAY} for the games they work."},
            {"title": "Soccer referees for leagues", "text": 'Running a league, school, or tournament? <a href="/hire-officials/">Request soccer referees from MHO</a>. Schedules run through Arbiter Sports, and site supervisors support game days.'},
            {"title": "Pair it with other seasons", "text": 'Spring soccer pairs with <a href="/youth-sports-officials/youth-baseball/">baseball</a> or <a href="/youth-sports-officials/youth-flag-football/">flag football</a>; in the fall, many soccer referees also work <a href="/youth-sports-officials/youth-volleyball/">volleyball</a>.'},
        ],
    ),
    "youth-flag-football": dict(
        kicker="Flag football paths",
        h2="Youth and high school flag football officiating in Colorado.",
        intro="Youth flag football is a spring sport for MHO. High school girls flag football is a separate CHSAA sport played in the fall, so officials can work both.",
        cards=[
            {"title": "Spring youth games with MHO", "text": f"No officiating experience is needed. MHO trains new officials on flag football rules, positioning, signals, and game flow. There is no fee to join, and officials are paid {PAY} for the games they work."},
            {"title": "High school girls flag football", "text": 'CHSAA sanctioned girls flag football in April 2024, and it is played in the fall. <a href="https://www.coflagfbofficials.org/become-an-official.html" rel="noopener">Colorado Flag Football Officials (CFFO)</a> provides officials for CHSAA games: register with CFFO and CHSAA, complete online training, and pass a rules test. CFFO says registration usually opens around April, with training June to August. <a href="/become-a-flag-football-referee-colorado/#high-school">See the steps and 2027 dates</a>.'},
            {"title": "Move up to tackle football", "text": 'Flag football builds the mechanics and field awareness many officials use in <a href="/youth-sports-officials/youth-football/">youth football</a>, a fall sport for MHO. See <a href="/become-a-football-referee-colorado/">how to become a football referee</a>.'},
            {"title": "Flag football officials for leagues", "text": 'Running a spring flag league or tournament in the Denver metro area? <a href="/hire-officials/">Request flag football officials from MHO</a>.'},
        ],
    ),
    "youth-basketball": dict(
        kicker="Basketball certification",
        h2="How basketball referee certification works in Colorado.",
        intro="Basketball is a winter sport for MHO, and the season is underway. Here is how youth and high school basketball officiating fit together.",
        cards=[
            {"title": "Start with MHO", "text": "You do not need a certification to apply. MHO trains new referees on youth basketball rules, positioning, mechanics, and communication with coaches, with mentoring from experienced officials. There is no fee to join."},
            {"title": "IAABO certification", "text": 'Colorado certifies high school basketball officials through the International Association of Approved Basketball Officials (IAABO). New officials register for an online course and pass the IAABO certification exam; the <a href="https://chsaanow.com/officials/basketball" rel="noopener">CHSAA basketball officials page</a> has the registration link. <a href="/become-a-basketball-referee-colorado/#certification">See each step and the cost</a>.'},
            {"title": "Denver area officials", "text": "CHSAA’s basketball officials page lists Denver as Area 8. MHO assigns youth and school basketball officials across the Denver metro area."},
            {"title": "Age and pay", "text": f"MHO officials must be at least 14 to work high school games, and officials are paid {PAY} for the games they work."},
            {"title": "Basketball officials for leagues", "text": 'Running a league, school, or tournament? <a href="/hire-officials/">Request basketball officials from MHO</a>. Schedules run through Arbiter Sports, and MHO carries $3M in insurance coverage.'},
            {"title": "Pair it with volleyball", "text": 'Many basketball officials also work <a href="/youth-sports-officials/youth-volleyball/">volleyball</a> in the fall, so they stay busy across seasons.'},
        ],
    ),
    "youth-football": dict(
        kicker="Football certification",
        h2="Football referee certification in Colorado.",
        intro="Football is a fall sport for MHO. Officials who also want to work high school football have a separate path through CHSAA's football officials association.",
        cards=[
            {"title": "Start with MHO", "text": "You do not need a certification to apply. MHO trains new football officials on mechanics, crew communication, rule enforcement, and game management. There is no fee to join."},
            {"title": "High school football (CFOA)", "text": 'The <a href="https://cfoaonline.com/" rel="noopener">Colorado Football Officials Association (CFOA)</a> is the officials association for CHSAA football. Registered CFOA officials take annual rules and mechanics exams each summer; for 2026, CFOA listed exams opening July 1 and a master clinic in Denver on July 25. <a href="/become-a-football-referee-colorado/#high-school">See each step, the tests, and 2027 dates</a>.'},
            {"title": "Get reps in the spring", "text": 'Spring <a href="/youth-sports-officials/youth-flag-football/">youth flag football</a> with MHO is a good way to build field mechanics before the fall season.'},
            {"title": "Age and pay", "text": f"MHO officials must be at least 14 to work high school games, and officials are paid {PAY} for the games they work."},
            {"title": "Football officials for leagues", "text": 'Running a youth league or school schedule in the Denver metro area? <a href="/hire-officials/">Request football officials from MHO</a>.'},
            {"title": "Pair it with other seasons", "text": 'Many football officials also umpire <a href="/youth-sports-officials/youth-baseball/">baseball</a> in the spring or work <a href="/youth-sports-officials/youth-basketball/">basketball</a> in the winter.'},
        ],
    ),
})

def deep_section(slug, alt):
    d = SPORT_DEEP.get(slug)
    if not d:
        return ""
    cls = "section section-alt" if alt else "section"
    return f"""
    <section class="{cls}" id="{escape(d['kicker'].lower().replace(' ', '-'))}">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">{escape(d['kicker'])}</p>
          <h2>{escape(d['h2'])}</h2>
          <p>{escape(d['intro'])}</p>
        </div>
        {cards_html(d['cards'], 'cards cards-3')}
      </div>
    </section>
"""

# Season, hire wording and related sports for every sport page
SPORT_META = {
    "youth-basketball": dict(noun="basketball officials", related=["youth-volleyball"]),
    "youth-soccer": dict(noun="soccer referees", related=[]),
    "youth-wrestling": dict(noun="wrestling officials", related=[]),
    "youth-football": dict(noun="football officials", related=["youth-flag-football"]),
    "youth-baseball": dict(noun="baseball umpires", related=[]),
    "youth-volleyball": dict(noun="volleyball officials", related=["youth-basketball"]),
    "youth-flag-football": dict(noun="flag football officials", related=["youth-football"]),
}

def related_section(slug, alt):
    meta = SPORT_META[slug]
    label = SPORT_LABEL[slug]
    seasons = [n for n, _, slugs in SEASONS if slug in slugs]
    season_txt = " and ".join(x.lower() for x in seasons)
    others = []
    for n, _, slugs in SEASONS:
        if slug in slugs:
            others += [x for x in slugs if x != slug and x not in others]
    others += [x for x in meta["related"] if x not in others]
    if len(others) == 1:
        other_links = sport_link(others[0])
    else:
        other_links = ", ".join(sport_link(x) for x in others[:-1]) + (", and " if len(others) > 2 else " and ") + sport_link(others[-1])
    sport_word = label.lower()
    if len(seasons) == 1:
        season_line = f"{label[0]}{label[1:].lower()} is a {season_txt} sport for Mile High Officials."
    else:
        season_line = f"Mile High Officials needs {sport_word} officials in both the {season_txt} seasons."
    cls = "section section-alt" if alt else "section"
    return f"""
    <section class="{cls}">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Season and related sports</p>
          <h2>When MHO needs {escape(meta['noun'])}.</h2>
          <p>{season_line} Explore more youth sports officiating: {other_links}, or see the <a href="/youth-sports-officials/">youth sports officials overview</a>.</p>
          <p>Need {escape(meta['noun'])} for your league, school, or tournament? <a href="/hire-officials/">Hire {escape(meta['noun'])} through MHO</a> or <a href="/contact-us/?topic=assigning&amp;sport={APPLY_SLUG[slug]}#contact-form">send us your schedule</a> to request assigning services.</p>
        </div>
      </div>
    </section>
"""

# Winter and spring 2027 planning sections (Jan 1, 2027).
SPORT_PLAN = {'youth-soccer': {'kicker': 'Spring 2027 planning', 'h2': 'Getting ready for spring soccer games in 2027.', 'intro': 'Whether you want to referee your first soccer match or need referees for a spring season, a few details help you prepare before the opening kickoff.', 'cards': [{'title': 'Know the two spring calendars', 'text': 'Colorado high school girls soccer starts practice March 1, and the first games can be played March 6, 2027. Youth and recreational leagues set their own dates. See the <a href="/become-a-soccer-referee-colorado/#season-dates">spring 2027 high school soccer dates</a>.'}, {'title': 'Choose the path that fits you', 'text': 'Apply to MHO if you want training and mentoring for youth soccer games; no license is needed to apply. If you also want to referee club or high school matches, read about the <a href="/become-a-soccer-referee-colorado/">U.S. Soccer license and Colorado high school registration</a>.'}, {'title': 'List every age group', 'text': 'Younger divisions often play with fewer players on smaller fields for shorter halves. Before each season, ask which rules apply to each age group. Our guide explains <a href="/become-a-soccer-referee-colorado/#age-groups">youth soccer rules by age</a>.'}, {'title': 'Send a complete league schedule', 'text': 'League directors: include field locations, age groups, kickoff times, and how many referees you want for each match. Recreational and competitive divisions should be listed separately if their rules differ.'}, {'title': 'Prepare for rain and makeup games', 'text': 'For outdoor spring games, name one person who decides whether a match is delayed or canceled, and tell us how officials will hear about the change. Send makeup dates as soon as you schedule them.'}, {'title': 'Start now', 'text': '<a href="/apply/?sport=soccer">Apply to referee soccer</a>, or, if you run a league or tournament, <a href="/contact-us/?topic=assigning&amp;sport=soccer#contact-form">send MHO your schedule</a> for spring 2027.'}]}, 'youth-flag-football': {'kicker': 'Spring 2027 planning', 'h2': 'Planning officials for a spring flag football league.', 'intro': 'Youth flag football leagues do not all play under the same rules. Agreeing on the rules before the season starts makes games easier for officials, coaches, and players.', 'cards': [{'title': 'Pick one rule book', 'text': 'Tell MHO whether your spring league uses its own written rules or follows a program such as NFL FLAG. Colorado high school girls flag football uses NFHS rules and is played in the fall. See the <a href="/become-a-flag-football-referee-colorado/#rules">flag football rules to know</a>.'}, {'title': 'Spell out local changes', 'text': 'Write down how many players are on the field, how long games last, which divisions play, and any changes for younger players. Share the same document with coaches before opening day.'}, {'title': 'Set up the fields', 'text': 'Mark sidelines, end zones, and any no-running zones before the first whistle, and decide who provides game balls and flags. Give each field a clear name or number so officials and teams can find it.'}, {'title': 'Count simultaneous games', 'text': 'Count the fields in use during your busiest time slot and multiply by the officials you want on each field. Include playoff and championship days. <a href="/hire-officials/#tournament-staffing">See tournament staffing examples</a>.'}, {'title': 'Moving from football to flag', 'text': 'Former tackle football players should review the differences before their first game, especially tackling, which is replaced by pulling flags. In the fall, you can go the other direction and work <a href="/youth-sports-officials/youth-football/">youth football</a>.'}, {'title': 'Apply or request officials', 'text': '<a href="/apply/?sport=flag-football">Apply to referee flag football</a>, or, if you run a spring league or tournament, <a href="/contact-us/?topic=assigning&amp;sport=flag-football#contact-form">send MHO your schedule</a> with your rules.'}]}, 'youth-basketball': {'kicker': 'Winter 2026–27', 'h2': 'Basketball officiating for youth leagues and school gyms.', 'intro': 'Youth basketball and high school basketball share many rules, but youth leagues often change them. Here is what to check during the winter season.', 'cards': [{'title': 'Check the league’s youth rules', 'text': 'Before a youth game, find out the length of each period, whether players may use full-court defense, and how fouls and free throws are handled. If you organize the league, send those rules with your schedule.'}, {'title': 'High school games this season', 'text': 'Colorado varsity games use a 35-second shot clock for the first time in 2026–27. Youth leagues do not necessarily use one. Read about the <a href="/become-a-basketball-referee-colorado/#rules">recent high school basketball rule changes</a>.'}, {'title': 'Get the scorer’s table ready', 'text': 'Hosts should decide who keeps the scorebook and who runs the game clock. Tell officials where to check in, which entrances are open, and who to contact if several courts are in use.'}, {'title': 'Split courts and back-to-back games', 'text': 'If a gym is divided into several courts, list each court and time slot. Leave room between games for teams to change over, especially when the same officials would work consecutive games.'}, {'title': 'Learn with MHO first', 'text': 'You can apply to MHO without a basketball certification. High school games under CHSAA require IAABO certification. Compare the paths in our <a href="/become-a-basketball-referee-colorado/">Colorado basketball referee certification guide</a>.'}, {'title': 'Apply or request referees', 'text': '<a href="/apply/?sport=basketball">Apply to referee basketball</a>, or, if you need officials for a league or school, <a href="/contact-us/?topic=assigning&amp;sport=basketball#contact-form">send MHO your schedule</a>.'}]}, 'youth-wrestling': {'kicker': 'Duals and tournaments', 'h2': 'Planning wrestling officials for duals and tournaments.', 'intro': 'A wrestling tournament can keep several mats running at once. These preparations help hosts and officials start on time.', 'cards': [{'title': 'Assign officials by mat', 'text': 'Tell MHO how many mats you plan to use and when the first match starts. If you add a mat later, let us know as early as you can. <a href="/contact-us/?topic=assigning&amp;sport=wrestling#contact-form">Send MHO your wrestling schedule</a> to request officials.'}, {'title': 'Name the rules for the event', 'text': 'Say whether the event uses high school (folkstyle) rules, freestyle, Greco-Roman, or modified youth rules. The Colorado high school path and the USA Wrestling path are explained in our <a href="/become-a-wrestling-referee-colorado/">wrestling referee guide</a>.'}, {'title': 'Staff the scorer’s tables', 'text': 'Arrange a person at each mat to record points, and give mats enough space between them. Officials and table workers should agree on scoring signals before the first match.'}, {'title': 'Have weigh-in details ready', 'text': 'Hosts should decide who runs weigh-ins and skin checks and record the weight class for each wrestler. Clear records help officials start matches without delays.'}, {'title': 'Review this season’s changes', 'text': 'For 2026–27 high school wrestling, NFHS changed rules on recovery time, out-of-bounds stalling, and tournament byes. Read the <a href="/become-a-wrestling-referee-colorado/#rules-2026-27">2026–27 wrestling rule changes</a>.'}, {'title': 'Start during the season', 'text': 'CWOA’s registration for new high school officials is closed for 2026–27 and reopens in April 2027, according to its site in December 2026. You can still <a href="/apply/?sport=wrestling">apply to officiate wrestling with MHO</a>.'}]}}

def plan_section(slug, alt):
    d = SPORT_PLAN.get(slug)
    if not d:
        return ""
    cls = "section section-alt" if alt else "section"
    return f"""
    <section class="{cls}" id="season-planning">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">{escape(d['kicker'])}</p>
          <h2>{escape(d['h2'])}</h2>
          <p>{escape(d['intro'])}</p>
        </div>
        {cards_html(d['cards'], 'cards cards-3')}
      </div>
    </section>
"""

for slug, s in SPORT_PAGES.items():
    href = f"/youth-sports-officials/{slug}/"
    looking = ""
    if s.get("looking"):
        looking = f"""
    <section class="section">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">What we’re looking for</p>
          <h2>{escape(s['looking_title'])}</h2>
        </div>
        <div class="list-block">
          <ul class="plain-list">
            {''.join(f'<li>{escape(i)}</li>' for i in s['looking'])}
          </ul>
        </div>
      </div>
    </section>
"""
    primary_href = s["band_primary"][1]
    page(href, s["title"], s["desc"], href,
f"""    <section class="page-hero">
      <div class="wrap">
        {sport_nav(href)}
        <p class="eyebrow">{escape(s['kicker'])}</p>
        <h1>{escape(s['h1'])}</h1>
        {''.join(f'<p class="lead">{escape(t)}</p>' for t in s['leads'])}
        <p class="lead">Officials are paid $25 to $60 per game, must be at least 14 to work high school games, and pay no fee to join Mile High Officials.</p>
        {sport_hero_actions(s['cta'][0], APPLY_SLUG[slug])}
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap">
        {cards_html(s['highlights'], 'cards cards-3')}
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">{escape(s['why_kicker'])}</p>
          <h2>{escape(s['why_title'])}</h2>
        </div>
        {cards_html(s['why'], 'cards cards-3' if len(s['why']) > 1 else 'cards')}
      </div>
    </section>
{looking}{related_section(slug, bool(looking))}{deep_section(slug, not bool(looking))}{plan_section(slug, bool(looking))}{howto_section(SPORT_LABEL[slug], APPLY_SLUG[slug], alt=(bool(looking) if slug in SPORT_DEEP else not bool(looking)) != (slug in SPORT_PLAN))}{faq_section(href, f"{SPORT_LABEL[slug]} officiating FAQ", alt=((not bool(looking)) if slug in SPORT_DEEP else bool(looking)) != (slug in SPORT_PLAN))}
    <section class="cta-band">
      <div class="wrap">
        <h2>{escape(s['band_title'])}</h2>
        <p>{escape(s['band_text'])}</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/?sport={APPLY_SLUG[slug]}">{'Apply to umpire baseball' if slug == 'youth-baseball' else 'Apply to officiate ' + SPORT_LABEL[slug].lower()}</a>
          <a class="btn btn-secondary" href="tel:7204320354">Call 720-432-0354</a>
        </div>
      </div>
    </section>
""")

page("/contact-us/", "Contact Us",
     "Contact Mile High Officials at 720-432-0354 or admin@milehighofficials.com, or send a message to become an official or request assigning services.",
     "/contact-us/",
"""    <section class="page-hero">
      <div class="wrap">
        <p class="eyebrow">Contact Us</p>
        <h1>Ready to talk about officials?</h1>
        <p class="lead">Whether you want to <a href="/apply/">apply to become a youth sports official</a> or <a href="/hire-officials/">hire sports officials</a> for your league, school, or tournament, Mile High Officials is ready to connect.</p>
        <p class="lead">Email us directly at <a href="mailto:admin@milehighofficials.com">admin@milehighofficials.com</a>.</p>
        <div class="actions">
          <a class="btn btn-primary" href="tel:7204320354">Call 720-432-0354</a>
          <a class="btn btn-secondary" href="mailto:admin@milehighofficials.com?subject=Contact%20Mile%20High%20Officials">Email MHO</a>
        </div>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap contact-grid">
        <form class="form" id="contact-form" """ + 'data-cities="' + escape(json.dumps({c["slug"]: c["name"] for c in CITIES}), quote=True) + '" data-sports="' + escape(json.dumps({APPLY_SLUG[k]: SPORT_LABEL[k] for k in APPLY_SLUG}), quote=True) + '" action=' + """"https://formsubmit.co/715cffcfd4b9afa81b063f18821de910" method="post" novalidate>
          <h2 style="font-size:1.35rem" id="form-title">Send a message</h2>
          <p class="form-status" role="status" aria-live="polite" hidden></p>
          <input type="hidden" name="_subject" value="Website contact from Mile High Officials">
          <input type="hidden" name="topic" value="general">
          <input type="hidden" name="_template" value="table">
          <input type="hidden" name="_captcha" value="false">
          <input type="hidden" name="_next" value="https://www.milehighofficials.com/thank-you/">
          <div class="hp" aria-hidden="true">
            <label for="company">Company</label>
            <input type="text" id="company" name="_honey" tabindex="-1" autocomplete="off">
          </div>
          <div class="field">
            <label for="name">Name</label>
            <input id="name" name="name" type="text" autocomplete="name" required maxlength="120">
          </div>
          <div class="field">
            <label for="email">Email</label>
            <input id="email" name="email" type="email" autocomplete="email" required maxlength="160">
          </div>
          <div class="field">
            <label for="phone">Phone</label>
            <input id="phone" name="phone" type="tel" autocomplete="tel" maxlength="40">
          </div>
          <div class="field">
            <label for="message">Message</label>
            <textarea id="message" name="message" required maxlength="4000" placeholder="Tell us about officiating interest, assigning needs, or a question."></textarea>
          </div>
          <button class="btn btn-primary" type="submit">Send message</button>
          <p class="form-note">We use your information only to respond to you. See our <a href="/privacy-policy/">Privacy Policy</a>.</p>
        </form>

        <aside class="contact-aside">
          <article class="card">
            <div class="card-num">Main phone</div>
            <h3><a href="tel:7204320354">720-432-0354</a></h3>
            <p>Call today to become a youth sports official with MHO.</p>
          </article>
          <article class="card" style="margin-top:1rem">
            <div class="card-num">Location</div>
            <h3>Erie, Colorado</h3>
            <p>Serving youth and amateur sports across the Denver metro area. Call or email us for organization contact details.</p>
          </article>
          <article class="card" style="margin-top:1rem">
            <div class="card-num">Email</div>
            <h3><a href="mailto:admin@milehighofficials.com">admin@milehighofficials.com</a></h3>
            <p>Best for questions about services, officiating opportunities, and general inquiries.</p>
          </article>
        </aside>
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">How we help</p>
          <h2>One contact point. Multiple needs covered.</h2>
          <p>Reach out if you want to become an official, request assigning support, or ask a question about services and availability.</p>
        </div>
        """ + cards_html([
            {"num": "01", "title": "Become an official", "text": "Reach out if you want to step into youth sports officiating and learn more about expectations, opportunities, and next steps."},
            {"num": "02", "title": "Request services", "text": "<a href=\"/contact-us/?topic=assigning#contact-form\">Request officials</a> if your league, tournament, or school needs dependable officials and organized assigning support. See <a href=\"/hire-officials/#plan\">what to include when you hire officials</a>."},
            {"num": "03", "title": "Ask questions", "text": "Use phone or email to ask about scheduling, availability, training, officiating standards, or service needs."},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Best reasons to reach out</p>
          <h2>Fast, clear, and professional communication.</h2>
        </div>
        <div class="list-block">
          <ul class="plain-list">
            <li>You are interested in becoming a youth sports official.</li>
            <li>Your organization needs officials for football, soccer, volleyball, basketball, wrestling, baseball, or flag football.</li>
            <li>You want more information about MHO assigning services.</li>
            <li>You need a dependable contact for officiating support and coordination.</li>
            <li>You want to support MHO’s nonprofit mission with a donation.</li>
            <li>You want to connect with a nonprofit sports officials organization that values consistency and professionalism.</li>
          </ul>
        </div>
      </div>
    </section>

    <section class="cta-band">
      <div class="wrap">
        <h2>Call today or email admin@milehighofficials.com</h2>
        <p>We are ready to talk about becoming an official or assigning support for your program.</p>
        <div class="actions">
          <a class="btn btn-primary" href="tel:7204320354">Call 720-432-0354</a>
          <a class="btn btn-secondary" href="mailto:admin@milehighofficials.com?subject=Contact%20Mile%20High%20Officials">Email MHO</a>
        </div>
      </div>
    </section>
""")


page("/thank-you/", "Thank you",
     "Your message to Mile High Officials has been submitted.",
     "/contact-us/",
"""    <section class="page-hero">
      <div class="wrap">
        <h1>Thank you</h1>
        <p class="lead">Thank you, your form has been submitted. Someone will contact you within 24–48 hours.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/">Back to home</a>
        </div>
      </div>
    </section>
""",
     extra_head='''  <meta name="robots" content="noindex, nofollow">
  <script>
    gtag('event','conversion',{'send_to':'AW-830189329/Mf7lCP6cu7gdEJHe7osD'});
    gtag('event','generate_lead');
  </script>
''')

page("/privacy-policy/", "Privacy Policy",
     "How Mile High Officials Inc collects and uses the information you share through our website contact form, email, phone, and mailed gifts.",
     "/privacy-policy/",
"""    <section class="page-hero">
      <div class="wrap">
        <p class="eyebrow">Privacy Policy</p>
        <h1>Your privacy matters to us.</h1>
        <p class="lead">This policy explains what information Mile High Officials Inc collects through this website and how we use it. Effective November 15, 2026.</p>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap prose">
        <h2>Who we are</h2>
        <p>Mile High Officials Inc is a 501(c)(3) nonprofit organization (EIN 45-5183098) located in Erie, Colorado. We recruit, train, mentor, and assign sports officials for youth and amateur sports in Colorado.</p>

        <h2>Information we collect</h2>
        <p>When you use our contact form, we collect the information you enter: your name, email address, phone number (optional), and message. If you email us, call us, or mail us a check, we receive the information you choose to share, such as your name, contact details, and gift amount.</p>
        <p>When you apply to become an official on our application page, we collect the answers you enter (such as your name, email, phone, city or ZIP code, sports, experience, certifications, references, and training needs) and any résumé you choose to upload.</p>
        <p>This website does not require an account and does not take online payments.</p>

        <h2>How we use your information</h2>
        <p>We use the information you send only to respond to your inquiry, such as answering questions about becoming an official, assigning services, or donations, and to acknowledge gifts we receive.</p>

        <h2>Sharing</h2>
        <p>We never sell, rent, or trade your personal information. Contact form messages and application notifications are delivered to our inbox through FormSubmit, a form delivery service. Applications and résumés are stored securely with Supabase, a database provider, and this website is hosted by Vercel. These providers handle data only to deliver the website and your message. We may disclose information if required by law.</p>

        <h2>Cookies and similar technologies</h2>
        <p>This website saves your light or dark theme choice in your browser’s local storage. Fonts are loaded from Google Fonts, which receives standard request information such as your IP address. Our hosting provider keeps standard server logs. We use Google Analytics and Google Ads to understand how visitors use this site and to measure our advertising. Those services may set cookies or use similar technologies and collect standard usage information, such as pages viewed, how you arrived at the site, and whether you completed a form. You can control cookies through your browser settings.</p>

        <h2>Children</h2>
        <p>This website is intended for adults and is not directed to children under 13. Young people interested in officiating should contact us with a parent or guardian.</p>

        <h2>Your choices</h2>
        <p>You can ask us to update or delete the information you have sent us at any time by emailing <a href="mailto:admin@milehighofficials.com">admin@milehighofficials.com</a>.</p>

        <h2>Contact us</h2>
        <p>Questions about this policy? Email <a href="mailto:admin@milehighofficials.com">admin@milehighofficials.com</a>, or call <a href="tel:7204320354">720-432-0354</a>.</p>

        <h2>Changes to this policy</h2>
        <p>We may update this policy from time to time. The effective date above shows when it was last changed.</p>
      </div>
    </section>
""")

# ----- Official application -----

APPLY_SPORTS = [("basketball", "Basketball"), ("wrestling", "Wrestling"), ("volleyball", "Volleyball"),
                ("football", "Football"), ("flag-football", "Flag Football"), ("soccer", "Soccer"),
                ("baseball", "Baseball")]

def yes_no(name, legend, hint=""):
    h = f'<p class="hint">{hint}</p>' if hint else ""
    return f"""          <fieldset>
            <legend>{legend} <span aria-hidden="true">*</span></legend>
            {h}<div class="choice-row">
              <label class="choice"><input type="radio" name="{name}" value="yes" required> Yes</label>
              <label class="choice"><input type="radio" name="{name}" value="no"> No</label>
            </div>
          </fieldset>"""

def checks(name, options, cls="choice-grid"):
    return f'<div class="{cls}">' + "".join(
        f'\n              <label class="choice"><input type="checkbox" name="{name}" value="{escape(v)}"{(" data-slug=" + chr(34) + slug + chr(34)) if slug else ""}> {escape(l)}</label>'
        for slug, v, l in options) + "\n            </div>"

def ref_block(n):
    req = " *" if n == 1 else " (optional)"
    def f(key, label, typ="text", ac="off", mx=80):
        return f"""              <div class="field">
                <label for="ref{n}_{key}">{label}</label>
                <input id="ref{n}_{key}" name="ref{n}_{key}" type="{typ}" autocomplete="{ac}" maxlength="{mx}">
              </div>"""
    return f"""            <fieldset class="ref-block">
              <legend>Reference {n}{req}</legend>
              <div class="ref-grid">
{f("first", "First name")}
{f("last", "Last name")}
{f("phone", "Phone number", "tel", "off", 40)}
{f("relationship", "Relationship", "text", "off", 80)}
              </div>
            </fieldset>"""

REF_BLOCKS = "\n".join(ref_block(n) for n in (1, 2, 3))

APPLY_FORM = f"""    <section class="page-hero">
      <div class="wrap apply-wrap">
        <p class="eyebrow">Official application</p>
        <h1>Apply to become a sports official with Mile High Officials.</h1>
        <p class="lead">Mile High Officials recruits, trains, and mentors youth sports referees, umpires, and officials across the Denver metro area. This short application takes about three minutes. New officials are welcome, we offer training, and there is no fee to join Mile High Officials as an official.</p>
        <p class="lead">Questions first? Call <a href="tel:{MHO_TEL}">{MHO_PHONE}</a> or email <a href="mailto:admin@milehighofficials.com">admin@milehighofficials.com</a>.</p>
        <p class="lead">Looking for officials for your school, league, or tournament? This application is for people who want to officiate. <a href="/hire-officials/">Hire officials through MHO</a> instead.</p>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap apply-wrap">
        <form class="form apply-form" id="apply-form" action="/api/apply" method="post" enctype="multipart/form-data" novalidate>
          <p class="form-status" role="status" aria-live="polite" hidden></p>
          <div class="hp" aria-hidden="true">
            <label for="company">Company</label>
            <input type="text" id="company" name="_honey" tabindex="-1" autocomplete="off">
          </div>
          <input type="hidden" name="_t" value="">
          <input type="hidden" name="source_sport" value="">

          <h2>About you</h2>
          <div class="field">
            <label for="full_name">Full name *</label>
            <input id="full_name" name="full_name" type="text" autocomplete="name" required maxlength="120">
          </div>
          <div class="field">
            <label for="email">Email *</label>
            <input id="email" name="email" type="email" autocomplete="email" required maxlength="160">
          </div>
          <div class="field">
            <label for="phone">Phone *</label>
            <input id="phone" name="phone" type="tel" autocomplete="tel" required maxlength="40">
          </div>
          <div class="field">
            <label for="city_zip">City or ZIP code *</label>
            <input id="city_zip" name="city_zip" type="text" autocomplete="postal-code" required maxlength="80" placeholder="Your city or ZIP">
          </div>
{yes_no("is_18_plus", "Are you 18 or older?")}
{yes_no("background_check_ok", "Are you OK with passing a background check?")}
{yes_no("reliable_transportation", "Do you have reliable transportation?")}

          <h2>What you want to officiate</h2>
          <fieldset>
            <legend>Sports you are applying for *</legend>
            <p class="hint">Check all that apply.</p>
            {checks("sports", [(slug, l, l) for slug, l in APPLY_SPORTS])}
            <div class="field sub">
              <label for="sport_other">Other sport</label>
              <input id="sport_other" name="sport_other" type="text" maxlength="120">
            </div>
          </fieldset>

          <h2>Experience</h2>
{yes_no("has_experience", "Do you have previous officiating experience?")}
          <div class="field">
            <label for="experience_details">Experience details</label>
            <textarea id="experience_details" name="experience_details" maxlength="3000" placeholder="Sports, levels, and years officiated."></textarea>
          </div>
          <div class="field">
            <label for="certifications">Current certifications (optional)</label>
            <input id="certifications" name="certifications" type="text" maxlength="500" placeholder="For example CHSAA, USSF">
          </div>
          <fieldset>
            <label class="choice"><input type="checkbox" name="wants_training" value="yes" id="wants_training"> I'd like training</label>
          </fieldset>
          <div class="training-box" id="training-box" hidden>
            <fieldset style="margin-bottom:0.8rem">
              <legend>Which sport(s) do you want training in?</legend>
              <p class="hint">Check all that apply. You can train in a sport you don’t officiate yet.</p>
              {checks("training_sports", [(None, l, l) for slug, l in APPLY_SPORTS])}
            </fieldset>
          </div>

          <h2>References and résumé</h2>
{yes_no("has_references", "Do you have references?")}
          <div class="refs" id="refs-box" hidden>
            <p class="hint">Add up to three references. At least one is required.</p>
{REF_BLOCKS}
          </div>
          <div class="field">
            <label for="resume">Résumé (optional)</label>
            <p class="hint">PDF, DOC, or DOCX, up to 4 MB.</p>
            <input id="resume" name="resume" type="file" accept=".pdf,.doc,.docx,application/pdf,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document">
          </div>

          <h2>One last question</h2>
          <div class="field">
            <label for="heard_about">How did you hear about MHO?</label>
            <select id="heard_about" name="heard_about">
              <option value="">Choose one</option>
              <option>Google search</option>
              <option>Social media</option>
              <option>Friend or referral</option>
              <option>School or league</option>
              <option>Other</option>
            </select>
          </div>
          <div class="field" id="heard-other-field" hidden>
            <label for="heard_other">Please tell us where</label>
            <input id="heard_other" name="heard_other" type="text" maxlength="200">
          </div>

          <button class="btn btn-primary" type="submit">Submit application</button>
          <p class="form-note">We use your information only to review your application and contact you about officiating. See our <a href="/privacy-policy/">Privacy Policy</a>.</p>
        </form>
      </div>
    </section>
"""

page("/apply/", "Apply to Become a Sports Official",
     "Apply to become a youth sports referee or umpire in the Denver metro area. Free to join Mile High Officials, $25–$60 per game, training and mentoring.",
     "/apply/", APPLY_FORM,
     extra_head='<script src="/assets/js/apply.js?v=ap4" defer></script>')

page("/apply/thank-you/", "Application received",
     "Your application to Mile High Officials has been received.",
     "/apply/",
"""    <section class="page-hero">
      <div class="wrap">
        <h1>Thank you, your application was received.</h1>
        <p class="lead">Mile High Officials will review your application and contact you within 2–3 business days about next steps and training.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/youth-sports-officials/">Explore youth sports officiating</a>
          <a class="btn btn-secondary" href="/">Back to home</a>
        </div>
      </div>
    </section>
""",
     extra_head='''  <meta name="robots" content="noindex, nofollow">
  <script>
    gtag('event','conversion',{'send_to':'AW-830189329/Mf7lCP6cu7gdEJHe7osD'});
    gtag('event','generate_lead',{'form':'official_application'});
  </script>
''')

# 404

page("/404.html", "Page not found",
     "The page you are looking for is not on the Mile High Officials website.",
     "/",
"""    <section class="page-hero">
      <div class="wrap">
        <p class="eyebrow">404</p>
        <h1>We couldn’t find that page.</h1>
        <p class="lead">The link may be outdated. Head back to the home page or contact us and we’ll help you find the right place.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/">Back to home</a>
          <a class="btn btn-secondary" href="/contact-us/">Contact us</a>
        </div>
      </div>
    </section>
""")

# ----- Batch 2 pages -----
page("/hire-officials/", "Hire Officials",
     "Hire referees and umpires for high school games, youth leagues, and tournaments in the Denver metro area. See what to send and request officials from MHO.",
     "/hire-officials/",
"""    <section class="page-hero">
      <div class="wrap">
        <p class="eyebrow">For leagues, schools, and tournaments</p>
        <h1>Hire officials for high school and youth games in the Denver metro area.</h1>
        <p class="lead">Mile High Officials Inc is a Colorado 501(c)(3) nonprofit that has assigned sports officials since 2008. We provide referees and umpires for youth and amateur leagues, school and high school games, and tournaments across the Denver metro area, backed by organized scheduling, site supervision, and constant communication.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/contact-us/?topic=assigning#contact-form">Request officials</a>
          <a class="btn btn-secondary" href="tel:7204320354">Call 720-432-0354</a>
          <a class="btn btn-secondary" href="mailto:admin@milehighofficials.com?subject=Officials%20request&amp;body=Organization%3A%0D%0ASport%20and%20level%3A%0D%0ADates%20and%20times%3A%0D%0ACity%20and%20number%20of%20fields%2C%20courts%2C%20or%20mats%3A%0D%0AOfficials%20per%20game%3A">Email admin@milehighofficials.com</a>
        </div>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap">
        <div class="section-head">
          <h2>Sports officiating services for your organization.</h2>
        </div>
        """ + cards_html([
            {"num": "250+", "title": "Qualified officials", "text": "A large staff of officials, including many who work high school and collegiate levels."},
            {"num": "24/7", "title": "Arbiter Sports scheduling", "text": "Up-to-date schedules and officials’ assignments are accessible to you any time through Arbiter Sports."},
            {"num": "$3M", "title": "Insurance coverage", "text": "Coverage for contracted officials, staff members, and the groups MHO assigns for."},
            {"num": "On site", "title": "Site supervisors", "text": "Site supervisors are available to address concerns and issues at events."},
        ], "cards") + """
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Sports we assign</p>
          <h2>Officials for every season.</h2>
          <p>Fall: <a href="/youth-sports-officials/youth-football/">football</a>, <a href="/youth-sports-officials/youth-soccer/">soccer</a>, and <a href="/youth-sports-officials/youth-volleyball/">volleyball</a>. Winter: <a href="/youth-sports-officials/youth-basketball/">basketball</a> and <a href="/youth-sports-officials/youth-wrestling/">wrestling</a>. Spring: <a href="/youth-sports-officials/youth-baseball/">baseball</a>, soccer, and <a href="/youth-sports-officials/youth-flag-football/">youth flag football</a>.</p>
        </div>
        <div class="list-block">
          <h3>How we work with you</h3>
          <ul class="plain-list">
            <li>Reliable assigning services built around consistency.</li>
            <li>Constant communication between clients, assignors, and officials.</li>
            <li>Officials are expected to arrive early, know the rules, communicate well, and manage each contest professionally.</li>
            <li>Program and assigning fees support our <a href="/about-us/">501(c)(3) nonprofit mission</a> of recruiting, training, and mentoring new officials, guided by our <a href="/board-of-directors/">Board of Directors</a>.</li>
          </ul>
        </div>
      </div>
    </section>

    <section class="section" id="plan">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Plan your season</p>
          <h2>What to have ready when you hire officials for high school games.</h2>
          <p>Athletic directors, league directors, and tournament organizers get a faster answer when the first message covers the basics below. Send what you have; the rest can follow.</p>
        </div>
        """ + cards_html([
            {"title": "Sport, level, and rules", "text": "List each level separately: varsity, junior varsity, freshman, middle school, or youth age group. Note the rule set and any league changes, such as shorter periods or a running clock."},
            {"title": "Dates, times, and sites", "text": "Include start times, how many fields, courts, or mats run at once, and the time between games. Back-to-back games at one site are easier to cover than single games spread across town."},
            {"title": "Crew size", "text": 'Tell us how many officials you want per game. As a local example, the <a href="https://denverfootballofficials.com/cfoa-mechanics/" rel="noopener">Denver Football Officials Association</a> follows a five-person crew manual and uses crews of four on many sub-varsity games.'},
            {"title": "School or CHSAA requirements", "text": 'For high school contests, tell us about any registration or certification your school or league requires. Each sport in Colorado has its own officials association; see the <a href="/become-a-referee-colorado/#by-sport">list by sport</a>.'},
            {"title": "Game-day contact", "text": "Name the person officials should look for on arrival, plus parking, check-in, and a place to change. Include how weather or schedule changes will be shared."},
            {"title": "Ask early", "text": 'Send dates as soon as they are set. For spring 2027, <a href="https://chsaanow.com/calendar/2027/3" rel="noopener">CHSAA’s calendar</a> lists the first high school baseball and girls soccer practices on March 1 and first contests from March 6.'},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section section-alt" id="tournament-staffing">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Leagues, schools, and tournaments</p>
          <h2>Planning officials for a league season or a tournament.</h2>
          <p>The most useful request shows how many games happen at the same time. Multiply the number of fields, courts, or mats running together by the crew size to estimate the officials needed for that time slot.</p>
        </div>
        <div class="cards cards-3">
        <article class="card"><h3>High school and school games</h3><p>Send a separate list for varsity, junior varsity, freshman, and middle school games if the levels or crews differ. Include any officials registration your school requires, and tell us who contacts MHO if a game is moved. <a href="#plan">See the full high school checklist</a>.</p></article>
        <article class="card"><h3>League seasons</h3><p>Send the full season schedule when it is available, or the weekly pattern first: days, start times, sites, and age groups. Tell us about any local rules or time limits that every official should know.</p></article>
        <article class="card"><h3>Tournaments and one-day events</h3><p>Count the games at each site, including playoff and championship games, and note games that start together. Add a rain or backup plan and the name of one event contact for all officials.</p></article>
      </div>
        <div class="section-head" id="spring-staffing" style="margin-top:2.5rem">
          <h3>Spring 2027: baseball, soccer, and youth flag football.</h3>
          <p>Send your spring dates as soon as fields are set. <a href="https://chsaanow.com/calendar/2027/3" rel="noopener">CHSAA’s calendar</a> lists March 1, 2027 as the first high school baseball and girls soccer practice, with first contests from March 6. Youth leagues may start on different dates.</p>
        </div>
        <div class="cards cards-3">
        <article class="card"><h3 id="baseball-staffing">Baseball umpire staffing</h3><p>Give the number of umpires per game and the number of diamonds in use at once. For high school games, Colorado’s <a href="https://www.chsbua.com/CO_Rules_by_State_Association_Adoption.html" rel="noopener">adopted rules</a> set a two-hour limit for sub-varsity games; if your varsity tournament has time limits, include them in your request. <a href="/youth-sports-officials/youth-baseball/">About MHO baseball umpires</a>.</p></article>
        <article class="card"><h3>Spring soccer referees</h3><p>Separate high school girls games from youth divisions, since high school teams follow CHSAA rules. List each age group, the field locations, and how many referees you want for each match. <a href="/youth-sports-officials/youth-soccer/">About MHO soccer referees</a>.</p></article>
        <article class="card"><h3>Youth flag football officials</h3><p>Share the age groups and your league’s flag football rules, and say whether several fields will run at the same time. MHO assigns officials for youth flag football in the spring. <a href="/youth-sports-officials/youth-flag-football/">About MHO flag football officials</a>.</p></article>
      </div>
        <div class="actions">
          <a class="btn btn-primary" href="/contact-us/?topic=assigning#contact-form">Send your schedule</a>
          <a class="btn btn-secondary" href="tel:7204320354">Call 720-432-0354</a>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Getting started</p>
          <h2>How to request officials.</h2>
        </div>
        <div class="steps">
          <div class="step"><div class="step-num">Step 1</div><h3>Reach out</h3><p>Call 720-432-0354, email admin@milehighofficials.com, or use the <a href="/contact-us/">contact form</a>.</p></div>
          <div class="step"><div class="step-num">Step 2</div><h3>Share your schedule</h3><p>Tell us the sport, level, dates, locations, and number of games or courts.</p></div>
          <div class="step"><div class="step-num">Step 3</div><h3>Get assigned officials</h3><p>MHO assigns officials and keeps the schedule current in Arbiter Sports.</p></div>
        </div>
        <p style="margin-top:1.25rem">Serving the Denver metro area, including """ + city_card_links([c["slug"] for c in CITIES]) + """. See all <a href="/locations/">Denver metro locations</a>.</p>
      </div>
    </section>
""" + faq_section("/hire-officials/", "Questions from leagues and schools", alt=True) + """
    <section class="cta-band">
      <div class="wrap">
        <h2>Need officials for your league, school, or tournament?</h2>
        <p>Talk with Mile High Officials about dependable assigning support in the Denver metro area.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/contact-us/?topic=assigning#contact-form">Request officials</a>
          <a class="btn btn-secondary" href="tel:7204320354">Call 720-432-0354</a>
        </div>
      </div>
    </section>
""")

page("/become-a-referee-colorado/", "How to Become a Referee in Colorado",
     "How to become a referee in Colorado with no experience: join MHO for free, earn $25–$60 per game, and compare high school certification paths by sport.",
     "/youth-sports-officials/",
"""    <section class="page-hero">
      <div class="wrap">
        <p class="eyebrow">Guide</p>
        <h1>How to become a referee or sports official in Colorado.</h1>
        <p class="lead">Youth sports across the country need more officials, and Colorado is no exception. This guide explains how to get started as a referee, umpire, or sports official in the Denver metro area, what to expect, and how Mile High Officials helps new officials get on the field.</p>
        <p class="lead"><strong>Pay:</strong> """ + PAY + """ · <strong>High school games:</strong> age 14+ · <strong>Cost to join:</strong> free. MHO contacts applicants within 2–3 business days.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/">Apply to become an official</a>
          <a class="btn btn-secondary" href="tel:7204320354">Call 720-432-0354</a>
        </div>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap">
        <div class="section-head">
          <h2>The short answer.</h2>
        </div>
        <div class="list-block">
          <ul class="plain-list">
            <li><strong>Pick your sport.</strong> MHO needs officials for basketball and wrestling (winter); football, soccer, and volleyball (fall); and baseball, soccer, and youth flag football (spring).</li>
            <li><strong>Check the age requirement.</strong> You must be at least 14 years old to officiate high school games with MHO.</li>
            <li><strong>Apply.</strong> There is no fee to join Mile High Officials as an official. <a href="/apply/">Apply online</a>.</li>
            <li><strong>Train with mentors.</strong> MHO teaches rules, mechanics, positioning, and game management with guidance from experienced officials.</li>
            <li><strong>Work games.</strong> MHO officials are paid """ + PAY + """ for the games they work across the Denver metro area.</li>
          </ul>
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Certification paths</p>
          <h2>Youth, club, and high school officiating.</h2>
          <p>Different levels of sports in Colorado have different organizations behind them. Knowing which is which makes it easier to plan your path.</p>
        </div>
        """ + cards_html([
            {"title": "Youth and amateur games with MHO", "text": "Apply with Mile High Officials, get trained and mentored, and work youth and amateur games in the Denver metro area. No fee to join."},
            {"title": "High school sports (CHSAA)", "text": "High school sports in Colorado are sanctioned by the Colorado High School Activities Association (CHSAA), which has its own process for registering officials. See <a href=\"https://chsaanow.com\" rel=\"noopener\">chsaanow.com</a>."},
            {"title": "Club soccer", "text": "Colorado Soccer Association offers referee education for soccer. See <a href=\"https://www.coloradosoccer.org/become-a-referee\" rel=\"noopener\">Colorado Soccer’s referee page</a>."},
        ], "cards cards-3") + """
        <div class="list-block" id="by-sport" style="margin-top:1.5rem">
          <h3>High school officials associations in Colorado, by sport</h3>
          <ul class="plain-list">
            <li><strong>Basketball:</strong> certified through IAABO (online course and certification exam); see the <a href="https://chsaanow.com/officials/basketball" rel="noopener">CHSAA basketball officials page</a>. Denver is Area 8. <a href="/become-a-basketball-referee-colorado/">How to become a basketball referee</a>.</li>
            <li><strong>Wrestling:</strong> <a href="https://cwoa.us/becomeofficial.html" rel="noopener">Colorado Wrestling Officials Association (CWOA)</a>: rules test, rules clinic, and two work sessions. <a href="/become-a-wrestling-referee-colorado/">How to become a wrestling referee</a>.</li>
            <li><strong>Football:</strong> <a href="https://cfoaonline.com/" rel="noopener">Colorado Football Officials Association (CFOA)</a>: annual rules and mechanics exams each summer. <a href="/become-a-football-referee-colorado/">How to become a football referee</a>.</li>
            <li><strong>Girls flag football (fall):</strong> <a href="https://www.coflagfbofficials.org/become-an-official.html" rel="noopener">Colorado Flag Football Officials (CFFO)</a>: online training and a rules test. <a href="/become-a-flag-football-referee-colorado/">How to become a flag football referee</a>.</li>
            <li><strong>Soccer:</strong> <a href="https://hsso-colorado.org/" rel="noopener">Colorado High School Soccer Officials (HSSO)</a>; boys play in the fall, girls in the spring. You need a U.S. Soccer registration first. <a href="/become-a-soccer-referee-colorado/">How to become a soccer referee</a>.</li>
            <li><strong>Volleyball:</strong> <a href="https://cvoaref.org/new-official-info/" rel="noopener">Colorado Volleyball Officials Association (CVOA)</a>; girls play in the fall, boys in the spring. <a href="/youth-sports-officials/youth-volleyball/">Volleyball details</a>.</li>
            <li><strong>Baseball:</strong> <a href="https://www.chsbua.com/" rel="noopener">Colorado High School Baseball Umpires Association (CHSBUA)</a>, a spring sport. <a href="/become-a-baseball-umpire-colorado/">How to become a baseball umpire</a>.</li>
          </ul>
          <p>Each association sets its own fees, dates, and requirements, so check its site before you register. To work youth and amateur games with MHO, you only need to <a href="/apply/">apply</a>: it is free, and MHO trains you.</p>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">What it takes</p>
          <h2>Skills that make a great official.</h2>
        </div>
        """ + cards_html([
            {"num": "01", "title": "Know the rules", "text": "Study the rules of your sport and keep learning every season."},
            {"num": "02", "title": "Communicate calmly", "text": "Clear, confident communication with coaches, players, and partners keeps games under control."},
            {"num": "03", "title": "Be reliable", "text": "Arrive early, be prepared, and treat every assignment professionally."},
        ], "cards cards-3") + """
        <p style="margin-top:1.25rem">Explore officiating by sport: """ + ", ".join(sport_link(x) for x in ["youth-basketball", "youth-soccer", "youth-wrestling", "youth-football", "youth-baseball", "youth-volleyball", "youth-flag-football"]) + """.</p>
      </div>
    </section>
""" + howto_section(alt=True) + faq_section("/become-a-referee-colorado/", alt=False) + """
    <section class="cta-band">
      <div class="wrap">
        <h2>Ready to start officiating?</h2>
        <p>Join Mile High Officials. No fee to join, real training, and games across the Denver metro area.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/">Apply now</a>
          <a class="btn btn-secondary" href="/contact-us/">Request more info</a>
        </div>
      </div>
    </section>
""")

PAGE_FAQS["/become-a-baseball-umpire-colorado/"] = [
    ("Do I need a certification to umpire baseball?", 'Not to apply with MHO, and not for Little League, which says it has <a href="https://www.littleleague.org/help-center/what-is-the-criteria-for-becoming-a-certified-little-league-umpire/" rel="noopener">no certification requirement</a> for its volunteer umpires. High school baseball has its own registration through CHSBUA and CHSAA.'),
    ("How old do I have to be to umpire baseball?", "With Mile High Officials, you must be at least 14 to work high school games. Other leagues set their own minimum ages, so ask the league you want to work for."),
    ("How much do baseball umpires get paid?", f"Mile High Officials pays officials {PAY} for the games they work. Other leagues and associations set their own rates."),
    ("When should I sign up for the spring season?", "December and January are a good window. That leaves time to learn the rules and attend training before high school practice opens on March 1, 2027."),
    ("Do I need to have played baseball?", "No. Playing experience helps you read the game, but MHO trains new umpires on rules, positioning, and mechanics, and experience is not required to apply."),
    ("Is umpire school required?", "No. Local training, association meetings, and mentoring are the usual starting point for youth and high school baseball."),
    ("What is changing in high school baseball for 2027?", 'Schools can use an 18-inch first base or a double first base, coaches can send electronic pitch calls to pitchers as well as catchers, and there are new requirements for eye shade and electronic devices. See the <a href="#rules-2027">2027 baseball rules and Colorado checklist</a>.'),
    ("Which umpire association covers Denver and Boulder?", 'For high school baseball, CHSBUA lists separate areas for Denver (Area 1) and Boulder (Area 10). Its <a href="https://www.chsbua.com/Area_Meetings.html" rel="noopener">area meetings page</a> links to each area. For youth and amateur games, <a href="/apply/?sport=baseball">apply to umpire with Mile High Officials</a>.'),
]

page("/become-a-baseball-umpire-colorado/", "How to Become a Baseball Umpire in Colorado",
     "How to become a baseball umpire in Colorado: youth, Little League, and high school paths, 2027 Denver-area umpire classes, costs, gear, and season dates.",
     "/youth-sports-officials/",
"""    <section class="page-hero">
      <div class="wrap">
        <p class="eyebrow">Umpire guide, spring 2027</p>
        <h1>How to become a baseball umpire in Colorado.</h1>
        <p class="lead">You can start umpiring youth baseball without a certification. High school baseball takes a separate registration. This guide covers both, with the dates, costs, and training options for the Denver metro area.</p>
        <p class="lead"><strong>With MHO:</strong> """ + PAY + """ · age 14+ for high school games · free to join.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/?sport=baseball">Apply to umpire baseball</a>
          <a class="btn btn-secondary" href="tel:7204320354">Call 720-432-0354</a>
        </div>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap">
        <div class="section-head">
          <h2>Three ways to start umpiring.</h2>
          <p>Many umpires work more than one of these. Start with the level that fits your experience.</p>
        </div>
        """ + cards_html([
            {"title": "Youth baseball with MHO", "text": 'Apply online, get trained and mentored, and get paid for the games you work. No experience, certification, or joining fee is needed. See <a href="/youth-sports-officials/youth-baseball/">youth baseball umpiring with MHO</a>.'},
            {"title": "Little League", "text": 'Little League expects its umpires to be volunteers and does not issue an official certification. Your local league’s Umpire-in-Chief handles training. <a href="https://www.littleleague.org/help-center/what-is-the-criteria-for-becoming-a-certified-little-league-umpire/" rel="noopener">Read the Little League policy</a>.'},
            {"title": "High school baseball", "text": 'Register with the <a href="https://www.chsbua.com/" rel="noopener">Colorado High School Baseball Umpires Association (CHSBUA)</a> and with CHSAA. New umpires can start with the interest form on the CHSBUA home page.'},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section section-alt" id="high-school">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">High school path</p>
          <h2>How to become a high school baseball umpire.</h2>
          <p>CHSBUA’s Denver area directors describe registration as two parts. The fees below are the ones they published for 2025–26, so confirm the current amounts when you register.</p>
        </div>
        <div class="list-block">
          <ul class="plain-list">
            <li><strong>1. Register with CHSBUA.</strong> The 2025–26 fee was $50, paid online through Arbiter.</li>
            <li><strong>2. Register with CHSAA.</strong> For 2025–26 this covered insurance ($10 a year), Arbiter access ($13.75 per sport), and a background check ($13 every three years).</li>
            <li><strong>3. Attend new umpire training.</strong> CHSBUA’s 2026–27 calendar puts it in January, followed by two-umpire training in February and March.</li>
            <li><strong>4. Pass the test.</strong> The same calendar lists March 1, 2027 as the association test deadline to be eligible for season games.</li>
          </ul>
          <p>Sources: <a href="https://www1.arbitersports.com/front/105775/Site/ASO-News/Area-1" rel="noopener">Denver Area 1 directors’ message</a> and the season dates on <a href="https://www.chsbua.com/" rel="noopener">chsbua.com</a>. MHO does not set these fees or dates.</p>
        </div>
      </div>
    </section>

    <section class="section" id="umpire-classes">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Umpire classes near Denver</p>
          <h2>Baseball umpire training and 2027 dates.</h2>
        </div>
        """ + cards_html([
            {"title": "Training with MHO", "text": 'MHO covers rules, plate and base positioning, strike zone consistency, and communication with coaches. After you apply, we contact you within 2–3 business days about next steps.'},
            {"title": "CHSBUA Denver meetings", "text": 'Area 1 lists 7 PM membership meetings at Englewood High School on January 25, February 22, March 22, and April 26, with virtual meetings on March 8 and April 12. <a href="https://www.chsbua.com/Area_1_Meetings.html" rel="noopener">Check the Area 1 page</a> for changes and new umpire classes.'},
            {"title": "High school season", "text": '<a href="https://chsaanow.com/calendar/2027/3" rel="noopener">CHSAA’s calendar</a> lists the first baseball practice on March 1, 2027 and the first scrimmage or contest on March 6.'},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section section-alt" id="rules-2027">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Before your first 2027 game</p>
          <h2>2027 high school baseball rules changes and Colorado rules.</h2>
          <p>These are high school rules. If you are working a youth game, confirm the rules and any local changes with that league.</p>
        </div>
        <h3 style="margin:0 0 1rem">What changes for the 2027 season</h3>
        <div class="cards cards-3">
        <article class="card"><h3>Two options at first base</h3><p>Starting in 2027, schools can use either an 18-inch first base or a double first base. Look at first base during your pregame check, since both umpires should know which one is in use.</p></article>
        <article class="card"><h3>Electronic pitch calls</h3><p>A coach in the dugout or bench area may use one-way electronic communication to call pitches to the pitcher, the catcher, or both. Previously, only the catcher could receive these communications.</p></article>
        <article class="card"><h3>Other devices on the field</h3><p>Apart from that one-way communication and medical devices, players on the field may not use electronic communication devices, including headphones and devices used to record or stream. Coaches may use a handheld scoring device or other scoring material in the coach’s box.</p></article>
        <article class="card"><h3>Eye shade</h3><p>Eye shade must be a solid stroke, with no words, numbers, logos, or other symbols in it.</p></article>
        <article class="card"><h3>Tiebreakers: NFHS option, not allowed in Colorado</h3><p>NFHS added an optional tiebreaker that starts each half-inning with a runner on second base. Colorado’s adoption for high school baseball lists the suggested tiebreaker as not allowed.</p></article>
        <article class="card"><h3>Bat changes coming in 2028</h3><p>The new bat certification standards take effect in 2028, not this spring. They add another class of permitted non-wood bats, labeled with a permanent certification mark.</p></article>
      </div>
        <div class="list-block" style="margin-top:2rem">
          <h3>Colorado high school baseball: pregame checklist for umpires</h3>
          <ul class="plain-list">
            <li><strong>Check the baseballs.</strong> Varsity games require NOCSAE baseballs. Sub-varsity games may use any NFHS baseball.</li>
            <li><strong>Mark the lineup card.</strong> The plate umpire writes the lineup type in the upper right corner: straight nine, standard DH, or player/DH.</li>
            <li><strong>Confirm time limits.</strong> Sub-varsity games have a two-hour time limit starting when lineups are exchanged. A new inning does not begin after that. For varsity tournaments, ask whether the tournament uses time limits.</li>
            <li><strong>Remember courtesy runners and huddles.</strong> Courtesy runners for the pitcher and catcher are allowed. Teams may huddle outside the dugout before batting, but not before taking the field.</li>
            <li><strong>Know what to do about a late team.</strong> Umpires must wait at least 30 minutes before leaving unless they have confirmed the team will not show. Umpires do not declare a forfeit for a late or absent team; league policy decides that.</li>
            <li><strong>Agree on weather decisions.</strong> The Colorado adoption lists called games as not allowed and sets out when a game stopped by darkness or rain is suspended. Pitch counts are not the umpire’s responsibility to enforce under CHSAA’s policy.</li>
            <li><strong>Check the weather gear.</strong> In high winds, a pitcher may remove his hat without having to tape or wrap it. On exceptionally cold days, players other than the pitcher and batter may wear a jacket.</li>
          </ul>
          <p>Sources: <a href="https://nfhs.org/stories/larger-first-base-option-allowed-in-high-school-baseball" rel="noopener">NFHS news release on 2027 baseball rules (July 8, 2026)</a> and <a href="https://www.chsbua.com/CO_Rules_by_State_Association_Adoption.html" rel="noopener">CHSBUA’s Colorado state adoption rules</a>.</p>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">First games</p>
          <h2>What new umpires should learn first.</h2>
        </div>
        """ + cards_html([
            {"num": "01", "title": "A steady strike zone", "text": "Track the ball all the way to the mitt, pause, then call it. Coaches and players adjust to a zone that stays the same from the first inning to the last."},
            {"num": "02", "title": "Angle before distance", "text": "On the bases, get a clear view of the ball, the bag, and the tag. A good angle from farther away usually beats a blocked view up close."},
            {"num": "03", "title": "Two-umpire coverage", "text": "Most new umpires work with one partner. Before the first pitch, agree on who takes fly balls, who covers third, and how you will signal each other."},
            {"num": "04", "title": "The rules that come up most", "text": "Study the infield fly, force and tag plays, obstruction and interference, balks, and overthrows. Ask for each league’s own rules on pitch counts and time limits."},
            {"num": "05", "title": "Calm conversations", "text": "Listen, answer the question that was asked, and get back to the game. Short, polite answers end most disagreements."},
            {"num": "06", "title": "The right gear", "text": "Plate umpires wear a mask, chest protector, and shin guards. Also bring a plate brush, a ball-strike indicator, and a ball bag. Ask about the required shirt before you buy one."},
        ], "cards cards-3") + """
      </div>
    </section>
""" + howto_section("Baseball", "baseball", alt=True).replace("How to become a baseball official with MHO.", "How to start umpiring with MHO.") + faq_section("/become-a-baseball-umpire-colorado/", "Baseball umpire FAQ", alt=False) + """
    <section class="section section-alt">
      <div class="wrap">
        <p>Interested in another sport? Read <a href="/become-a-referee-colorado/">how to become a referee in Colorado</a>. Find games near you: <a href="/locations/">Denver metro locations</a>. Running a baseball league or tournament? <a href="/hire-officials/">Hire baseball umpires through MHO</a>.</p>
      </div>
    </section>

    <section class="cta-band">
      <div class="wrap">
        <h2>Umpire baseball this spring.</h2>
        <p>Apply now to start training before the 2027 season. It is free to join Mile High Officials.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/?sport=baseball">Apply to umpire baseball</a>
          <a class="btn btn-secondary" href="/contact-us/">Ask a question</a>
        </div>
      </div>
    </section>
""")

# ----- Basketball referee guide (added Dec 25 2026). Sources checked that day: chsaanow.com/officials/basketball, coloradoboard4iaabo.com
# (registration, fees), 2026-27 Board 4 Handbook (exam score, meetings, uniform), area8basketballofficials.org (meeting dates),
# chsaanow.com 2026-27 winter key dates, NFHS rule changes (2023-24 and 2026-27), Golden Transcript (shot clock). Review each fall.
BOARD4_REG = "https://www.coloradoboard4iaabo.com/registration-for-new-officials"
BOARD4_BOOK = "https://chsaa-media.sfo3.cdn.digitaloceanspaces.com/wp-content/uploads/2026/11/19184009/2026-2027-Board-4-Handbook-1.pdf"
PAGE_FAQS["/become-a-basketball-referee-colorado/"] = [
    ("Do I need a license to referee basketball?", f'Not to apply with MHO. We train new basketball referees. High school basketball is different: Colorado certifies those officials through <a href="{BOARD4_REG}" rel="noopener">IAABO Board 4</a>, which includes an online course and a certification exam.'),
    ("How much does basketball referee certification cost in Colorado?", "IAABO Board 4 lists a $115 first-year fee for 2026–27. It also lists $10 for Arbiter access, $7 for insurance, and $10 for a background check every three years. Local areas may add dues. Joining MHO is free."),
    ("Is new-official registration still open?", "Yes. On December 25, 2026, the Board 4 website listed 2026–27 registration for new officials as open. Ask Board 4 whether you would finish in time to work high school games this season."),
    ("How old do you have to be to be a basketball referee?", "With Mile High Officials, you must be at least 14 to work high school games. Ask IAABO Board 4 about its own age rules before you register."),
    ("How much do basketball referees get paid?", f"Mile High Officials pays officials {PAY} for the games they work. Other associations and leagues set their own rates."),
    ("What if I do not pass the IAABO exam?", "The Board 4 handbook says you can retest on the second exam date. If you do not pass either one, you become a trainee member. Trainees need an exception to work varsity games."),
]

page("/become-a-basketball-referee-colorado/", "How to Become a Basketball Referee in Colorado",
     "How to become a basketball referee in Colorado: start in youth games with MHO, IAABO certification steps and cost, 2027 dates, rules, uniform, and pay.",
     "/youth-sports-officials/",
"""    <section class="page-hero">
      <div class="wrap">
        <p class="eyebrow">Basketball referee guide, 2026–27</p>
        <h1>How to become a basketball referee in Colorado.</h1>
        <p class="lead">You can apply to referee basketball with Mile High Officials without a certification. High school basketball needs one, through IAABO Board 4. This guide covers both paths, the cost, and the rules to learn first.</p>
        <p class="lead"><strong>With MHO:</strong> """ + PAY + """ · age 14+ for high school games · free to join.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/?sport=basketball">Apply to referee basketball</a>
          <a class="btn btn-secondary" href="tel:7204320354">Call 720-432-0354</a>
        </div>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap">
        <div class="section-head">
          <h2>Two ways to start refereeing basketball.</h2>
          <p>You can do both. Youth games are a good place to learn before you work a high school crew.</p>
        </div>
        """ + cards_html([
            {"title": "Youth basketball with MHO", "text": 'Apply online, get trained and mentored, and get paid for the games you work. There is no joining fee, and experience is not required. See <a href="/youth-sports-officials/youth-basketball/">basketball officiating with MHO</a>.'},
            {"title": "High school basketball", "text": f'Colorado certifies high school officials through the International Association of Approved Basketball Officials (IAABO). <a href="{BOARD4_REG}" rel="noopener">Colorado IAABO Board 4</a> runs registration for the whole state, and Denver is Area 8. The steps are below.'},
        ], "cards") + """
      </div>
    </section>

    <section class="section section-alt" id="certification">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">High school path</p>
          <h2>How to get certified as a basketball referee.</h2>
          <p>Board 4 listed 2026–27 registration for new officials as open on December 25, 2026.</p>
        </div>
        <div class="list-block">
          <ul class="plain-list">
            <li><strong>1. Register with Board 4.</strong> Fill out the online form, then pay the $115 fee. You are not registered until both are done. The fee covers this season’s state dues, CHSAA registration, and the online courses.</li>
            <li><strong>2. Budget for the extras.</strong> Board 4 lists $10 for Arbiter access, $7 for insurance, and $10 for a background check every three years. Your local area may add dues.</li>
            <li><strong>3. Finish the rules course.</strong> The IAABO University course must be completed within 90 days. A course on working in a crew of two is also included.</li>
            <li><strong>4. Pass the exam.</strong> The handbook asks for 80% or better on the IAABO exam, plus a floor exam run by your area.</li>
            <li><strong>5. Go to your area meetings.</strong> Active members attend at least one a month in December, January, and February. Denver’s Area 8 lists January 11 (in person) and January 31 (virtual), both 6 to 8 PM.</li>
          </ul>
          <p>Sources: <a href=\"""" + BOARD4_REG + """\" rel="noopener">Board 4 registration page</a>, <a href=\"""" + BOARD4_BOOK + """\" rel="noopener">2026–27 Board 4 handbook</a>, and <a href="https://www.area8basketballofficials.org/" rel="noopener">Area 8 basketball officials</a>, checked December 25, 2026. MHO does not set these fees or dates.</p>
        </div>
      </div>
    </section>

    <section class="section" id="season-dates">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Season dates</p>
          <h2>Colorado high school basketball season, 2026–27.</h2>
          <p>These dates come from <a href="https://chsaanow.com/news/2026/11/16/winter-sports-season-2026-27-key-dates" rel="noopener">CHSAA’s winter season guide</a>. Go to a game and watch the referees instead of the ball. You will learn a lot in one night.</p>
        </div>
        """ + cards_html([
            {"title": "Regular season", "text": "Games began November 30, 2026, and resume after the winter break, which runs December 24 to January 1. The regular season ends February 20 for 5A and 6A and February 27 for 1A to 4A."},
            {"title": "Playoffs", "text": "The 5A and 6A first round is February 23 for girls and February 24 for boys. Regionals for 1A to 4A finish by March 6."},
            {"title": "State championships", "text": "All classes, boys and girls, play for state titles March 11 to 13, 2027."},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section section-alt" id="rules">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Rules to learn first</p>
          <h2>High school basketball rules that changed recently.</h2>
          <p>If you played or coached a few years ago, start here. Youth leagues often adjust these rules, so check the league’s sheet before tip-off.</p>
        </div>
        <div class="list-block">
          <ul class="plain-list">
            <li><strong>Shot clock: 35 seconds.</strong> Colorado varsity games use one for the first time in 2026–27, including overtime.</li>
            <li><strong>Bonus: two free throws.</strong> A team reaches the bonus on its opponent’s fifth foul of the quarter. The old one-and-one is gone.</li>
            <li><strong>Team fouls reset every quarter.</strong> They used to carry over through the half.</li>
            <li><strong>Frontcourt throw-ins: four set spots.</strong> After most defensive violations and non-bonus fouls, the ball goes to the nearest 28-foot mark on the sideline or the nearest spot 3 feet outside the lane on the end line.</li>
            <li><strong>Final minute: at least 0.3 seconds comes off.</strong> New for 2026–27. In the last 59.9 seconds of a quarter or overtime, that is the minimum when a throw-in is legally touched inbounds, if the clock shows tenths.</li>
            <li><strong>Clock problems: your silent count matters.</strong> Also new for 2026–27. If the clock did not start or stop properly, an official’s silent count can be used to fix it.</li>
          </ul>
          <p>Sources: <a href="https://www.nfhs.org/articles/free-throw-procedures-and-foul-administration-amended-in-2023-24-high-school-basketball-rules-changes/" rel="noopener">NFHS 2023–24 rule changes</a>, <a href="https://www.boundwisconsin.com/p/nfhs-announces-basketball-rule-changes-for-2026-27" rel="noopener">NFHS 2026–27 rule changes</a>, and <a href="https://www.thegoldentranscript.com/sports/8-rule-changes-coming-to-high-school-sports-in-2026-27/article_ec31d440-bf3d-46c4-b89b-5042fb997a11.html" rel="noopener">Golden Transcript on the shot clock</a>. The current NFHS rules book is the final word.</p>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">First games</p>
          <h2>What new basketball referees should practice.</h2>
        </div>
        """ + cards_html([
            {"num": "01", "title": "Learn lead and trail", "text": "In a crew of two, the lead works the end line and the trail follows the play from behind. You swap jobs every time the ball changes ends."},
            {"num": "02", "title": "Watch your own area", "text": "New referees tend to stare at the ball. When it leaves your area, stay on the players near you. Your partner has the ball."},
            {"num": "03", "title": "Find the space between players", "text": "Move until you can see daylight between the defender and the shooter. A clear angle beats being close."},
            {"num": "04", "title": "Whistle, then signal", "text": "One strong whistle, hand up, then the call. Report the color, number, and foul to the table slowly enough to be written down."},
            {"num": "05", "title": "Talk before you penalize", "text": "A short word like “hands off” or “straight up” prevents many fouls. Answer coaches’ questions briefly, then get back to the game."},
            {"num": "06", "title": "Know the uniform", "text": "Board 4’s standard is a black-and-white striped shirt with black sleeves, black beltless pants, black shoes and socks, and a black whistle and lanyard. Ask MHO what to wear before you buy anything."},
        ], "cards cards-3") + """
      </div>
    </section>
""" + howto_section("Basketball", "basketball", alt=True).replace("How to become a basketball official with MHO.", "How to start refereeing basketball with MHO.") + faq_section("/become-a-basketball-referee-colorado/", "Basketball referee FAQ", alt=False) + """
    <section class="section section-alt">
      <div class="wrap">
        <p>Interested in another sport? Read <a href="/become-a-referee-colorado/">how to become a referee in Colorado</a>, <a href="/become-a-wrestling-referee-colorado/">how to become a wrestling referee</a>, or <a href="/become-a-baseball-umpire-colorado/">how to become a baseball umpire</a>. Find games near you: <a href="/locations/">Denver metro locations</a>. Running a league or tournament? <a href="/hire-officials/">Hire basketball referees through MHO</a>.</p>
      </div>
    </section>

    <section class="cta-band">
      <div class="wrap">
        <h2>Referee basketball with MHO.</h2>
        <p>Apply online and we will contact you within 2–3 business days. It is free to join Mile High Officials.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/?sport=basketball">Apply to referee basketball</a>
          <a class="btn btn-secondary" href="/contact-us/">Ask a question</a>
        </div>
      </div>
    </section>
""")

# ----- Soccer referee guide (Dec 26, 2026) -----
# Sources: hsso-colorado.org (dates, dues, new-member form, no regular-season overtime), chsaanow.com/calendar/2027/3,
# coloradosoccer.org/become-a-referee, CSA Mountain Region League rules 2026-27, NFHS comments on the 2026-27 rules, footballrules.com (IFAB).
HSSO = "https://hsso-colorado.org/"
HSSO_FORM = "https://img1.wsimg.com/blobby/go/04d3957c-35c5-46fb-8389-d94e1bcd6222/downloads/584936b7-2431-46d6-b91a-80d1cf9c6678/2026-2027%20HSSO%20New%20Officials%20Registration.pdf"
CSA_REF = "https://www.coloradosoccer.org/become-a-referee"
CSA_MRL = "https://www.coloradosoccer.org/s/Mountain-Region-League-26-27.pdf"
PAGE_FAQS["/become-a-soccer-referee-colorado/"] = [
    ("Do I need a license to referee soccer in Colorado?", f'Not to apply with MHO. We train new soccer referees. Leagues that play under U.S. Soccer use licensed referees, and <a href="{CSA_REF}" rel="noopener">Colorado Soccer Association</a> runs those courses. High school soccer asks for a current U.S. Soccer registration too.'),
    ("How much does it cost to become a high school soccer referee?", "For 2026–27, Colorado High School Soccer Officials lists $60 for membership and $36.75 for CHSAA registration, which covers the sport fee, insurance, and a background check. That is $96.75, plus the cost of your U.S. Soccer license. Joining MHO is free."),
    ("How old do you have to be to referee soccer?", "With Mile High Officials, you must be at least 14 to work high school games. Ask Colorado Soccer Association about its own minimum age before you sign up for a course."),
    ("Can a first-year referee work high school soccer?", "Yes, at the junior varsity level. The new-member form says officials with less than one year of U.S. Soccer experience are eligible for JV games."),
    ("How much do soccer referees get paid?", f"Mile High Officials pays officials {PAY} for the games they work. Other associations and leagues set their own rates."),
    ("When is soccer season in Colorado?", "MHO needs soccer referees in both the fall and spring. In high school, boys play in the fall and girls play in the spring. The first girls games of 2027 can be played on March 6."),
]

page("/become-a-soccer-referee-colorado/", "How to Become a Soccer Referee in Colorado",
     "How to become a soccer referee in Colorado: start with MHO, the U.S. Soccer license, high school steps and cost, 2027 dates, rules by age group, and pay.",
     "/youth-sports-officials/",
"""    <section class="page-hero">
      <div class="wrap">
        <p class="eyebrow">Soccer referee guide, spring 2027</p>
        <h1>How to become a soccer referee in Colorado.</h1>
        <p class="lead">You can apply to referee soccer with Mile High Officials without a license. Some leagues need a U.S. Soccer license, and high school soccer needs that plus its own registration. This guide covers all three, the cost, and the rules to learn first.</p>
        <p class="lead"><strong>With MHO:</strong> """ + PAY + """ · age 14+ for high school games · free to join.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/?sport=soccer">Apply to referee soccer</a>
          <a class="btn btn-secondary" href="tel:7204320354">Call 720-432-0354</a>
        </div>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap">
        <div class="section-head">
          <h2>Three ways to referee soccer.</h2>
          <p>Many referees do more than one. Each step below builds on the one before it.</p>
        </div>
        """ + cards_html([
            {"title": "Youth soccer with MHO", "text": 'Apply online, get trained and mentored, and get paid for the games you work. There is no joining fee, and experience is not required. See <a href="/youth-sports-officials/youth-soccer/">soccer officiating with MHO</a>.'},
            {"title": "U.S. Soccer license", "text": f'Leagues that play under U.S. Soccer use licensed referees. <a href="{CSA_REF}" rel="noopener">Colorado Soccer Association</a> runs the courses. On December 26, 2026, its site said 2026–27 classes were open. Check the current fee when you sign up.'},
            {"title": "High school soccer", "text": f'Join <a href="{HSSO}" rel="noopener">Colorado High School Soccer Officials (HSSO)</a> and register with CHSAA. You need a current U.S. Soccer registration first. The steps are below.'},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section section-alt" id="high-school">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">High school path</p>
          <h2>How to become a high school soccer referee.</h2>
          <p>Start in January if you want to work the spring girls season. The license comes first, and the paperwork takes a few steps.</p>
        </div>
        <div class="list-block">
          <ul class="plain-list">
            <li><strong>1. Get your U.S. Soccer license.</strong> HSSO’s form says you must be a registered U.S. Soccer referee before you can join.</li>
            <li><strong>2. Send in the new officials form.</strong> Fill it out and email it to HSSO at the address on the form. HSSO reviews it, then sends you the registration links.</li>
            <li><strong>3. Pay through ArbiterSports.</strong> HSSO membership is $60. CHSAA registration is $36.75: $13.75 for the sport, $10 for insurance, and $13 for a background check.</li>
            <li><strong>4. Pass the rules test.</strong> You take the NFHS soccer rules test and agree to a code of ethics before you work a game. A printed rules book comes with your membership.</li>
            <li><strong>5. Start with junior varsity.</strong> Referees with less than one year of U.S. Soccer experience are eligible for JV games.</li>
          </ul>
          <p>Sources: <a href=\"""" + HSSO + """\" rel="noopener">HSSO</a> and its <a href=\"""" + HSSO_FORM + """\" rel="noopener">2026–27 new officials form</a>, checked December 26, 2026. MHO does not set these fees or rules.</p>
        </div>
      </div>
    </section>

    <section class="section" id="season-dates">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Season dates</p>
          <h2>Colorado high school soccer dates, spring 2027.</h2>
          <p>Girls play in the spring and boys play in the fall. These dates come from <a href="https://chsaanow.com/calendar/2027/3" rel="noopener">CHSAA’s calendar</a> and <a href=\"""" + HSSO + """\" rel="noopener">HSSO</a>.</p>
        </div>
        """ + cards_html([
            {"title": "March: first games", "text": "Girls teams start practice March 1. The first games can be played March 6, 2027."},
            {"title": "May: playoffs", "text": "The regular season ends May 15, and the playoffs begin May 18."},
            {"title": "June: state finals", "text": "The girls state finals are June 1 and 2, 2027."},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section section-alt" id="age-groups">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Youth rules by age</p>
          <h2>How youth soccer changes by age group.</h2>
          <p>Younger players use smaller fields, fewer players, and shorter halves. These numbers are from Colorado Soccer Association’s 2026–27 Mountain Region League rules. Your league may differ, so read its rules before kickoff.</p>
        </div>
        <div class="list-block">
          <ul class="plain-list">
            <li><strong>U9 and U10:</strong> 7 players a side, size 4 ball, two 25-minute halves.</li>
            <li><strong>U11 and U12:</strong> 9 a side, size 4 ball, two 30-minute halves.</li>
            <li><strong>U13 and U14:</strong> 11 a side, size 5 ball, two 35-minute halves.</li>
            <li><strong>U15 to U19:</strong> 11 a side, size 5 ball, two 40-minute halves.</li>
          </ul>
          <h3 style="margin-top:1.5rem">Extra rules for U9 and U10</h3>
          <ul class="plain-list">
            <li><strong>Build out line.</strong> On goal kicks, and when the goalkeeper has the ball, opponents drop behind this line until the ball is in play.</li>
            <li><strong>Offside starts later.</strong> There is no offside between the halfway line and the build out line.</li>
            <li><strong>No heading.</strong> A deliberate header is an indirect free kick for the other team.</li>
            <li><strong>No punts.</strong> If the goalkeeper punts or drop-kicks the ball, the other team gets an indirect free kick.</li>
          </ul>
          <p>Source: <a href=\"""" + CSA_MRL + """\" rel="noopener">Mountain Region League rules, 2026–27 (PDF)</a>.</p>
        </div>
      </div>
    </section>

    <section class="section" id="rules">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">New for 2026–27</p>
          <h2>Soccer rule changes to know this season.</h2>
          <p>Youth leagues and high schools use different rule books. Check which one applies before each game.</p>
        </div>
        """ + cards_html([
            {"title": "Goalkeepers get eight seconds", "text": "This is now the limit in both rule books. Holding the ball longer gives the other team a corner kick."},
            {"title": "Five-second countdown", "text": "Under the Laws of the Game, the referee can count down a slow throw-in or goal kick. Too slow on a throw-in, and the other team takes it. Too slow on a goal kick, and it becomes a corner kick."},
            {"title": "Ten seconds to leave the field", "text": "Also in the Laws of the Game: a player being replaced has ten seconds to come off. If not, the substitute waits until the first stoppage after one minute of play."},
            {"title": "High school: verbal fouls", "text": "A verbal offense can now be called as a foul, with an indirect free kick. Serious cases can still be misconduct."},
            {"title": "High school: penalty kicks", "text": "A goalkeeper who moves early gets a warning the first time. Players who enter the area early are only penalized if it clearly affects the kick."},
            {"title": "High school: no regular-season overtime", "text": "Regular-season games in Colorado can end in a tie. CHSAA uses overtime only in the postseason."},
        ], "cards cards-3") + """
        <p style="margin-top:1.5rem">Sources: <a href="https://nfhs.org/resources/sports/soccer-comments-on-the-rules-2026-27" rel="noopener">NFHS comments on the 2026–27 rules</a>, <a href="https://www.footballrules.com/changes/summary/" rel="noopener">IFAB’s summary of the 2026/27 changes</a>, and <a href=\"""" + HSSO + """\" rel="noopener">HSSO</a>. The current rule books are the final word.</p>
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">First games</p>
          <h2>What new soccer referees should practice.</h2>
        </div>
        """ + cards_html([
            {"num": "01", "title": "Run the diagonal", "text": "Move corner to corner so play stays between you and your assistant referee. You will see more fouls and run less."},
            {"num": "02", "title": "Hold the offside line", "text": "As an assistant referee, stay level with the second-to-last defender or the ball, whichever is closer to the goal line."},
            {"num": "03", "title": "Wait a beat on offside", "text": "Standing in an offside position is not a foul. Keep the flag down until that player gets involved in the play."},
            {"num": "04", "title": "Point, then talk", "text": "Blow the whistle, show the direction with your arm, and let the players restart. Most fouls need no speech."},
            {"num": "05", "title": "Use advantage", "text": "If the fouled team is better off playing on, let it. Say it out loud so players know you saw the foul."},
            {"num": "06", "title": "Pack your bag early", "text": "Bring two whistles, a watch, cards, a pen, and a coin. Ask MHO what to wear before you buy a uniform."},
        ], "cards cards-3") + """
      </div>
    </section>
""" + howto_section("Soccer", "soccer").replace("How to become a soccer official with MHO.", "How to start refereeing soccer with MHO.") + faq_section("/become-a-soccer-referee-colorado/", "Soccer referee FAQ", alt=True) + """
    <section class="section">
      <div class="wrap">
        <p>Interested in another sport? Read <a href="/become-a-referee-colorado/">how to become a referee in Colorado</a>, <a href="/become-a-baseball-umpire-colorado/">how to become a baseball umpire</a>, or <a href="/become-a-basketball-referee-colorado/">how to become a basketball referee</a>. Find games near you: <a href="/locations/">Denver metro locations</a>. Running a league or tournament? <a href="/hire-officials/">Hire soccer referees through MHO</a>.</p>
      </div>
    </section>

    <section class="cta-band">
      <div class="wrap">
        <h2>Referee soccer with MHO this spring.</h2>
        <p>Apply online and we will contact you within 2–3 business days. It is free to join Mile High Officials.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/?sport=soccer">Apply to referee soccer</a>
          <a class="btn btn-secondary" href="/contact-us/">Ask a question</a>
        </div>
      </div>
    </section>
""")


# ----- Flag football referee guide (Dec 27, 2026) -----
# Sources: coflagfbofficials.org become-an-official and 2026-season pages, chsaanow.com/calendar/sport/2027-28,
# NFHS 2026-27 flag football rules changes PDF (final, May 2026). First-games tips are general officiating practice.
CFFO = "https://www.coflagfbofficials.org/become-an-official.html"
CFFO_SEASON = "https://www.coflagfbofficials.org/2026-season.html"
CHSAA_2728 = "https://chsaanow.com/calendar/sport/2027-28"
NFHS_FLAG = "https://assets.nfhs.org/storyblok/f/1022696/x/64ff08dcfa/2026-27-nfhs-flag-football-rules-changes-final-may-2026.pdf"
PAGE_FAQS["/become-a-flag-football-referee-colorado/"] = [
    ("Do I need experience to referee flag football?", "No. MHO trains new flag football officials, and CFFO says no previous officiating experience is necessary for high school girls flag football."),
    ("When is flag football season in Colorado?", "Youth flag football is a spring sport for Mile High Officials. High school girls flag football is played in the fall. In 2027, CHSAA lists August 9 as the first practice and August 14 as the first contest."),
    ("How do I become a high school flag football official in Colorado?", f'Start with the interest form on the <a href="{CFFO}" rel="noopener">Colorado Flag Football Officials (CFFO)</a> site. CFFO says registration usually opens around April. You then register with CFFO and CHSAA, complete online training, and pass a rules test.'),
    ("How much does it cost to become a high school flag football official?", "For the 2026 season, CFFO listed dues of $100 if paid by May 31 and $110 after that. CHSAA registration added $13.75, a $10 sport fee, and a $13 background check, which is renewed every three years. Check CFFO for the 2027 amounts. Joining MHO is free."),
    ("How old do you have to be to referee flag football?", "With Mile High Officials, you must be at least 14 to work high school games."),
    ("How much do flag football referees get paid?", f"Mile High Officials pays officials {PAY} for the games they work. CFFO and other leagues set their own rates."),
]

page("/become-a-flag-football-referee-colorado/", "How to Become a Flag Football Referee in Colorado",
     "How to become a flag football referee in Colorado: spring youth games with MHO, high school girls steps through CFFO, 2027 dates, NFHS rules, and pay.",
     "/youth-sports-officials/",
"""    <section class="page-hero">
      <div class="wrap">
        <p class="eyebrow">Flag football referee guide, spring 2027</p>
        <h1>How to become a flag football referee in Colorado.</h1>
        <p class="lead">Youth flag football is a spring sport with Mile High Officials, and you can apply without experience. High school girls flag football is a fall sport with its own registration. This guide covers both, the 2027 dates, and the rules to learn first.</p>
        <p class="lead"><strong>With MHO:</strong> """ + PAY + """ · age 14+ for high school games · free to join.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/?sport=flag-football">Apply to referee flag football</a>
          <a class="btn btn-secondary" href="tel:7204320354">Call 720-432-0354</a>
        </div>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap">
        <div class="section-head">
          <h2>Two seasons of flag football in Colorado.</h2>
          <p>Spring youth games and fall high school games are run by different groups, so you can work both.</p>
        </div>
        """ + cards_html([
            {"title": "Spring youth games with MHO", "text": 'Apply online, get trained and mentored, and get paid for the games you work. There is no joining fee, and experience is not required. See <a href="/youth-sports-officials/youth-flag-football/">flag football officiating with MHO</a>.'},
            {"title": "Fall high school girls games", "text": f'CHSAA sanctioned girls flag football in 2024. <a href="{CFFO}" rel="noopener">Colorado Flag Football Officials (CFFO)</a> provides the officials for CHSAA games. The steps are below.'},
            {"title": "Then tackle football", "text": 'Flag football builds the field awareness and signals many officials use in <a href="/youth-sports-officials/youth-football/">youth football</a>, a fall sport for MHO. See <a href="/become-a-football-referee-colorado/">how to become a football referee</a>.'},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section section-alt" id="high-school">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">High school path</p>
          <h2>How to become a high school flag football official.</h2>
          <p>CFFO says registration usually opens around April, and training runs from June to August. Here is the order it lists.</p>
        </div>
        <div class="list-block">
          <ul class="plain-list">
            <li><strong>1. Fill out the interest form.</strong> It asks for your contact information, the area where you can work, and any past experience. CFFO follows up when registration opens.</li>
            <li><strong>2. Register with CFFO and CHSAA.</strong> Both are yearly. For 2026, CFFO dues were $100 through May 31 and $110 after that. CHSAA registration was $13.75, plus $10 for the sport and $13 for a background check, which is renewed every three years. Check the 2027 amounts when you register.</li>
            <li><strong>3. Get your gear.</strong> CFFO lists what you need before your first game and offers discounted starter kits. You can buy gear while you train.</li>
            <li><strong>4. Train and pass the rules test.</strong> Training is online through RefReps. You must pass a rules test before you work a CHSAA game.</li>
            <li><strong>5. Enter your availability in Arbiter.</strong> Assignors use it to schedule you, and game pay comes through Arbiter.</li>
            <li><strong>6. Accept assignments.</strong> You accept or decline each game in Arbiter. CFFO asks officials to arrive at least 30 minutes before game time.</li>
          </ul>
          <p>CFFO assigns crews of three or four officials, and officials learn every position: referee, line judge, back judge, and field judge. Sources: <a href=\"""" + CFFO + """\" rel="noopener">CFFO, become an official</a> and the <a href=\"""" + CFFO_SEASON + """\" rel="noopener">CFFO 2026 season page</a>, checked December 27, 2026. MHO does not set these fees or rules.</p>
        </div>
      </div>
    </section>

    <section class="section" id="season-dates">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Season dates</p>
          <h2>Colorado high school girls flag football dates, fall 2027.</h2>
          <p>These dates come from <a href=\"""" + CHSAA_2728 + """\" rel="noopener">CHSAA’s 2027–28 sport calendar</a>. Youth flag football with MHO is in the spring.</p>
        </div>
        """ + cards_html([
            {"title": "August: first games", "text": "Teams start practice August 9. The first scrimmage and the first contest can be played August 14, 2027."},
            {"title": "October: playoffs", "text": "The regular season ends October 9, and the postseason begins October 12."},
            {"title": "October: championships", "text": "The championships are October 23, 2027. Teams may play up to 15 contests."},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section section-alt" id="rules">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Rules</p>
          <h2>Flag football rules to know.</h2>
          <p>CFFO says Colorado high school girls flag football uses the NFHS rules, plus some rules Colorado adds. Youth leagues often use a different rule book, such as NFL FLAG, so read your league’s rules before the game.</p>
        </div>
        """ + cards_html([
            {"title": "Seven players start", "text": "New for 2026–27: every team must start the game with seven players."},
            {"title": "Three timeouts per half", "text": "Each team now gets three charged timeouts per half, up from two."},
            {"title": "A trailing team can keep the ball", "text": "After it scores, a team that is behind may choose to keep possession instead of giving the ball up."},
            {"title": "After a safety", "text": "The team whose goal line was involved now puts the ball in play with a scrimmage kick from its own 20-yard line."},
            {"title": "Hurdling is defined", "text": "Hurdling was already a foul. The 2026–27 book adds a written definition of it."},
            {"title": "The ball in a player’s hands", "text": "The rules now spell out what no player may do to a ball that another player is holding."},
        ], "cards cards-3") + """
        <p style="margin-top:1.5rem">The 2026–27 points of emphasis are screen blocking, flag belts and flag pulls, and kicking. A state association may also allow instant replay, but only in its state postseason games. Source: <a href=\"""" + NFHS_FLAG + """\" rel="noopener">NFHS 2026–27 flag football rules changes (PDF)</a>. The current rule book is the final word.</p>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">First games</p>
          <h2>What new flag football referees should practice.</h2>
        </div>
        """ + cards_html([
            {"num": "01", "title": "Watch the flag, not the ball", "text": "The play ends when the flag comes off. Keep your eyes on the belt and the defender’s hands at the pull."},
            {"num": "02", "title": "Know the snap count", "text": "Count the players before each snap so you notice a team that lines up short or with too many."},
            {"num": "03", "title": "Check the flags after a score", "text": "After a touchdown, be ready to check the scorer’s flag before the next play."},
            {"num": "04", "title": "Signal, then explain", "text": "Give a clear signal for the spot and the foul, and keep explanations short."},
            {"num": "05", "title": "Talk with your crew", "text": "Agree before kickoff on who covers the line, the deep routes, and the sideline."},
            {"num": "06", "title": "Ask before you buy", "text": "Bring a whistle and a way to keep time. Ask MHO what to wear before you buy a uniform."},
        ], "cards cards-3") + """
      </div>
    </section>
""" + howto_section("Flag football", "flag-football").replace("How to become a flag football official with MHO.", "How to start refereeing flag football with MHO.") + faq_section("/become-a-flag-football-referee-colorado/", "Flag football referee FAQ", alt=True) + """
    <section class="section">
      <div class="wrap">
        <p>Interested in another sport? Read <a href="/become-a-referee-colorado/">how to become a referee in Colorado</a>, <a href="/become-a-soccer-referee-colorado/">how to become a soccer referee</a>, or <a href="/become-a-baseball-umpire-colorado/">how to become a baseball umpire</a>. Find games near you: <a href="/locations/">Denver metro locations</a>. Running a league or tournament? <a href="/hire-officials/">Hire flag football officials through MHO</a>.</p>
      </div>
    </section>

    <section class="cta-band">
      <div class="wrap">
        <h2>Referee flag football with MHO this spring.</h2>
        <p>Apply online and we will contact you within 2–3 business days. It is free to join Mile High Officials.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/?sport=flag-football">Apply to referee flag football</a>
          <a class="btn btn-secondary" href="/contact-us/">Ask a question</a>
        </div>
      </div>
    </section>
""")


PAGE_FAQS["/become-a-wrestling-referee-colorado/"] = [
    ("Do I need a certification to referee wrestling?", 'Not to apply with MHO. We train new wrestling officials. CHSAA-sanctioned high school events are different: you must be fully registered with the <a href="https://cwoa.us/becomeofficial.html" rel="noopener">Colorado Wrestling Officials Association (CWOA)</a>, which includes a rules test, a rules clinic, and two work sessions.'),
    ("Can I still register for high school wrestling this season?", "Not as a new CWOA official. As of December 24, 2026, the CWOA site says registration is closed for the 2026–27 season and reopens in April 2027. You can apply with MHO at any time."),
    ("How old do I have to be to referee wrestling?", "With Mile High Officials, you must be at least 14 to work high school games. Ask CWOA or USA Wrestling about their own age rules before you register with them."),
    ("How much do wrestling referees get paid?", f"Mile High Officials pays officials {PAY} for the games they work. Other associations and events set their own rates."),
    ("Do I need to have wrestled?", "No. Wrestling experience helps you see positions early, but it is not required to apply. MHO trains new officials on rules, positioning, and match control."),
    ("Is high school wrestling the same as freestyle?", "No. High school wrestling uses NFHS rules, often called folkstyle. Freestyle and Greco-Roman have different scoring and are run under USA Wrestling, which has its own officials’ membership."),
]

page("/become-a-wrestling-referee-colorado/", "How to Become a Wrestling Referee in Colorado",
     "How to become a wrestling referee in Colorado: the youth path with MHO, high school registration steps, 2027 dates, scoring basics, uniform, and pay.",
     "/youth-sports-officials/",
"""    <section class="page-hero">
      <div class="wrap">
        <p class="eyebrow">Wrestling referee guide, 2026–27</p>
        <h1>How to become a wrestling referee in Colorado.</h1>
        <p class="lead">You can apply to officiate wrestling with Mile High Officials without a certification. CHSAA high school wrestling takes a separate registration, which reopens in April 2027. This guide covers both, plus the scoring and gear to learn first.</p>
        <p class="lead"><strong>With MHO:</strong> """ + PAY + """ · age 14+ for high school games · free to join.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/?sport=wrestling">Apply to referee wrestling</a>
          <a class="btn btn-secondary" href="tel:7204320354">Call 720-432-0354</a>
        </div>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap">
        <div class="section-head">
          <h2>Three ways to start officiating wrestling.</h2>
          <p>The rules and the sign-up steps depend on who runs the event.</p>
        </div>
        """ + cards_html([
            {"title": "Youth wrestling with MHO", "text": 'Apply online, get trained and mentored, and get paid for the games you work. There is no joining fee, and experience is not required. See <a href="/youth-sports-officials/youth-wrestling/">wrestling officiating with MHO</a>.'},
            {"title": "High school wrestling", "text": 'Register with the <a href="https://cwoa.us/becomeofficial.html" rel="noopener">Colorado Wrestling Officials Association (CWOA)</a> to work CHSAA-sanctioned duals and tournaments. The steps are below.'},
            {"title": "USA Wrestling events", "text": 'Officials sign up for a USA Wrestling leader membership and mark that they are an official. A background check and SafeSport training are required. <a href="https://www.uswoa.com/page/show/9160405-info-on-membership-and-tournament-sign-up" rel="noopener">Read the sign-up steps</a>.'},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section section-alt" id="high-school">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">High school path</p>
          <h2>How to become a high school wrestling referee.</h2>
          <p>New-official registration for 2026–27 is closed. CWOA says it reopens in April 2027, so spring is the time to sign up for next winter.</p>
        </div>
        <div class="list-block">
          <ul class="plain-list">
            <li><strong>1. Register with CWOA.</strong> The site lists first-time registration at $95 plus a card fee.</li>
            <li><strong>2. Pass the rules test.</strong> It covers NFHS wrestling rules. The CWOA manual sets the passing score at 75%.</li>
            <li><strong>3. Attend a rules clinic.</strong> The manual says paid members receive the rules book and points of emphasis there.</li>
            <li><strong>4. Complete Work Session 1 and Work Session 2.</strong> You need both, plus the test and clinic, before you can work CHSAA-sanctioned events.</li>
          </ul>
          <p>Sources: <a href="https://cwoa.us/becomeofficial.html" rel="noopener">CWOA registration page</a> and <a href="https://cwoa.us/documents/Manual.pdf" rel="noopener">CWOA officials’ manual</a>, checked December 24, 2026. MHO does not set these fees or dates.</p>
        </div>
      </div>
    </section>

    <section class="section" id="season-dates">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Season dates</p>
          <h2>Colorado high school wrestling season, 2026–27.</h2>
          <p>These dates come from the <a href="https://chsaanow.com/calendar/sport/2026-27" rel="noopener">CHSAA winter sport calendar</a>. Watching a dual or tournament in person is a good way to study how referees move.</p>
        </div>
        """ + cards_html([
            {"title": "Regular season", "text": "Contests began November 30, 2026, and the regular season ends February 6, 2027. No competition is allowed during the winter break, December 24 to January 1."},
            {"title": "Regionals", "text": "Regional tournaments are February 12 and 13, 2027."},
            {"title": "State championships", "text": "The dual team championships are listed for February 6, 2027, and the individual championships for February 18 to 20, 2027."},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section section-alt" id="scoring">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Rules to learn first</p>
          <h2>High school wrestling scoring basics.</h2>
          <p>These are NFHS high school rules. Takedown and near-fall points changed in 2024–25, so older charts are out of date. Youth events can use their own rules, so check before you work one.</p>
        </div>
        <div class="list-block">
          <ul class="plain-list">
            <li><strong>Takedown: 3 points.</strong> A wrestler gains control from the neutral position.</li>
            <li><strong>Escape: 1 point.</strong> The bottom wrestler gets back to neutral.</li>
            <li><strong>Reversal: 2 points.</strong> The bottom wrestler gains control.</li>
            <li><strong>Near fall: 2, 3, or 4 points.</strong> The points match the seconds held. It is 5 if the defender is injured or bleeds after a 4-point near fall is earned.</li>
            <li><strong>Technical fall: a 15-point lead.</strong> If the lead comes from a move straight into near-fall position, the match continues until that position ends.</li>
            <li><strong>Inbounds: one point of contact.</strong> Wrestling continues while either wrestler has one point of contact inside or on the boundary line.</li>
          </ul>
          <p>Sources: <a href="https://www.themat.com/news/2024/april/26/nfhs-rules-inbounds-rule-3-pt-takedown-and-near-falls-changed-in-high-school-wrestling" rel="noopener">NFHS rule changes published by USA Wrestling</a> and this <a href="https://www.fullcirclewrestling.net/nfhs-wrestling-scoring-basics/" rel="noopener">2026–27 scoring summary</a>. The current NFHS rules book is the final word.</p>
        </div>
        <div class="section-head" style="margin-top:2rem" id="rules-2026-27">
          <h2>High school wrestling rule changes for 2026–27.</h2>
          <p>These NFHS changes apply this season. Youth tournaments may use different rules.</p>
        </div>
        <div class="list-block">
          <ul class="plain-list">
            <li><strong>Bleeding and recovery time.</strong> Bleeding is now included in Rule 5-28-3. A wrestler who is injured or bleeding because of an illegal hold or maneuver, unnecessary roughness, unsportsmanlike conduct, or an opponent’s false start in the neutral position gets two minutes of recovery time.</li>
            <li><strong>Stopping at the edge of the mat.</strong> When wrestling stops because the wrestlers went out of bounds in the neutral position, the referee announces whether one wrestler stalled, and how, or that wrestling action was taking place.</li>
            <li><strong>Five-second count.</strong> NFHS added guidance for referees to signal and vocalize a five-second count.</li>
            <li><strong>Girls’ minimum body fat.</strong> The minimum for female wrestlers rose from 12% to 19%. Teams may also weigh in together if that is more practical.</li>
            <li><strong>Byes.</strong> A bye is not a match. It does not count toward the limit of six matches per day or ten over a two-day event, and it does not count in a wrestler’s record.</li>
          </ul>
          <p>Source: <a href="https://nfhs.org/stories/adjustment-in-minimum-body-fat-percentage-for-females-highlights-high-school-wrestling-rules-changes" rel="noopener">NFHS 2026–27 wrestling rules changes</a>, checked January 1, 2027. Colorado updates are announced by CWOA.</p>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">First matches</p>
          <h2>What new wrestling referees should practice.</h2>
        </div>
        """ + cards_html([
            {"num": "01", "title": "Keep moving", "text": "Circle the wrestlers so you can see the space between them. If a body blocks your view of the shoulders or a locked hand, move before you guess."},
            {"num": "02", "title": "Get low for near falls", "text": "Drop to the mat early when a wrestler is turned. You need to see both shoulder blades, and your count has to be steady."},
            {"num": "03", "title": "Decide who has control", "text": "Most points depend on control. Wait until it is clear, then signal the points and color right away so the table can record them."},
            {"num": "04", "title": "Stop danger early", "text": "Watch joints and the neck. If a legal hold is being forced past its normal range, stop it before someone gets hurt."},
            {"num": "05", "title": "Work with the table", "text": "Check the score and clock with the scorer’s table between periods. Fixing an error early is much easier than fixing it after the match."},
            {"num": "06", "title": "Know the uniform", "text": "The CWOA manual lists a gray shirt with thin black stripes, black pants, socks, and shoes, a red and green flip disk, and one red and one green arm band. Ask MHO what to wear before you buy anything."},
        ], "cards cards-3") + """
      </div>
    </section>
""" + howto_section("Wrestling", "wrestling", alt=True).replace("How to become a wrestling official with MHO.", "How to start refereeing wrestling with MHO.") + faq_section("/become-a-wrestling-referee-colorado/", "Wrestling referee FAQ", alt=False) + """
    <section class="section section-alt">
      <div class="wrap">
        <p>Interested in another sport? Read <a href="/become-a-referee-colorado/">how to become a referee in Colorado</a>, <a href="/become-a-basketball-referee-colorado/">how to become a basketball referee</a>, or <a href="/become-a-baseball-umpire-colorado/">how to become a baseball umpire</a>. Find games near you: <a href="/locations/">Denver metro locations</a>. Hosting a dual or tournament? <a href="/hire-officials/">Hire wrestling officials through MHO</a>.</p>
      </div>
    </section>

    <section class="cta-band">
      <div class="wrap">
        <h2>Referee wrestling with MHO.</h2>
        <p>Apply online and we will contact you within 2–3 business days. It is free to join Mile High Officials.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/?sport=wrestling">Apply to referee wrestling</a>
          <a class="btn btn-secondary" href="/contact-us/">Ask a question</a>
        </div>
      </div>
    </section>
""")

page("/locations/", "Denver Metro Locations",
     "Become a youth sports official in 30 Denver metro cities, from Denver and Aurora to Boulder and Longmont. Free to join, $25–$60/game, or hire officials.",
     "/locations/",
"""    <section class="page-hero">
      <div class="wrap">
        <p class="eyebrow">Service area</p>
        <h1>Sports officials across the Denver metro area.</h1>
        <p class="lead">Mile High Officials, based in Erie, Colorado, recruits, trains, and assigns referees and umpires for youth and amateur sports throughout the Denver metro area. Choose a city to learn about officiating there.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/">Become an official</a>
          <a class="btn btn-secondary" href="/hire-officials/">Hire officials</a>
        </div>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap">
        <div class="list-block" style="margin-bottom:2rem">
          <h2 style="font-size:1.5rem">Find your part of the Denver metro area</h2>
          <ul class="plain-list">
            <li><strong>Denver, Aurora, and nearby:</strong> """ + city_card_links(['denver', 'aurora', 'commerce-city', 'englewood', 'sheridan', 'greenwood-village']) + """</li>
            <li><strong>West metro:</strong> """ + city_card_links(['lakewood', 'arvada', 'wheat-ridge', 'golden', 'edgewater']) + """</li>
            <li><strong>North metro, Boulder, and Longmont:</strong> """ + city_card_links(['boulder', 'longmont', 'erie', 'broomfield', 'louisville', 'superior', 'lafayette', 'thornton', 'westminster', 'northglenn', 'federal-heights', 'brighton']) + """</li>
            <li><strong>South metro:</strong> """ + city_card_links(['centennial', 'littleton', 'highlands-ranch', 'parker', 'lone-tree', 'castle-pines', 'castle-rock']) + """</li>
          </ul>
        </div>
        """ + cards_html([{"title": f'<a href="/locations/{c["slug"]}/">{c["name"]}</a>', "text": c["intro"]} for c in CITIES], "cards cards-3") + """
      </div>
    </section>
""" + howto_section(alt=True) + """
    <section class="cta-band">
      <div class="wrap">
        <h2>Officials and organizations across the metro.</h2>
        <p>Whether you want to officiate or need officials, Mile High Officials is ready to help.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/">Apply now</a>
          <a class="btn btn-secondary" href="/hire-officials/">Hire officials</a>
        </div>
      </div>
    </section>
""")


# Local seasonal context for selected city pages (official sources checked Dec 30, 2026). Context only, not MHO clients.
CITY_LOCAL = {'denver': {'title': 'Winter and spring youth sports in Denver.',
            'cards': [('Winter basketball across recreation centers',
                       'Denver Parks &amp; Recreation youth teams compete in regional leagues against teams from neighboring Denver '
                       'Recreation Centers. For winter 2026–27, Denver lists basketball starting in December for ages 9 and up and in '
                       'January for ages 8 and under. <a href="/become-a-basketball-referee-colorado/" rel="noopener">How to become a '
                       'basketball referee</a>'),
                      ('Spring flag football, soccer, and volleyball',
                       'Denver Parks &amp; Recreation lists flag football, soccer, and volleyball among its spring youth sports, along '
                       'with activities such as track and field, tennis, and pickleball. With MHO, <a '
                       'href="/youth-sports-officials/youth-flag-football/" rel="noopener">youth flag football</a> and <a '
                       'href="/youth-sports-officials/youth-soccer/" rel="noopener">soccer</a> are spring sports; volleyball is a fall '
                       'sport.'),
                      ('Check Denver’s local rule changes',
                       'Denver Parks &amp; Recreation publishes its own rule modifications for flag football, soccer, and volleyball. '
                       'Denver organizers requesting officials from MHO should tell us which rules their games use.')],
            'sources': [('https://denveryouthsports.org/', 'Denver Parks &amp; Recreation Youth Sports'),
                        ('https://denvergov.org/Government/Agencies-Departments-Offices/Agencies-Departments-Offices-Directory/Parks-Recreation/Activities-Programs/Spring-Recreation-Activities',
                         'Denver spring recreation activities')],
            'faq': ('What should Denver organizers include in a request for officials?',
                    'Include each age group, the recreation center or school where games are played, and any local rule changes. If games '
                    'take place at several sites, send the schedule for each site. <a '
                    'href="/contact-us/?topic=assigning#contact-form">Send MHO your Denver schedule</a>.'),
            'meta': "Sports officials in Denver, CO: join MHO for free to referee or umpire for $25–$60 per game, or hire officials for a Denver league, school, or tournament."},
 'aurora': {'title': 'Planning a youth sports tournament in Aurora.',
            'cards': [('A large multi-field sports complex',
                       'The City of Aurora describes Aurora Sports Park in northeast Aurora as a 220-acre complex with 12 fields for '
                       'baseball, 23 multi-use grass fields, and four synthetic fields with lights. It hosts youth baseball, soccer, and '
                       'flag football. This is local context only.'),
                      ('Aurora’s 2027 tournament applications',
                       'The City of Aurora says organizations interested in hosting a tournament with the city in 2027 can apply beginning '
                       'January 11, 2027. Once your Aurora dates and fields are taking shape, <a '
                       'href="/contact-us/?topic=assigning#contact-form" rel="noopener">send MHO your officials request</a>.'),
                      ('Count officials for every field',
                       'At a multi-field event, the number of simultaneous games matters more than the total number of games in a day. For '
                       'example, six fields each using two officials would need 12 officials in the same time slot. <a '
                       'href="/hire-officials/#tournament-staffing" rel="noopener">See how to plan tournament staffing</a>.')],
            'sources': [('https://www.auroragov.org/things_to_do/parks__open_space___trails/aurora_sports_park',
                         'City of Aurora: Aurora Sports Park')],
            'faq': ('Can I get officials for an Aurora tournament with games on several fields?',
                    'Yes. MHO assigns officials for tournaments as well as league and school schedules in the Denver metro area. Send the '
                    'sport, dates, number of fields, and officials needed per game through <a href="/hire-officials/">Hire officials</a>.'),
            'meta': "Aurora, CO sports officials for baseball, soccer, and flag football: join MHO for free at $25–$60 per game, or hire officials for your Aurora tournament."},
 'boulder': {'title': 'Boulder’s 2026–27 middle school sports calendar.',
             'cards': [('Winter: girls basketball and wrestling',
                        'Boulder Valley School District lists eighth-grade girls basketball from January 6 to February 12, 2027, and '
                        'wrestling for grades 6–8 from February 18 to March 31, 2027. <a href="/become-a-wrestling-referee-colorado/" '
                        'rel="noopener">How to become a wrestling referee</a>.'),
                       ('Spring: short soccer seasons',
                        'The same district lists intramural girls soccer from March 22 to April 12, 2027, and intramural boys soccer from '
                        'March 23 to April 13, 2027. <a href="/become-a-soccer-referee-colorado/" rel="noopener">How to become a soccer '
                        'referee</a>.'),
                       ('Different styles of play',
                        'Boulder Valley describes its intramural sports as an introduction and its eighth-grade interscholastic sports as '
                        'a step toward high school competition. Before a middle school game, ask which format and rules the teams are '
                        'using.')],
             'sources': [('https://www.bvsd.org/departments/athletics-and-activities/middle-school-athletics',
                          'Boulder Valley School District: Middle School Athletics'),
                         ('https://www.chsbua.com/Area_Directors.html', 'CHSBUA area directors')],
             'faq': ('Is there a high school umpire group in Boulder?',
                     'Yes. The Colorado High School Baseball Umpires Association lists Boulder as its Area 10, separate from Denver’s Area '
                     '1; see its <a href="https://www.chsbua.com/Area_Directors.html" rel="noopener">area directors</a>. To umpire youth '
                     'baseball with MHO, <a href="/apply/?sport=baseball">apply online</a> for free.'),
             'meta': "Find youth sports officials in Boulder, CO: join Mile High Officials for free, earn $25–$60 per game, or hire referees for your Boulder school or league."},
 'longmont': {'title': 'When Longmont recreation leagues overlap.',
              'cards': [('Basketball from January into March',
                         'Longmont Recreation Services says its basketball program for grades 3–12 starts practices and games in January '
                         'and continues through the first weekend in March, with boys and girls competing separately at each grade. <a '
                         'href="/youth-sports-officials/youth-basketball/" rel="noopener">Become a basketball referee</a>.'),
                        ('Middle school soccer in two seasons',
                         'Longmont runs a six-week intramural soccer program in fall and spring for students at participating middle '
                         'schools. Younger children can join preschool T-ball, which teaches baseball fundamentals. <a '
                         'href="/youth-sports-officials/youth-soccer/" rel="noopener">Become a soccer referee</a>.'),
                        ('Volleyball and young basketball players',
                         'Longmont offers coed volleyball for grades 3–8 in fall and spring. Kindergarten and first- and second-grade '
                         'basketball programs also run in fall and spring. MHO’s own seasons are winter for basketball and fall for '
                         'volleyball.')],
              'sources': [('https://longmontcolorado.gov/recreation-services/activities/youth-sports/', 'City of Longmont: Youth Sports')],
              'faq': ('Which sports can I officiate with MHO in Longmont?',
                      'MHO needs officials for basketball and wrestling in winter, baseball, soccer, and youth flag football in spring, '
                      'and football, soccer, and volleyball in fall. Longmont is part of MHO’s service area. <a href="/apply/">Apply to '
                      'officiate</a>; you can choose more than one sport.'),
              'meta': "Longmont, CO youth basketball and soccer officials: join MHO for free and earn $25–$60 per game, or hire officials for your Longmont league or school."},
 'centennial': {'title': 'Indoor and outdoor sports on both sides of Centennial.',
                'cards': [('West of I-25: South Suburban',
                           'South Suburban Park and Recreation District serves Centennial west of I-25, along with Sheridan, Lone Tree, '
                           'and other south-metro communities. Its facilities include a sports complex with indoor turf fields and courts, '
                           'batting cages, and outdoor athletic fields.'),
                          ('Start of winter league games',
                           'South Suburban’s 2026 youth sports catalog listed winter basketball league games beginning the week of January '
                           '4. Winter is also when MHO needs <a href="/youth-sports-officials/youth-basketball/" rel="noopener">basketball '
                           'referees</a> and <a href="/youth-sports-officials/youth-wrestling/" rel="noopener">wrestling officials</a>.'),
                          ('Indoor and outdoor games need different details',
                           'When a Centennial school or league sends MHO a schedule, name the gym or field for each game, especially for '
                           'events that use more than one facility. <a href="/hire-officials/#plan" rel="noopener">See what to include in '
                           'your request</a>.')],
                'sources': [('https://www.ssprd.org/about-us', 'South Suburban Park and Recreation District'),
                            ('https://ssprd.org/Portals/0/Misc/Digital-Catalog-Fall.pdf', 'South Suburban 2026 fall catalog')],
                'faq': None,
                'meta': "Centennial, CO sports officials: join MHO for free to referee or umpire for $25–$60 per game, or hire officials for a Centennial school or tournament."}}
# Local context added Jan 1, 2027 from official local sources. Not MHO clients.
CITY_LOCAL.update({'lakewood': {'title': 'Saturday leagues and middle school games in Lakewood.', 'cards': [('Youth leagues with Saturday games', 'Foothills Park &amp; Recreation District runs eight-week youth leagues with one weekday practice and games on Saturdays. They include basketball in late fall and winter, soccer in spring, summer, and fall, baseball, and flag football in spring and fall. Its baseball and flag football rules change by age group.'), ('Middle school games on weekdays', 'The City of Lakewood’s Jeffco League is a co-ed recreational league for grades 6 through 8. Its games and practices are held on Monday/Wednesday or Tuesday/Thursday schedules. Lakewood also runs Unified Sports, where athletes with and without disabilities play on the same teams.'), ('Planning around outdoor weather', 'Both Lakewood and Foothills publish weather hotlines for outdoor sports. If your Lakewood league has to move or postpone games, include a plan for makeup dates when you <a href="/contact-us/?topic=assigning&amp;city=lakewood#contact-form">request officials from MHO</a>.')], 'sources': [('https://www.ifoothills.org/sports-athletics/', 'Foothills Park &amp; Recreation District'), ('https://www.lakewood.org/City-Hall/Departments/Community-Resources/Programs-and-Activities/Teen-Programs-and-Activities', 'City of Lakewood teen programs')], 'faq': ('Which rules should a Lakewood baseball or flag football league send to MHO?', 'Send the rules for each age group. For example, Foothills lists separate rules for tee ball, coach pitch, and modified kid pitch, and separate flag football rules for ages 5–8 and 9–14. See <a href="/youth-sports-officials/youth-baseball/">baseball umpires</a> and <a href="/youth-sports-officials/youth-flag-football/">flag football officials</a>.'), 'meta': 'Lakewood, CO sports officials: join MHO for free to referee or umpire for $25–$60 per game, or hire officials for a Lakewood youth league or school.'}, 'arvada': {'title': 'Short youth games and spring leagues in Arvada.', 'cards': [('Six-week soccer leagues', 'Apex Park and Recreation District’s 30/30 outdoor soccer league for ages 5–11 meets once a week for six weeks. Each meeting is a 30-minute practice followed by a 30-minute game. Apex lists the seasons as spring (March–May) and fall (September–October).'), ('A new league for younger basketball players', 'In December 2026, Apex announced the 45/45 Coed Youth Basketball Development League, with groups for second and third graders and for fourth and fifth graders. Apex also lists baseball, flag football, and youth volleyball among its youth programs.'), ('Building a schedule of short games', 'When practice and games happen back to back, tell MHO the actual game start times rather than when each team arrives. If two age groups play at the same time, list both fields or courts. See <a href="/hire-officials/#tournament-staffing">how to count the officials you need</a>.')], 'sources': [('https://apexprd.org/activities/youth-sports-activities-leagues/soccer/', 'Apex youth soccer'), ('https://apexprd.org/2026/12/15/new-youth-basketball-league/', 'Apex new basketball league'), ('https://apexprd.org/activities/youth-sports-activities-leagues/', 'Apex youth sports')], 'faq': ('Can I learn to referee younger players’ sports if I live in Arvada?', 'Yes. You can apply to MHO without officiating experience. New soccer referees can read about <a href="/become-a-soccer-referee-colorado/#age-groups">how youth soccer changes by age group</a>, and basketball referees can start with our <a href="/become-a-basketball-referee-colorado/">Colorado basketball referee guide</a>.'), 'meta': 'Arvada, CO sports officials: join MHO for free to referee or umpire for $25–$60 per game, or hire officials for an Arvada soccer league or tournament.'}, 'thornton': {'title': 'How Thornton’s youth sports seasons differ.', 'cards': [('Youth basketball from January to March', 'The City of Thornton lists Thornton Youth Basketball Association as a recreational league for ages 8–13, with games and practices at local schools from January through March. If your school or league needs referees this winter, see <a href="/youth-sports-officials/youth-basketball/">basketball officiating with MHO</a>.'), ('Independent leagues use city facilities', 'Thornton lists several separate nonprofit groups that use its fields and facilities, including youth soccer clubs, Northern Lights Little League, Thornton Baseball Association, and Thornton Junior Football League. The city says it is not affiliated with these groups; MHO lists them here only as local context.'), ('Inclusive sports programs', 'Thornton’s Adaptive and Inclusive Recreation program helps athletes with disabilities take part in its sports programs. If your Thornton event uses adapted rules, describe those changes when you <a href="/contact-us/?topic=assigning&amp;city=thornton#contact-form">send MHO your request for officials</a>.')], 'sources': [('https://www.thorntonco.gov/parks-recreation/recreation-programs/sports', 'City of Thornton sports')], 'faq': ('Why should a Thornton league name every school on its schedule?', 'Thornton is served by three public school districts, and some local youth leagues hold games at several schools. Naming the gym or field for each game helps officials get to the right place and shows which games overlap.'), 'meta': 'Thornton, CO sports officials: join MHO for free to referee or umpire for $25–$60 per game, or hire officials for a Thornton youth league or school.'}, 'westminster': {'title': 'Recreational and competitive soccer in Westminster.', 'cards': [('Soccer in spring and fall', 'The City of Westminster partners with Westy Soccer, which offers recreational and competitive soccer for girls and boys ages 2–18 in the fall and spring, plus summer and winter camps. MHO also needs <a href="/youth-sports-officials/youth-soccer/">soccer referees</a> in both fall and spring.'), ('City resource list for other sports', 'Westminster’s youth sports resource list points families to Hyland Hills for basketball and football, and to Hyland Hills, Standley Lake Little League, North Metro Little League, and Westminster Little League for baseball.'), ('Tell referees the level of play', 'A recreational division and a competitive division may use different ages, game lengths, and rules even within one organization. When you <a href="/contact-us/?topic=assigning&amp;city=westminster#contact-form">request Westminster officials</a>, separate the divisions and say which rule book each one uses.')], 'sources': [('https://www.westminsterco.gov/320/Youth-Soccer', 'City of Westminster youth soccer'), ('https://www.westminsterco.gov/378/Youth-Sports-Classes-Camps', 'City of Westminster youth sports resources')], 'faq': ('Do Westminster soccer referees need a license before applying to MHO?', 'No. You can apply to referee soccer with MHO without a license. Club, recreational, and high school soccer have their own paths, which our <a href="/become-a-soccer-referee-colorado/">Colorado soccer referee guide</a> explains.'), 'meta': 'Westminster, CO sports officials: join MHO for free to referee or umpire for $25–$60 per game, or hire officials for a Westminster youth league or school.'}, 'parker': {'title': 'Setting up spring flag football divisions in Parker.', 'cards': [('How Parker Recreation groups players', 'Parker Recreation offers flag football for boys and girls in spring and fall. It lists Kinder Flag Football for ages 4–6 and youth flag football for ages 6–17, and it sets each child’s division by age on the final date of the season.'), ('Coaches and officials have different roles', 'Parker Recreation’s youth league teams are coached by volunteers. If you are a Parker parent or coach who wants to referee instead, you can apply to MHO without experience. See how to <a href="/become-a-flag-football-referee-colorado/">become a flag football referee in Colorado</a>.'), ('Four courts in one gym', 'An indoor event that fills all four youth-size courts in the Parker Fieldhouse could have four games at once. At two officials per court, that would be eight officials for each time slot. To request officials, <a href="/contact-us/?topic=assigning&amp;city=parker#contact-form">send MHO your Parker court schedule</a>.')], 'sources': [('https://www.parkerrec.com/youthflagfootball', 'Parker Recreation youth flag football')], 'faq': ('Which flag football divisions are played in Parker?', 'Parker Recreation lists Kinder Flag Football (ages 4–6) and youth flag football (ages 6–17). For your own Parker league, tell MHO the age of each division and whether all divisions follow the same rules. MHO’s youth flag football season is in the spring.'), 'meta': 'Parker, CO sports officials: join MHO for free to referee or umpire for $25–$60 per game, or hire officials for a Parker flag football league or school.'}})

def city_local_section(c):
    d = CITY_LOCAL.get(c["slug"])
    if not d:
        return ""
    src = ", ".join(f'<a href="{u}" rel="noopener">{t}</a>' for u, t in d["sources"])
    return f"""
    <section class="section section-alt" id="local-seasons">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">{c['name']} sports calendar</p>
          <h2>{escape(d['title'])}</h2>
        </div>
        {cards_html([{"title": escape(t), "text": x} for t, x in d["cards"]], "cards cards-3")}
        <p class="form-note" style="margin-top:1.25rem">Sources: {src}. Local programs are listed for context only.</p>
      </div>
    </section>
"""

for _slug, _d in CITY_LOCAL.items():
    if _d.get("faq"):
        PAGE_FAQS[f"/locations/{_slug}/"].append(_d["faq"])

for c in CITIES:
    path = f"/locations/{c['slug']}/"
    page(path, f"Sports Officials in {c['name']}",
         CITY_LOCAL[c['slug']]["meta"] if c['slug'] in CITY_LOCAL else f"Become a youth sports referee or umpire in {c['name']}, CO, or hire officials for your league. MHO pays {PAY} and is free to join.",
         "/locations/",
f"""    <section class="page-hero">
      <div class="wrap">
        <p class="eyebrow">Denver metro · {c['name']}</p>
        <h1>Youth sports officials in {c['name']}, Colorado.</h1>
        <p class="lead">{c['intro']} Mile High Officials recruits, trains, and assigns referees and umpires for youth and amateur sports across the Denver metro area, and {c['name']} officials are part of that team.</p>
        <p class="lead"><strong>Pay:</strong> {PAY} · <strong>High school games:</strong> age 14+ · <strong>Cost to join:</strong> free.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/">Become an official</a>
          <a class="btn btn-secondary" href="/hire-officials/">Hire officials</a>
        </div>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap">
        <div class="section-head">
          <h2>Youth sports in {c['name']}.</h2>
          <p>{c['name']} is in {c['county']}. Local school sports run through {c['schools']}, and community recreation is offered by {c['rec']}. {c['local']} Main routes to games include {c['roads']}.</p>
          <p class="form-note">Local organizations are listed for context only; they are not MHO partners unless stated.</p>
        </div>
      </div>
    </section>

""" + city_local_section(c) + f"""    <section class="{ 'section' if c['slug'] in CITY_LOCAL else 'section section-alt' }">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">For officials</p>
          <h2>Officiate in {c['name']} and across the metro.</h2>
          <p>MHO officials are paid {PAY}, must be at least 14 to work high school games, and pay no fee to join. See the <a href="/youth-sports-officials/">sports MHO officiates</a> or read <a href="/become-a-referee-colorado/">how to become a referee in Colorado</a>.</p>
        </div>
      </div>
    </section>

    <section class="{ 'section section-alt' if c['slug'] in CITY_LOCAL else 'section' }">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">For leagues and schools</p>
          <h2>Need officials in {c['name']}?</h2>
          <p>Mile High Officials provides assigning support with Arbiter Sports scheduling, site supervisors, and constant communication. <a href="/hire-officials/">Hire officials for high school and youth games</a> or <a href="/contact-us/?topic=assigning&amp;city={c['slug']}#contact-form">send MHO your {c['name']} schedule</a>.</p>
          <p>Nearby: {city_card_links(c['nearby'])}. See all <a href="/locations/">Denver metro locations</a>.</p>
        </div>
      </div>
    </section>
""" + faq_section(path, f"Officiating in {c['name']}: FAQ", alt=c["slug"] not in CITY_LOCAL) + f"""
    <section class="cta-band">
      <div class="wrap">
        <h2>Start officiating in {c['name']}.</h2>
        <p>MHO contacts applicants within 2–3 business days.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/">Apply now</a>
          <a class="btn btn-secondary" href="tel:7204320354">Call 720-432-0354</a>
        </div>
      </div>
    </section>
""")


# ----- Football referee guide (Dec 28, 2026) -----
# Sources: cfoaonline.com home, get-in-the-game, and document library (Membership Requirements 2026, Dues Form 2026-27,
# Rules/Mechanics/Video Test Policies 2026, Officials Fees 2026, 2026-2027 Experimental Rule), denverfootballofficials.com
# (about, FAQ, regular season eligibility), chsaanow.com/calendar/sport/2027-28, NFHS 2026 football rules news release (Feb 4, 2026).
# First-games tips are general officiating practice. Dues are labeled 2026-27 because 2027-28 amounts are not posted.
CFOA = "https://cfoaonline.com/"
CFOA_JOIN = "https://cfoaonline.com/get-in-the-game/"
CFOA_DOCS = "https://cfoaonline.com/document-library/"
DFOA = "https://denverfootballofficials.com/"
DFOA_ELIG = "https://denverfootballofficials.com/regular-season-eligibility/"
CHSAA_CAL = "https://chsaanow.com/calendar/sport/2027-28"
PAGE_FAQS["/become-a-football-referee-colorado/"] = [
    ("Do I need experience to become a football referee?", "No. MHO trains new football officials on mechanics, crew communication, rule enforcement, and game management, and there is no fee to join."),
    ("How do I become a high school football referee in Colorado?", f'Fill out the new official form on the <a href="{CFOA_JOIN}" rel="noopener">Colorado Football Officials Association (CFOA)</a> site, and an Area Director follows up. You then register with CFOA and CHSAA, join a local area such as the Denver Football Officials Association, attend training, and pass the rules and mechanics tests.'),
    ("When do football referee tests open in Colorado?", "For 2026, CFOA opened its rules and mechanics tests on July 1 and closed them on August 19. New officials had until September 30. Both tests are open book and need a score of 85%."),
    ("How much does it cost to become a high school football official?", "For 2026–27, CFOA dues were $70, plus a $25 late fee after March 1. CHSAA registration added $13.75 for insurance, $10 for Arbiter access for the sport, and $13 for a background check, which is renewed every three years. Check CFOA for the next season’s amounts. Joining MHO is free."),
    ("How old do you have to be to referee football?", f'Denver Football Officials Association lists at least 18 years of age as a requirement for <a href="{DFOA_ELIG}" rel="noopener">varsity assignments</a>. With Mile High Officials, you must be at least 14 to work high school games.'),
    ("How much do football referees get paid?", f"Mile High Officials pays officials {PAY} for the games they work. For 2026–27, CFOA listed high school game fees of $95 for varsity and $70 for sub-varsity games."),
    ("When is football season in Colorado?", "Football is a fall sport for Mile High Officials. In 2027, CHSAA lists August 2 as the first high school practice, August 19 as Zero Week, and August 26 as Week 1."),
]

page("/become-a-football-referee-colorado/", "How to Become a Football Referee in Colorado",
     "How to become a football referee in Colorado: start with youth games at MHO, high school steps through CFOA and DFOA, tests, costs, 2027 dates, and pay.",
     "/youth-sports-officials/",
"""    <section class="page-hero">
      <div class="wrap">
        <p class="eyebrow">Football referee guide</p>
        <h1>How to become a football referee in Colorado.</h1>
        <p class="lead">Football is a fall sport with Mile High Officials, and you can apply without experience. High school football has its own registration, tests, and local association. This guide covers both paths, the costs, and the 2027 dates.</p>
        <p class="lead"><strong>With MHO:</strong> """ + PAY + """ · age 14+ for high school games · free to join.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/?sport=football">Apply to referee football</a>
          <a class="btn btn-secondary" href="tel:7204320354">Call 720-432-0354</a>
        </div>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap">
        <div class="section-head">
          <h2>Two ways into football officiating.</h2>
          <p>Youth games with MHO and high school games through CFOA are separate paths, so you can work both.</p>
        </div>
        """ + cards_html([
            {"title": "Youth football with MHO", "text": 'Apply online, get trained and mentored, and get paid for the games you work. There is no joining fee, and you do not need a certification to start. See <a href="/youth-sports-officials/youth-football/">football officiating with MHO</a>.'},
            {"title": "High school football", "text": f'The <a href="{CFOA}" rel="noopener">Colorado Football Officials Association (CFOA)</a> is the officials association for CHSAA football. In the Denver metro area, its local chapter is the <a href="{DFOA}" rel="noopener">Denver Football Officials Association (DFOA)</a>. The steps are below.'},
            {"title": "Practice in the spring", "text": 'Spring <a href="/become-a-flag-football-referee-colorado/">youth flag football</a> with MHO is a good way to learn field mechanics and signals before the fall season.'},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section section-alt" id="high-school">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">High school path</p>
          <h2>How to become a high school football official.</h2>
          <p>CFOA says training classes for new officials begin in July. Here is the order, based on CFOA’s forms and policies.</p>
        </div>
        <div class="list-block">
          <ul class="plain-list">
            <li><strong>1. Fill out the CFOA new official form.</strong> The <a href=\"""" + CFOA_JOIN + """\" rel="noopener">Get in the Game</a> form goes to an Area Director, who follows up with next steps. CFOA asks for 1–2 business days for a reply, because its area leaders are volunteers.</li>
            <li><strong>2. Register with CFOA and CHSAA.</strong> CFOA calls this a two-part registration, both done online in Arbiter. For 2026–27, CFOA dues were $70, with a $25 late fee after March 1. CHSAA registration added $13.75 for insurance, paid once a year for your first sport, $10 for Arbiter access for the sport, and $13 for a background check, which is renewed every three years. Check CFOA for the next season’s amounts.</li>
            <li><strong>3. Join your local area and train.</strong> DFOA is CFOA’s Area 1 and covers the Denver metro area. It says it provides training classes for new officials each year and mentors officials who want to move up.</li>
            <li><strong>4. Pass the tests.</strong> New officials take an 80-question rules test and a 20-question mechanics test. Both are open book, allow two attempts, and need 85% to pass. For 2026, the tests were open July 1 to August 19, and new officials had until September 30. A new official who fails both attempts must turn back all football assignments and register again as a new official the next year.</li>
            <li><strong>5. Attend meetings.</strong> To stay in good standing, CFOA members must meet the minimum number of meetings set by their Area Director. In 2026, CFOA held four virtual state meetings from August to October, and DFOA held in-person meetings.</li>
            <li><strong>6. Take assignments in Arbiter.</strong> Sub-varsity assignments are made in Arbiter, where you block the dates you cannot work. DFOA says sub-varsity games are played on Saturday mornings and on Monday through Thursday late afternoons.</li>
          </ul>
          <p>Sources: <a href=\"""" + CFOA_JOIN + """\" rel="noopener">CFOA, Get in the Game</a>, the CFOA <a href=\"""" + CFOA_DOCS + """\" rel="noopener">document library</a> (dues form, membership requirements, and test policies), and <a href=\"""" + DFOA + """\" rel="noopener">DFOA</a>, checked December 28, 2026. MHO does not set these fees or rules.</p>
        </div>
      </div>
    </section>

    <section class="section" id="levels">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Moving up</p>
          <h2>From freshman games to varsity in Denver.</h2>
          <p>DFOA lists different requirements for each level. New officials usually start on sub-varsity games.</p>
        </div>
        """ + cards_html([
            {"title": "Freshman and 8th grade", "text": "DFOA calls these C level games. You must be registered with CHSAA and have a current background check. DFOA certification is not required, but an official who is not certified may not work the referee position."},
            {"title": "Junior varsity", "text": "JV games have the same registration and background check requirements, and they also require DFOA certification."},
            {"title": "Varsity", "text": "DFOA lists at least 18 years of age for varsity assignments, plus CFOA registration, DFOA certification, the master clinic, meeting credits, and passed tests. It says second- and third-year officials may get a varsity game in an emergency but should not expect one until their fourth year."},
        ], "cards cards-3") + """
        <p style="margin-top:1.5rem">DFOA says its members work middle school through varsity games in crews of three to seven, and that seven-person crews are used only in postseason games. Source: <a href=\"""" + DFOA_ELIG + """\" rel="noopener">DFOA regular season eligibility</a>.</p>
      </div>
    </section>

    <section class="section section-alt" id="season-dates">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Season dates</p>
          <h2>Colorado high school football dates, fall 2027.</h2>
          <p>These dates come from <a href=\"""" + CHSAA_CAL + """\" rel="noopener">CHSAA’s 2027–28 sport calendar</a>.</p>
        </div>
        """ + cards_html([
            {"title": "August: first games", "text": "Teams start practice August 2. The first scrimmage can be played August 12. Zero Week is August 19, and Week 1 is August 26, 2027."},
            {"title": "October: end of the regular season", "text": "The 2A regular season ends October 21, and every other class ends October 28. The 2A preliminaries are October 28."},
            {"title": "November and December: playoffs", "text": "Preliminaries for all classes but 2A are November 5. Championships are November 26–27 for 6-man through 2A, and December 4, 2027 for 3A, 4A, and 5A."},
        ], "cards cards-3") + """
      </div>
    </section>

    <section class="section" id="rules">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">Rules</p>
          <h2>Football rules changes to know.</h2>
          <p>Colorado high school football uses the NFHS rules, plus changes Colorado adopts. Youth leagues may use different rules, so read your league’s rules before the game.</p>
        </div>
        """ + cards_html([
            {"title": "No slapping the head", "text": "New for 2026: the rule against slapping an opponent’s head applies to every player, on offense and defense. Before, it named only defensive players."},
            {"title": "Play cards on the belt", "text": "Play cards, worn mostly by quarterbacks, could be worn only on the wrist or arm. They may now be worn on the belt too."},
            {"title": "Mouthguards", "text": "Starting in 2026, a mouthguard may not have an attachment that does not help protect the teeth or mouth, or anything that is a health risk."},
            {"title": "Arm sleeves in 2027", "text": "Starting with the 2027 season, arm sleeves made to improve grip on the ball or an opponent must meet the SFIA specification and show the SFIA seal."},
            {"title": "Colorado free kick rule", "text": "For 2026–27, Colorado lists an experimental rule on free kicks: encroachment and formation fouls, such as kicker depth or not having four players on each side of the kicker, are live-ball fouls. Pop-up kicks are the exception."},
            {"title": "Points of emphasis", "text": "The 2026 points of emphasis are flagrant and unsportsmanlike fouls, helping the runner, sideline management and control, and checking the NFHS authenticating mark on game balls."},
        ], "cards cards-3") + """
        <p style="margin-top:1.5rem">Sources: the NFHS 2026 football rules news release (February 4, 2026) and CFOA’s 2026–27 experimental rule document, both in the <a href=\"""" + CFOA_DOCS + """\" rel="noopener">CFOA document library</a>. Rules for the 2027 season are usually announced in the winter, and the current rule book is the final word.</p>
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head">
          <p class="eyebrow">First games</p>
          <h2>What new football referees should practice.</h2>
        </div>
        """ + cards_html([
            {"num": "01", "title": "Learn your position’s keys", "text": "Each position watches certain players before the snap and certain action after it. Know yours before you look at the ball."},
            {"num": "02", "title": "Count the players", "text": "Count the offense and the defense before each snap so you notice a team with too many players on the field."},
            {"num": "03", "title": "Watch the dead-ball spots", "text": "Keep your eyes on the play after the whistle, because fouls after the play still count."},
            {"num": "04", "title": "Use clear signals", "text": "Give the signal for your call so the crew, the coaches, and the fans can see it, and keep explanations short."},
            {"num": "05", "title": "Talk with your crew", "text": "Go over coverage, the clock, and signals with your crew before kickoff, and talk between plays when something is unclear."},
            {"num": "06", "title": "Ask before you buy", "text": "Bring a whistle and a way to keep time. Ask MHO what to wear before you buy a uniform."},
        ], "cards cards-3") + """
      </div>
    </section>
""" + howto_section("Football", "football").replace("How to become a football official with MHO.", "How to start refereeing football with MHO.") + faq_section("/become-a-football-referee-colorado/", "Football referee FAQ", alt=True) + """
    <section class="section">
      <div class="wrap">
        <p>Interested in another sport? Read <a href="/become-a-referee-colorado/">how to become a referee in Colorado</a>, <a href="/become-a-flag-football-referee-colorado/">how to become a flag football referee</a>, or <a href="/become-a-basketball-referee-colorado/">how to become a basketball referee</a>. Find games near you: <a href="/locations/">Denver metro locations</a>. Running a league or school schedule? <a href="/hire-officials/">Hire football officials through MHO</a>.</p>
      </div>
    </section>

    <section class="cta-band">
      <div class="wrap">
        <h2>Referee football with MHO.</h2>
        <p>Apply online and we will contact you within 2–3 business days. It is free to join Mile High Officials.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/?sport=football">Apply to referee football</a>
          <a class="btn btn-secondary" href="/contact-us/">Ask a question</a>
        </div>
      </div>
    </section>
""")


# ----- sitemap.xml, robots.txt, llms.txt (generated; do not hand-edit) -----
import datetime
LASTMODS = {k: LASTMODS[k] for k, _t, _d in INDEXABLE}
LASTMOD_FILE.write_text(json.dumps(LASTMODS, indent=1) + "\n")
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for path, _t, _d in INDEXABLE:
    sm.append(f"  <url><loc>{SITE}{path}</loc><lastmod>{LASTMODS[path]["date"]}</lastmod></url>")
sm.append("</urlset>")
(ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n")
print("wrote sitemap.xml", len(INDEXABLE), "urls")

# Temporary (added Dec 22 2026): old URLs Google still has indexed. Listing them prompts a recrawl so it sees the
# permanent redirects. Remove this file and its GSC entry once they drop out of the index (review ~Jan 31 2027).
LEGACY_INDEXED = ["/youth-sports-referee", "/youth-sports-referee/soccer", "/about-us", "/contact-us", "/home", "/donate",
                  "/youth-sports-officials/youth-football", "/youth-sports-officials/youth-soccer"]
(ROOT / "sitemap-legacy.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "\n".join(f"  <url><loc>{SITE}{x}</loc></url>" for x in LEGACY_INDEXED) + "\n</urlset>\n")

# vercel.json redirects (generated): legacy Wix URLs + every page's no-slash URL -> canonical slash URL (308).
# Exact paths only, so /api/* (POST /api/apply) is never redirected.
import json as _json
_vc = _json.loads((ROOT / "vercel.json").read_text())
_legacy = [("/home", "/"), ("/home/", "/"), ("/donate_1", "/donate/"), ("/donate_1/", "/donate/"),
           ("/contact-us_1", "/contact-us/"), ("/contact-us_1/", "/contact-us/"),
           ("/youth-sports-referee", "/youth-sports-officials/"), ("/youth-sports-referee/", "/youth-sports-officials/"),
           ("/youth-sports-referee/youth-baseball-umpire", "/youth-sports-officials/youth-baseball/"),
           ("/youth-sports-referee/youth-baseball-umpire/", "/youth-sports-officials/youth-baseball/"),
           ("/youth-sports-referee/football", "/youth-sports-officials/youth-football/"),
           ("/youth-sports-referee/football/", "/youth-sports-officials/youth-football/"),
           ("/youth-sports-referee/:path+/", "/youth-sports-officials/"),
           ("/youth-sports-referee/:path+", "/youth-sports-officials/")]
_slash = [(p.rstrip("/"), p) for p in ALL_PATHS if p.endswith("/") and p != "/"]
_vc["redirects"] = [{"source": a, "destination": b, "permanent": True} for a, b in _legacy + _slash]
(ROOT / "vercel.json").write_text(_json.dumps(_vc, indent=2) + "\n")
print("wrote vercel.json", len(_vc["redirects"]), "redirects")

(ROOT / "robots.txt").write_text(f"""User-agent: *
Allow: /
Disallow: /thank-you/
Disallow: /apply/thank-you/
Disallow: /api/

Sitemap: {SITE}/sitemap.xml
""")

def _llms_line(path, t, d):
    return f"- [{t.split(' | ')[0]}]({SITE}{path}): {d}"
_main = [x for x in INDEXABLE if not x[0].startswith("/youth-sports-officials/youth-") and not x[0].startswith("/locations/") and x[0] != "/privacy-policy/"]
_locs = [x for x in INDEXABLE if x[0].startswith("/locations/")]
_sports = [x for x in INDEXABLE if x[0].startswith("/youth-sports-officials/youth-")]
_other = [x for x in INDEXABLE if x[0] == "/privacy-policy/"]
llms = f"""# Mile High Officials

> Mile High Officials Inc (MHO) is a Colorado 501(c)(3) nonprofit (EIN 45-5183098), founded in 2008 and based in Erie, Colorado. MHO recruits, trains, mentors, and assigns sports officials (referees and umpires) for youth and amateur sports across the Denver metro area, including Boulder and Longmont. There is no fee to join MHO as an official.

Key facts:
- Sports: basketball and wrestling (winter); football, soccer, and volleyball (fall); baseball, soccer, and youth flag football (spring).
- Who it serves: new and experienced officials who want to referee or umpire in Colorado, and leagues, schools, and tournaments that need officials and assigning services.
- How to become an official: apply online at {SITE}/apply/
- Contact: 720-432-0354, admin@milehighofficials.com
- Service area: Denver metro area, Colorado (including Boulder and Longmont).\n- Pay: officials are paid $25 to $60 per game. Minimum age: 14 for high school games.\n- Assigning for leagues & schools: 250+ officials, 24/7 Arbiter Sports scheduling, site supervisors, and $3M insurance coverage ({SITE}/hire-officials/).
- Official application: applicants can choose more than one sport, need at least one reference, and may optionally attach a résumé. The application takes about three minutes.
- Experience: not required to apply as an official. MHO contacts applicants within 2–3 business days about next steps and training.
- Requesting officials: send the sport and level, dates and times, city, number of fields, courts, or mats running at the same time, and officials needed per game through {SITE}/contact-us/?topic=assigning#contact-form.

## Main pages
""" + "\n".join(_llms_line(*x) for x in _main) + """

## Sports officiating pages
""" + "\n".join(_llms_line(*x) for x in _sports) + """

## Denver metro locations
""" + "\n".join(_llms_line(*x) for x in _locs) + """

## Optional
""" + "\n".join(_llms_line(*x) for x in _other) + "\n"
(ROOT / "llms.txt").write_text(llms)
print("wrote llms.txt")

print("done")
