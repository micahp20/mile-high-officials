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
    "areaServed": {"@type": "State", "name": "Colorado"},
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
    "/youth-sports-officials/youth-basketball/": "Youth Basketball Referees in Colorado | Mile High Officials",
    "/youth-sports-officials/youth-soccer/": "Youth Soccer Referees in Colorado | Mile High Officials",
    "/youth-sports-officials/youth-wrestling/": "Youth Wrestling Officials in Colorado | Mile High Officials",
    "/youth-sports-officials/youth-football/": "Youth Football Officials in Colorado | Mile High Officials",
    "/youth-sports-officials/youth-baseball/": "Youth Baseball Umpires in Colorado | Mile High Officials",
    "/youth-sports-officials/youth-volleyball/": "Youth Volleyball Referees in Colorado | Mile High Officials",
    "/youth-sports-officials/youth-flag-football/": "Flag Football Referees in Colorado | Mile High Officials",
    "/contact-us/": "Contact Mile High Officials | Colorado Sports Officials",
    "/apply/": "Apply to Become a Referee in Colorado | Mile High Officials",
}

# Service nodes for sport pages (MHO assigns officials to leagues, schools and tournaments; see related_section text).
SPORT_SERVICE = {
    "youth-basketball": "Youth basketball officiating", "youth-soccer": "Youth soccer officiating",
    "youth-wrestling": "Youth wrestling officiating", "youth-football": "Youth football officiating",
    "youth-baseball": "Youth baseball umpiring", "youth-volleyball": "Youth volleyball officiating",
    "youth-flag-football": "Youth flag football officiating",
}

INDEXABLE = []  # filled by page(); used to write sitemap.xml and llms.txt

def head_seo(path, full_title, description, crumb_name=None):
    """Canonical, og:url and JSON-LD for every indexable page."""
    if path.endswith(".html"):
        return ""
    url = SITE + path
    page_node = {
        "@type": "WebPage",
        "@id": url + "#webpage",
        "url": url,
        "name": full_title,
        "description": description,
        "isPartOf": {"@id": SITE + "/#website"},
        "publisher": {"@id": SITE + "/#organization"},
    }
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
                              "areaServed": {"@type": "State", "name": "Colorado"}, "url": url})
        page_node["breadcrumb"] = {"@id": url + "#breadcrumb"}
        graph.append({"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]})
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

def page(path, title, description, active, content, extra_head=""):
    full_title = SEO_TITLES.get(path) or (HOME_TITLE if title == "Home" else f"{title} | Mile High Officials")
    if not path.endswith(".html") and "noindex" not in extra_head:
        INDEXABLE.append((path, full_title, description))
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
  <meta property="og:image" content="https://www.milehighofficials.com/assets/img/logo-mark-256.png">
  <meta property="og:type" content="website">
  <meta name="twitter:card" content="summary">
{head_seo(path, full_title, description, title)}  <link rel="icon" href="/assets/img/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/png" href="/assets/img/favicon.png">
  <link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Outfit:wght@500;600;700&family=Source+Sans+3:ital,wght@0,400;0,600;0,700;1,400&display=swap" onload="this.onload=null;this.rel='stylesheet'">
  <noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Outfit:wght@500;600;700&family=Source+Sans+3:ital,wght@0,400;0,600;0,700;1,400&display=swap"></noscript>
  <link rel="stylesheet" href="/assets/css/styles.css?v=seo1">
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
          <p>Mile High Officials Inc is a 501(c)(3) nonprofit that recruits, trains, mentors, and assigns sports officials for youth and amateur sports in Colorado, including football, soccer, volleyball, basketball, wrestling, baseball, and flag football.</p>
          <p class="footer-legal">501(c)(3) nonprofit · EIN 45-5183098</p>
        </div>
        <div class="footer-col">
          <h3>Quick links</h3>
          <a href="/">Home</a>
          <a href="/about-us/">About Us</a>
          <a href="/board-of-directors/">Board of Directors</a>
          <a href="/donate/">Donate</a>
          <a href="/privacy-policy/">Privacy Policy</a>
        </div>
        <div class="footer-col">
          <h3>Officials</h3>
          <a href="/apply/">Become an official</a>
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
        <div>© 2026 Mile High Officials Inc. Mile High Officials Inc is a 501(c)(3) nonprofit organization. EIN 45-5183098. Donations are tax-deductible to the extent allowed by law.</div>
        <div><a href="/privacy-policy/">Privacy Policy</a> · <a href="/contact-us/">Contact</a></div>
      </div>
    </div>
  </footer>
  <script src="/assets/js/main.js?v=np1"></script>
</body>
</html>
"""
    dest = ROOT / path.lstrip("/")
    if path.endswith("/"):
        dest = dest / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html)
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
        links = ", ".join(sport_link(x) for x in slugs[:-1]) + ", and " + sport_link(slugs[-1])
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

# ----- Pages -----

page("/", "Home",
     "Mile High Officials Inc is a 501(c)(3) nonprofit that recruits, trains, mentors, and assigns sports officials for youth and amateur sports in Colorado.",
     "/",
"""    <section class="hero">
      <div class="wrap hero-grid">
        <div>
          <p class="eyebrow">501(c)(3) nonprofit · Colorado</p>
          <h1>Growing the next generation of sports officials.</h1>
          <p class="lead">Mile High Officials Inc is a nonprofit that recruits, trains, mentors, and assigns sports officials for youth and amateur sports in Colorado. Our mission is to grow and develop the next generation of officials so youth games are safe and well run.</p>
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
          <div class="stat"><strong>Since 2008</strong><p>Serving Colorado with a focus on consistency, communication, and professionalism.</p></div>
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

    <section class="cta-band">
      <div class="wrap">
        <h2>Youth sports need more strong officials.</h2>
        <p>Become an official, or support the training and mentorship that prepare new officials for youth games across Colorado.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/apply/">Become an official</a>
          <a class="btn btn-secondary" href="/donate/">Support the mission</a>
        </div>
      </div>
    </section>
""", extra_head='<link rel="preload" as="image" href="/assets/img/hero-court.svg" type="image/svg+xml" fetchpriority="high">')

page("/about-us/", "About Us",
     "Mile High Officials Inc is a 501(c)(3) nonprofit (EIN 45-5183098) that recruits, trains, mentors, and assigns sports officials for youth and amateur sports in Colorado.",
     "/about-us/",
"""    <section class="page-hero">
      <div class="wrap">
        <p class="eyebrow">About Mile High Officials</p>
        <h1>Built for the game. Driven by standards.</h1>
        <p class="lead">Mile High Officials Inc is a 501(c)(3) nonprofit organization that recruits, trains, mentors, and assigns sports officials for youth and amateur sports in Colorado. Our mission is to grow and develop the next generation of sports officials so youth games are safe and well run.</p>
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
          <p>Program and assigning fees and charitable gifts support our mission of recruiting, training, and mentoring new sports officials. Donations are tax-deductible to the extent allowed by law. <a href="/donate/">Ways to give</a>.</p>
        </article>
        <div class="stats" style="margin-top:1.5rem">
          <div class="stat"><strong>Since 2008</strong><p>Serving Colorado with a focus on consistency, preparation, and reputation.</p></div>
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
              <li>Reliable assigning services built around consistency.</li>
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

    <section class="cta-band">
      <div class="wrap">
        <h2>Need officials who show up ready?</h2>
        <p>Mile High Officials is ready to discuss assigning services, answer questions, and support your organization with a dependable, professional officiating program.</p>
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
     "Meet the Mile High Officials board: Verne Harris, Josh Cochran, and Jon Sanders, leaders in officiating, education, and youth sports.",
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
          <h2>A board built around leadership and trust.</h2>
          <p>The Board of Directors highlights three leaders whose backgrounds speak directly to the sports officiating space.</p>
        </div>
        <div class="people">
          <article class="person">
            <h3>Verne Harris</h3>
            <div class="role">NCAA Men’s Basketball Official</div>
            <p>Brings high-level officiating credibility and direct insight into the standards, mechanics, judgment, and professionalism required in competitive basketball environments.</p>
          </article>
          <article class="person">
            <h3>Josh Cochran</h3>
            <div class="role">Executive Director, Stargate Charter School</div>
            <p>Offers an educational leadership perspective that aligns with youth development, organizational structure, and the importance of dependable support for student-athletes and school-based programs.</p>
          </article>
          <article class="person">
            <h3>Jon Sanders</h3>
            <div class="role">Founder/CEO, 50-Allstars</div>
            <p>Contributes sports business and program-building experience, helping connect operations, community relationships, and strategic growth within the youth sports space.</p>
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
     "Mile High Officials, a Colorado 501(c)(3) nonprofit, recruits, trains, and mentors youth sports referees, umpires, and officials. Find your path into officiating.",
     "/youth-sports-officials/",
"""    <section class="page-hero">
      <div class="wrap">
        """ + sport_nav("/youth-sports-officials/") + """
        <p class="eyebrow">Youth sports referee recruiting</p>
        <h1>There’s a nationwide shortage of youth sports referees.</h1>
        <p class="lead">Mile High Officials is recruiting youth sports referees, umpires, and officials across Colorado. If you love sports, want to give back, and are ready to lead with confidence, this is a real opportunity. Officials are paid for the games they work. There is no fee to join Mile High Officials as an official.</p>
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

    <section class="cta-band">
      <div class="wrap">
        <h2>Youth sports need more strong officials.</h2>
        <p>If you are ready to become a youth sports referee, youth sports umpire, or youth sports official in Colorado, contact Mile High Officials today and start the process.</p>
        <div class="actions">
          <a class="btn btn-primary" href="/contact-us/">Request more info</a>
          <a class="btn btn-secondary" href="mailto:admin@milehighofficials.com">Email admin@milehighofficials.com</a>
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
        desc="Mile High Officials is recruiting youth basketball officials and new basketball referees in Colorado. Get trained, get mentored, and stay in the game.",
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
        desc="Mile High Officials is recruiting youth soccer referees and soccer officials in Colorado who want to give back and stay connected to the sport.",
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
        desc="Mile High Officials is recruiting youth wrestling officials and wrestling referees in Colorado who can manage matches with discipline and composure.",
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
        desc="Mile High Officials is recruiting youth football officials and football referees in Colorado. Learn mechanics, crew communication, and game management.",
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
        desc="Mile High Officials is recruiting youth baseball umpires and baseball officials in Colorado. Train on mechanics, positioning, and professional communication.",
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
        desc="Become a youth volleyball official in Colorado. Mile High Officials is recruiting volleyball referees for the fall season. Get trained and mentored.",
        leads=[
            "Mile High Officials is recruiting youth volleyball officials, new volleyball referees, and experienced sports officials across Colorado who want to stay close to the game. Volleyball is a fall sport for MHO, and officials are paid for the games they work.",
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
        desc="Become a youth flag football referee in Colorado. Mile High Officials is recruiting flag football officials for the spring season.",
        leads=[
            "Mile High Officials is recruiting youth flag football officials, flag football referees, and game officials across Colorado. Youth flag football is a spring sport for MHO, and officials are paid for the games they work.",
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
          <p>Need {escape(meta['noun'])} for your league, school, or tournament? <a href="/contact-us/">Contact Mile High Officials</a> about assigning services.</p>
        </div>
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
        <p class="lead">There is no fee to join Mile High Officials as an official.</p>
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
{looking}{related_section(slug, bool(looking))}
    <section class="cta-band">
      <div class="wrap">
        <h2>{escape(s['band_title'])}</h2>
        <p>{escape(s['band_text'])}</p>
        <div class="actions">
          <a class="btn btn-primary" href="{primary_href}">{escape(s['band_primary'][0])}</a>
          <a class="btn btn-secondary" href="/contact-us/">Request more info</a>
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
        <p class="lead">Whether you want to become a youth sports official or need dependable assigning support for your organization, Mile High Officials is ready to connect.</p>
        <p class="lead">Email us directly at <a href="mailto:admin@milehighofficials.com">admin@milehighofficials.com</a>.</p>
        <div class="actions">
          <a class="btn btn-primary" href="tel:7204320354">Call 720-432-0354</a>
          <a class="btn btn-secondary" href="mailto:admin@milehighofficials.com?subject=Contact%20Mile%20High%20Officials">Email MHO</a>
        </div>
      </div>
    </section>

    <section class="section" style="padding-top:0">
      <div class="wrap contact-grid">
        <form class="form" id="contact-form" action="https://formsubmit.co/715cffcfd4b9afa81b063f18821de910" method="post" novalidate>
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
            <p>Serving youth and amateur sports across Colorado. Call or email us for organization contact details.</p>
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
            {"num": "02", "title": "Request services", "text": "Contact MHO if your league, tournament, or school needs dependable officials and organized assigning support."},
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
        <p class="lead">Mile High Officials recruits, trains, and mentors youth sports referees, umpires, and officials across Colorado. This short application takes about three minutes. New officials are welcome, we offer training, and there is no fee to join Mile High Officials as an official.</p>
        <p class="lead">Questions first? Call <a href="tel:{MHO_TEL}">{MHO_PHONE}</a> or email <a href="mailto:admin@milehighofficials.com">admin@milehighofficials.com</a>.</p>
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
     "Apply to become a youth sports referee, umpire, or official in Colorado with Mile High Officials. Basketball, wrestling, volleyball, football, soccer, baseball, and more.",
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

# ----- sitemap.xml, robots.txt, llms.txt (generated; do not hand-edit) -----
import datetime
LASTMOD = datetime.date.today().isoformat()
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for path, _t, _d in INDEXABLE:
    sm.append(f"  <url><loc>{SITE}{path}</loc><lastmod>{LASTMOD}</lastmod></url>")
sm.append("</urlset>")
(ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n")
print("wrote sitemap.xml", len(INDEXABLE), "urls")

(ROOT / "robots.txt").write_text(f"""User-agent: *
Allow: /
Disallow: /thank-you/
Disallow: /apply/thank-you/
Disallow: /api/

Sitemap: {SITE}/sitemap.xml
""")

def _llms_line(path, t, d):
    return f"- [{t.split(' | ')[0]}]({SITE}{path}): {d}"
_main = [x for x in INDEXABLE if not x[0].startswith("/youth-sports-officials/youth-") and x[0] != "/privacy-policy/"]
_sports = [x for x in INDEXABLE if x[0].startswith("/youth-sports-officials/youth-")]
_other = [x for x in INDEXABLE if x[0] == "/privacy-policy/"]
llms = f"""# Mile High Officials

> Mile High Officials Inc (MHO) is a Colorado 501(c)(3) nonprofit (EIN 45-5183098), founded in 2008 and based in Erie, Colorado. MHO recruits, trains, mentors, and assigns sports officials (referees and umpires) for youth and amateur sports across Colorado. There is no fee to join MHO as an official.

Key facts:
- Sports: basketball and wrestling (winter); football, soccer, and volleyball (fall); baseball, soccer, and youth flag football (spring). MHO does not assign softball.
- Who it serves: new and experienced officials who want to referee or umpire in Colorado, and leagues, schools, and tournaments that need officials and assigning services.
- How to become an official: apply online at {SITE}/apply/
- Contact: 720-432-0354, admin@milehighofficials.com
- Service area: Colorado.

## Main pages
""" + "\n".join(_llms_line(*x) for x in _main) + """

## Sports officiating pages
""" + "\n".join(_llms_line(*x) for x in _sports) + """

## Optional
""" + "\n".join(_llms_line(*x) for x in _other) + "\n"
(ROOT / "llms.txt").write_text(llms)
print("wrote llms.txt")

print("done")
