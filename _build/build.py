#!/usr/bin/env python3
"""Static site generator for brandregister.co.uk."""
import json, os, re, shutil, html
from datetime import date
from classes import CLASSES

SITE = "https://brandregister.co.uk"
OUT = os.path.join(os.path.dirname(__file__), "..")
TODAY = date.today().isoformat()
BRAND = "Brand Register"
EMAIL = "hello@brandregister.co.uk"
FORM_TO = "sat@installsmart.ai"

# Prices in GBP
P_FILING = 299      # one class, includes £205 UKIPO fee
P_CLASS = 85        # each extra class, includes £60 UKIPO fee
P_SEARCH = 99
P_RESPONSE = 249
P_WATCH = 24        # per month
UKIPO = 205
UKIPO_CLASS = 60

pages = []  # (path, priority)

CSS = """
:root{--navy:#0f2a44;--ink:#1d2733;--muted:#5b6876;--line:#e3e8ee;--bg:#f6f8fa;--accent:#1f8a70;--accent2:#e8f5f0;--warn:#fff7e6}
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;color:var(--ink);line-height:1.6;font-size:17px;background:#fff}
a{color:var(--accent)}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px}
header.site{border-bottom:1px solid var(--line);background:#fff;position:sticky;top:0;z-index:5}
header.site .wrap{display:flex;align-items:center;justify-content:space-between;height:64px;gap:16px}
.logo{font-weight:800;color:var(--navy);text-decoration:none;font-size:20px;letter-spacing:-.3px}
.logo span{color:var(--accent)}
nav.main a{color:var(--ink);text-decoration:none;margin-left:18px;font-size:15px}
nav.main a.cta{background:var(--accent);color:#fff;padding:9px 16px;border-radius:8px;font-weight:600}
@media(max-width:760px){nav.main a:not(.cta){display:none}}
.hero{background:linear-gradient(180deg,#f2f7fb,#fff);padding:64px 0 40px}
.hero h1{font-size:44px;line-height:1.15;color:var(--navy);margin:0 0 16px;letter-spacing:-.8px}
.hero p.lead{font-size:20px;color:var(--muted);max-width:680px;margin:0 0 24px}
@media(max-width:760px){.hero h1{font-size:32px}}
.btn{display:inline-block;background:var(--accent);color:#fff;text-decoration:none;padding:14px 22px;border-radius:10px;font-weight:700;border:0;font-size:17px;cursor:pointer}
.btn.alt{background:#fff;color:var(--navy);border:1px solid var(--line)}
.btns a{margin:0 10px 10px 0}
.ticks{list-style:none;padding:0;margin:18px 0}
.ticks li{padding-left:28px;position:relative;margin:6px 0}
.ticks li:before{content:"✓";position:absolute;left:0;color:var(--accent);font-weight:800}
section{padding:44px 0}
section.alt{background:var(--bg)}
h2{color:var(--navy);font-size:30px;line-height:1.2;margin:0 0 14px;letter-spacing:-.4px}
h3{color:var(--navy);margin:22px 0 8px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:18px}
.card{border:1px solid var(--line);border-radius:14px;padding:22px;background:#fff}
.card h3{margin-top:0}
.price{font-size:38px;font-weight:800;color:var(--navy)}
.price small{font-size:15px;color:var(--muted);font-weight:500}
.card.feature{border:2px solid var(--accent)}
.badge{display:inline-block;background:var(--accent2);color:var(--accent);font-size:13px;font-weight:700;padding:3px 10px;border-radius:20px}
table{border-collapse:collapse;width:100%;margin:14px 0;font-size:16px}
th,td{border:1px solid var(--line);padding:10px 12px;text-align:left;vertical-align:top}
th{background:var(--bg)}
.answer{background:var(--accent2);border-left:4px solid var(--accent);padding:14px 18px;border-radius:6px;margin:16px 0}
.note{background:var(--warn);border-left:4px solid #e0a100;padding:12px 16px;border-radius:6px;margin:16px 0;font-size:16px}
.crumbs{font-size:14px;color:var(--muted);margin:18px 0 0}
.crumbs a{color:var(--muted)}
article{max-width:760px}
article h1{color:var(--navy);font-size:36px;line-height:1.2;margin:10px 0 12px;letter-spacing:-.5px}
details{border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin:10px 0;background:#fff}
summary{font-weight:700;cursor:pointer;color:var(--navy)}
form .row{margin:0 0 16px}
form label{display:block;font-weight:600;margin:0 0 6px}
form .hint{font-size:14px;color:var(--muted);margin:-2px 0 6px}
input[type=text],input[type=email],input[type=tel],input[type=url],select,textarea{width:100%;padding:11px 12px;border:1px solid #c9d2dc;border-radius:8px;font-size:16px;font-family:inherit}
textarea{min-height:110px}
.radio label{font-weight:400;display:block;margin:4px 0}
.classlist{columns:3;column-gap:24px;padding:0;list-style:none}
.classlist li{margin:4px 0;break-inside:avoid}
@media(max-width:760px){.classlist{columns:1}}
footer.site{background:var(--navy);color:#c8d3de;padding:40px 0 30px;margin-top:40px;font-size:15px}
footer.site a{color:#fff;text-decoration:none}
footer.site .cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:20px}
footer.site h4{color:#fff;margin:0 0 8px}
footer.site ul{list-style:none;padding:0;margin:0}
footer.site li{margin:4px 0}
.small{font-size:14px;color:var(--muted)}
footer .small{color:#9fb0c1;margin-top:24px}
"""

NAV = """<header class="site"><div class="wrap"><a class="logo" href="/">Brand<span>Register</span></a>
<nav class="main"><a href="/trade-mark-registration/">Registration</a><a href="/trade-mark-search/">Free check</a><a href="/trade-mark-classes/">Classes</a><a href="/pricing/">Pricing</a><a href="/guides/">Guides</a><a class="cta" href="/start/">Start now</a></nav></div></header>"""

FOOT = f"""<footer class="site"><div class="wrap"><div class="cols">
<div><h4>Services</h4><ul><li><a href="/trade-mark-registration/">UK trade mark registration</a></li><li><a href="/trade-mark-search/">Free trade mark check</a></li><li><a href="/clearance-search-report/">Clearance search report</a></li><li><a href="/examination-report-response/">Examination report response</a></li><li><a href="/trade-mark-watch/">Trade mark watch</a></li></ul></div>
<div><h4>Help</h4><ul><li><a href="/pricing/">Pricing</a></li><li><a href="/trade-mark-classes/">Trade mark classes</a></li><li><a href="/guides/">Guides</a></li><li><a href="/faq/">FAQs</a></li><li><a href="/contact/">Contact</a></li></ul></div>
<div><h4>Company</h4><ul><li><a href="/about/">About us</a></li><li><a href="/terms/">Terms</a></li><li><a href="/privacy/">Privacy</a></li></ul></div>
</div>
<p class="small">Brand Register is a trading name of InstallSmart AI Ltd, registered in England and Wales. We are an online trade mark filing service. We are not a law firm, we are not chartered trade mark attorneys and we are not the UK Intellectual Property Office. Official fees are paid to the UKIPO on your behalf.</p>
<p class="small">© {date.today().year} Brand Register</p></div></footer>"""

ORG = {"@type": "Organization", "@id": SITE + "/#org", "name": BRAND, "url": SITE + "/",
       "email": EMAIL, "parentOrganization": {"@type": "Organization", "name": "InstallSmart AI Ltd"},
       "areaServed": "GB", "description": "Online UK trade mark filing service with fixed fees that include the UKIPO filing fee."}


def esc(s):
    return html.escape(s, quote=True)


def page(path, title, desc, body, schema=None, priority=0.7, noindex=False, crumbs=None):
    graph = [ORG, {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": BRAND, "publisher": {"@id": SITE + "/#org"}}]
    if crumbs:
        items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"}]
        for i, (n, u) in enumerate(crumbs, start=2):
            items.append({"@type": "ListItem", "position": i, "name": n, "item": SITE + u})
        graph.append({"@type": "BreadcrumbList", "itemListElement": items})
    if schema:
        graph.extend(schema if isinstance(schema, list) else [schema])
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    crumb_html = ""
    if crumbs:
        parts = ['<a href="/">Home</a>'] + [f'<a href="{u}">{esc(n)}</a>' for n, u in crumbs[:-1]] + [esc(crumbs[-1][0])]
        crumb_html = '<div class="wrap"><p class="crumbs">' + " › ".join(parts) + "</p></div>"
    robots = '<meta name="robots" content="noindex,follow">' if noindex else '<meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large">'
    doc = f"""<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}{path}">{robots}
<meta property="og:type" content="website"><meta property="og:site_name" content="{BRAND}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{SITE}{path}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/site.css">
<script type="application/ld+json">{ld}</script></head>
<body>{NAV}{crumb_html}{body}{FOOT}</body></html>"""
    d = os.path.join(OUT, path.strip("/"))
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.html"), "w") as f:
        f.write(doc)
    if not noindex:
        pages.append((path, priority))


def faq_schema(qas):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in qas]}


def faq_html(qas):
    return "".join(f"<details><summary>{esc(q)}</summary><p>{a}</p></details>" for q, a in qas)


def service_schema(name, desc, price, url):
    return {"@type": "Service", "name": name, "description": desc, "provider": {"@id": SITE + "/#org"}, "areaServed": "GB",
            "url": SITE + url, "offers": {"@type": "Offer", "price": str(price), "priceCurrency": "GBP", "url": SITE + "/start/"}}


# ---------------------------------------------------------------- shared blocks
PRICE_CARDS = f"""<div class="grid">
<div class="card feature"><span class="badge">Most popular</span><h3>Trade mark filing</h3><div class="price">£{P_FILING} <small>all in, one class</small></div>
<ul class="ticks"><li>£{UKIPO} UKIPO fee included</li><li>Register search before filing</li><li>Class selection and wording drafted for you</li><li>Filed online with the UKIPO</li><li>Updates until registration</li></ul>
<p class="small">Extra classes £{P_CLASS} each (includes the £{UKIPO_CLASS} UKIPO class fee).</p><a class="btn" href="/start/">Start your application</a></div>
<div class="card"><h3>Clearance search report</h3><div class="price">£{P_SEARCH}</div><ul class="ticks"><li>UK register and EU marks with UK effect</li><li>Companies House and web check</li><li>Written PDF report with a clear risk rating</li></ul><a class="btn alt" href="/clearance-search-report/">Find out more</a></div>
<div class="card"><h3>Examination report response</h3><div class="price">£{P_RESPONSE}</div><ul class="ticks"><li>For objections raised by the UKIPO</li><li>Written response or amended specification</li><li>Fixed fee, no hourly billing</li></ul><a class="btn alt" href="/examination-report-response/">Find out more</a></div>
<div class="card"><h3>Trade mark watch</h3><div class="price">£{P_WATCH} <small>a month</small></div><ul class="ticks"><li>New UK filings similar to yours</li><li>Companies House and marketplace checks</li><li>Email alert in time to oppose</li></ul><a class="btn alt" href="/trade-mark-watch/">Find out more</a></div>
</div>"""

COMPARE = f"""<table><tr><th>Route</th><th>Typical total for one class</th><th>What you get</th></tr>
<tr><td>File it yourself on GOV.UK</td><td>£{UKIPO}</td><td>The official fee only. You choose classes and write the specification yourself.</td></tr>
<tr><td><strong>Brand Register</strong></td><td><strong>£{P_FILING} all in</strong></td><td>Search, class advice, specification drafting, filing and updates. UKIPO fee included.</td></tr>
<tr><td>Other online filing services</td><td>£390 to £490 all in</td><td>Similar filing services, priced from published rates checked in December 2026.</td></tr>
<tr><td>Solicitor or trade mark attorney</td><td>£600 to £1,000 plus</td><td>Full legal advice. Worth it for disputes, oppositions or large portfolios.</td></tr></table>"""

STEPS = """<div class="grid">
<div class="card"><h3>1. Tell us about your brand</h3><p>Answer a short online form. Most people finish it in about ten minutes.</p></div>
<div class="card"><h3>2. We search and draft</h3><p>We check the register for conflicts, pick your classes and write the goods and services wording.</p></div>
<div class="card"><h3>3. You approve, we file</h3><p>You see the application before it goes in. We file it with the UKIPO and send you the filing receipt.</p></div>
<div class="card"><h3>4. Registration</h3><p>We keep you updated through examination and the two month opposition period until your certificate arrives.</p></div>
</div>"""

# ---------------------------------------------------------------- home
home_faq = [
    ("How much does it cost to register a trade mark in the UK?", f"The UKIPO charges £{UKIPO} to apply online for one class and £{UKIPO_CLASS} for each extra class. Brand Register charges £{P_FILING} all in for one class, which includes the £{UKIPO} official fee, the search, the class advice and the drafting."),
    ("How long does a UK trade mark take?", "If nobody objects, most UK trade marks register in about three to four months from filing. The UKIPO examines the application first, then publishes it for a two month opposition period."),
    ("Do I need a lawyer to register a trade mark?", "No. Anyone can file a UK trade mark application. Most applications fail or get weaker because of the wrong class or poor wording, which is the part we do for you. For disputes and oppositions we recommend a chartered trade mark attorney."),
    ("Is registering my company name the same as a trade mark?", "No. Registering a company at Companies House only stops someone using an identical company name. It gives you no rights over the brand name in trade. A registered trade mark does."),
]
page("/", "UK Trade Mark Registration £299 All In | Brand Register",
     f"Register a UK trade mark online for £{P_FILING} all in, including the £{UKIPO} UKIPO fee. Search, class advice and specification drafting included. Free trade mark check.",
     f"""<div class="hero"><div class="wrap"><h1>Register your UK trade mark for £{P_FILING}, official fee included</h1>
<p class="lead">We search the register, pick the right classes, write your specification and file it with the UK Intellectual Property Office. One fixed price, no surprises.</p>
<div class="btns"><a class="btn" href="/start/">Start your application</a><a class="btn alt" href="/trade-mark-search/">Free trade mark check</a></div>
<ul class="ticks"><li>£{UKIPO} UKIPO fee included in the price</li><li>Your application checked by a person before filing</li><li>Protects your name or logo across England, Scotland, Wales and Northern Ireland</li></ul></div></div>
<section><div class="wrap"><div class="answer"><strong>Quick answer:</strong> a UK trade mark costs £{UKIPO} in official fees for one class if you file it yourself. With Brand Register it costs £{P_FILING} in total, including that fee, the search and the drafting. Most marks register in three to four months if nobody objects.</div></div></section>
<section class="alt"><div class="wrap"><h2>How it works</h2>{STEPS}</div></section>
<section><div class="wrap"><h2>Simple, fixed prices</h2>{PRICE_CARDS}</div></section>
<section class="alt"><div class="wrap"><h2>How we compare</h2>{COMPARE}<p class="small">Competitor prices are from their own websites and adverts, checked in December 2026. They can change.</p></div></section>
<section><div class="wrap"><h2>Why a trade mark matters</h2><div class="grid">
<div class="card"><h3>Stop copycats</h3><p>A registered mark gives you the exclusive right to use your brand for the goods and services you register. You can act against anyone using something confusingly similar.</p></div>
<div class="card"><h3>Marketplaces need it</h3><p>Amazon Brand Registry and similar programmes ask for a registered or pending trade mark before they give you brand tools.</p></div>
<div class="card"><h3>It adds value</h3><p>A trade mark is property. You can sell it, license it or use it to show investors that your brand is protected.</p></div>
</div></div></section>
<section class="alt"><div class="wrap"><h2>Common questions</h2>{faq_html(home_faq)}<p><a href="/faq/">See all FAQs</a></p></div></section>
<section><div class="wrap"><h2>Ready to protect your brand?</h2><p>It takes about ten minutes to tell us what you need.</p><a class="btn" href="/start/">Start your application</a></div></section>""",
     schema=[faq_schema(home_faq), service_schema("UK trade mark registration", "Search, class selection, specification drafting and filing of a UK trade mark application, UKIPO fee included.", P_FILING, "/trade-mark-registration/")],
     priority=1.0)

# ---------------------------------------------------------------- registration
reg_faq = [
    ("What can I register as a trade mark?", "Words, logos, slogans, colours, sounds and combinations of these, as long as they identify your business and are not descriptive of what you sell."),
    ("Should I register my name or my logo first?", "If budget allows only one, register the name as a word mark. It protects the name in any font or style. A logo mark protects that specific design."),
    ("How many classes do I need?", "Most small businesses need one to three classes. We look at what you sell now and what you plan to sell soon, then advise on the classes that matter."),
    ("Who owns the trade mark?", "You do. The application is filed in your name or your company’s name. We are only the filing service."),
    ("What happens if the UKIPO objects?", f"You get an examination report. We tell you what it means and your options. If a written response is needed, we offer it for a fixed £{P_RESPONSE}."),
]
page("/trade-mark-registration/", "Register a Trade Mark in the UK | £299 All In | Brand Register",
     f"Fixed fee UK trade mark registration for £{P_FILING} including the £{UKIPO} UKIPO fee. Search, class selection, specification drafting and filing handled for you.",
     f"""<div class="wrap"><article><h1>UK trade mark registration</h1>
<div class="answer">We file your UK trade mark application with the UKIPO for <strong>£{P_FILING} all in</strong> for one class. That includes the £{UKIPO} official fee. Each extra class is £{P_CLASS}, including the £{UKIPO_CLASS} official class fee.</div>
<h2>What’s included</h2><ul class="ticks"><li>A search of the UK register for identical and similar marks</li><li>Advice on which classes cover your goods and services</li><li>A goods and services specification written in UKIPO-approved terms</li><li>Online filing with the UKIPO and your filing receipt</li><li>Updates at examination, publication and registration</li><li>Your registration certificate sent to you</li></ul>
<h2>Why the wording matters</h2><p>The specification is the list of goods and services your mark covers. Too narrow and it won’t protect what you actually sell. Too broad and it can be attacked for non-use after five years or draw objections from earlier mark owners. Getting this right is most of the value of using a filing service.</p>
<h2>What you’ll need</h2><ul><li>The name or logo you want to protect</li><li>The owner’s name and address (you or your company)</li><li>A description of what you sell or plan to sell</li></ul>
<p class="note">Your name and address appear on the public register. If you don’t want your home address shown, give us a business address or PO box.</p>
<h2>The process</h2>{STEPS}
<h2>Questions</h2>{faq_html(reg_faq)}
<p><a class="btn" href="/start/">Start your application</a></p></article></div>""",
     schema=[faq_schema(reg_faq), service_schema("UK trade mark registration", "Fixed fee UK trade mark filing including the UKIPO fee.", P_FILING, "/trade-mark-registration/")],
     crumbs=[("Trade mark registration", "/trade-mark-registration/")], priority=0.9)

# ---------------------------------------------------------------- free check
page("/trade-mark-search/", "Free UK Trade Mark Check | Brand Register",
     "Get a free check of your brand name against the UK trade mark register. A person reviews it and emails you the result, usually within one working day.",
     f"""<div class="wrap"><article><h1>Free UK trade mark check</h1>
<div class="answer">Tell us the name you want to protect and what you sell. We check it against the UK register and email you a plain English result, usually within one working day. No payment, no obligation.</div>
<form action="https://formsubmit.co/{FORM_TO}" method="POST">
<input type="hidden" name="_subject" value="Brand Register: free trade mark check"><input type="hidden" name="_next" value="{SITE}/thanks/check/"><input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false"><input type="text" name="_honey" style="display:none">
<div class="row"><label for="mark">Name or brand to check</label><input type="text" id="mark" name="Mark" required></div>
<div class="row"><label for="what">What do you sell or plan to sell?</label><textarea id="what" name="Goods and services" required></textarea></div>
<div class="row"><label for="name">Your name</label><input type="text" id="name" name="Name" required></div>
<div class="row"><label for="email">Email</label><input type="email" id="email" name="email" required></div>
<button class="btn" type="submit">Get my free check</button></form>
<h2>What the free check covers</h2><p>We look for identical and close matches on the UK register in the classes that fit your business. It is a quick screen, not a full clearance search. For a deeper look, including similar sounding marks, EU marks with UK effect, Companies House and the web, order a <a href="/clearance-search-report/">clearance search report</a>.</p>
<h2>Search the register yourself</h2><p>You can also search the official register free on GOV.UK using the <a href="https://www.gov.uk/search-for-trademark" rel="noopener">search for a trade mark</a> service. Remember to check similar spellings and sounds, not just exact matches.</p></article></div>""",
     crumbs=[("Free trade mark check", "/trade-mark-search/")], priority=0.9)

# ---------------------------------------------------------------- clearance report
page("/clearance-search-report/", f"Trade Mark Clearance Search Report £{P_SEARCH} | Brand Register",
     f"A written trade mark clearance report for £{P_SEARCH}. We search the UK register, EU marks with UK effect, Companies House and the web for conflicts before you file.",
     f"""<div class="wrap"><article><h1>Trade mark clearance search report</h1>
<div class="answer">For <strong>£{P_SEARCH}</strong> we search for anything that could block or challenge your mark and send you a written PDF report with a clear risk rating.</div>
<h2>What we search</h2><ul class="ticks"><li>UK registered and pending marks, including similar spellings and sounds</li><li>Comparable UK marks created from EU registrations after Brexit</li><li>International registrations designating the UK</li><li>Companies House names</li><li>Web, social handles and marketplaces for unregistered use</li></ul>
<h2>Why search before filing</h2><p>The UKIPO tells earlier mark owners about your application. They can then oppose it. Application fees are not refunded if that happens. A search costs less than a failed application and far less than a rebrand.</p>
<p><a class="btn" href="/start/?service=search">Order a search report</a></p></article></div>""",
     schema=service_schema("Trade mark clearance search report", "Written clearance search of UK and comparable marks, Companies House and the web.", P_SEARCH, "/clearance-search-report/"),
     crumbs=[("Clearance search report", "/clearance-search-report/")], priority=0.8)

# ---------------------------------------------------------------- response
page("/examination-report-response/", f"UKIPO Examination Report Response £{P_RESPONSE} | Brand Register",
     f"Received a UKIPO examination report or objection? We prepare a fixed fee response for £{P_RESPONSE}, from amending your specification to written arguments.",
     f"""<div class="wrap"><article><h1>UKIPO examination report response</h1>
<div class="answer">If the UKIPO raises an objection to your trade mark application, we prepare and file a response for a fixed <strong>£{P_RESPONSE}</strong>. That works whether we filed your application or not.</div>
<h2>Common objections</h2><ul><li><strong>Descriptive or not distinctive:</strong> the examiner thinks the mark describes the goods or services.</li><li><strong>Unclear specification:</strong> terms that are too vague or in the wrong class.</li><li><strong>Earlier marks notified:</strong> the UKIPO found similar marks and will tell their owners.</li></ul>
<h2>What we do</h2><ul class="ticks"><li>Read the report and explain your options in plain English</li><li>Amend the specification where that solves the problem</li><li>Write arguments or submit evidence of use where needed</li><li>File the response before the deadline</li></ul>
<p class="note">Deadlines in examination reports are strict, usually two months. Send us the report as soon as it arrives.</p>
<p><a class="btn" href="/contact/">Send us your report</a></p></article></div>""",
     schema=service_schema("UKIPO examination report response", "Fixed fee response to UKIPO trade mark objections.", P_RESPONSE, "/examination-report-response/"),
     crumbs=[("Examination report response", "/examination-report-response/")], priority=0.8)

# ---------------------------------------------------------------- watch
page("/trade-mark-watch/", f"Trade Mark Watch Service £{P_WATCH} a Month | Brand Register",
     f"Trade mark watching for £{P_WATCH} a month. We alert you to new UK filings, company names and marketplace listings similar to your brand while there is still time to act.",
     f"""<div class="wrap"><article><h1>Trade mark watch</h1>
<div class="answer">For <strong>£{P_WATCH} a month</strong> we watch for new trade mark applications, company names and online listings that look or sound like your brand. You get an email alert while there is still time to oppose. Cancel any time.</div>
<h2>Why watch?</h2><p>The UKIPO may tell you about some later applications that look like yours, but it does not watch Companies House, marketplaces or the web for you. Spotting copycats is the owner’s job. The opposition window on a new application is just two months, extendable to three.</p>
<h2>What we watch</h2><ul class="ticks"><li>New UK trade mark applications in your classes and related ones</li><li>New Companies House registrations</li><li>Amazon, Etsy and eBay listings using your name</li><li>New domain names containing your mark</li></ul>
<p><a class="btn" href="/start/?service=watch">Start watching</a></p></article></div>""",
     schema=service_schema("Trade mark watch", "Monthly watch of new UK filings, company names and marketplace listings similar to your mark.", P_WATCH, "/trade-mark-watch/"),
     crumbs=[("Trade mark watch", "/trade-mark-watch/")], priority=0.8)

# ---------------------------------------------------------------- pricing
price_faq = [
    ("Are there any hidden fees?", f"No. The filing price includes the £{UKIPO} UKIPO fee for one class. The only extra is £{P_CLASS} for each additional class, which includes the £{UKIPO_CLASS} official class fee."),
    ("Do you charge VAT?", "Our prices are shown in full. The UKIPO fee is not subject to VAT."),
    ("Is the fee refundable?", "If we find a serious conflict before filing and you decide not to go ahead, we refund the UKIPO fee and keep a £49 search fee. Once the application is filed, the official fee cannot be refunded by the UKIPO."),
    ("What about renewal?", "UK trade marks last ten years. The UKIPO charges £245 to renew online for one class plus £60 per extra class. We remind you before it is due."),
]
page("/pricing/", "Trade Mark Registration Prices | Brand Register",
     f"Clear UK trade mark prices: £{P_FILING} all in for one class including the UKIPO fee, £{P_CLASS} per extra class, £{P_SEARCH} clearance reports and £{P_WATCH} a month watching.",
     f"""<div class="wrap"><article><h1>Pricing</h1><div class="answer">£{P_FILING} all in for one class, including the £{UKIPO} UKIPO fee. £{P_CLASS} for each extra class, including the £{UKIPO_CLASS} UKIPO class fee.</div></article></div>
<section><div class="wrap">{PRICE_CARDS}</div></section>
<section class="alt"><div class="wrap"><h2>Price examples</h2><table><tr><th>Classes</th><th>UKIPO fees</th><th>Our service</th><th>You pay</th></tr>
<tr><td>1</td><td>£205</td><td>£94</td><td><strong>£299</strong></td></tr>
<tr><td>2</td><td>£265</td><td>£119</td><td><strong>£384</strong></td></tr>
<tr><td>3</td><td>£325</td><td>£144</td><td><strong>£469</strong></td></tr></table>
<h2>Compared with other routes</h2>{COMPARE}</div></section>
<section><div class="wrap"><h2>Pricing questions</h2>{faq_html(price_faq)}</div></section>""",
     schema=faq_schema(price_faq), crumbs=[("Pricing", "/pricing/")], priority=0.9)

# ---------------------------------------------------------------- classes index + pages
items = "".join(f'<li><a href="/trade-mark-classes/class-{n}/">Class {n}: {esc(name)}</a></li>' for n, name, *_ in CLASSES)
cls_faq = [
    ("What is a trade mark class?", "The UK uses the international Nice Classification, which splits all goods and services into 45 classes. Classes 1 to 34 are goods and 35 to 45 are services. You choose the classes your mark should cover when you apply."),
    ("Does each class cost extra?", f"Yes. The UKIPO charges £{UKIPO} for the first class and £{UKIPO_CLASS} for each extra class. With us, extra classes are £{P_CLASS} each including that fee."),
    ("Can I add a class later?", "No. You cannot add classes to an application once it is filed. You would need a new application, so it pays to get the classes right first time."),
]
page("/trade-mark-classes/", "UK Trade Mark Classes Explained (All 45) | Brand Register",
     "All 45 UK trade mark classes explained in plain English, with examples of what each class covers and the classes businesses commonly need together.",
     f"""<div class="wrap"><article><h1>UK trade mark classes</h1><div class="answer">Every UK trade mark is registered for specific classes of goods or services. There are 45 classes: 1 to 34 cover goods and 35 to 45 cover services. You pay the UKIPO for each class you choose.</div></article>
<ul class="classlist">{items}</ul>
<h2>Classes questions</h2>{faq_html(cls_faq)}
<p>Not sure which classes you need? Our <a href="/trade-mark-search/">free check</a> includes a class suggestion.</p></div>""",
     schema=faq_schema(cls_faq), crumbs=[("Trade mark classes", "/trade-mark-classes/")], priority=0.9)

byn = {c[0]: c for c in CLASSES}
for n, name, summary, examples, who, note, related in CLASSES:
    kind = "goods" if n <= 34 else "services"
    rel = "".join(f'<li><a href="/trade-mark-classes/class-{r}/">Class {r}: {esc(byn[r][1])}</a></li>' for r in related)
    ex = "".join(f"<li>{esc(e)}</li>" for e in examples)
    q = [(f"What does trade mark class {n} cover?", f"Class {n} covers {kind}: {summary[0].lower()}{summary[1:]}"),
         (f"How much does it cost to register a trade mark in class {n}?", f"The UKIPO fee is £{UKIPO} if class {n} is your only class, or £{UKIPO_CLASS} if it is an extra class. With Brand Register it is £{P_FILING} all in as your first class or £{P_CLASS} as an extra class."),
         (f"Which classes go with class {n}?", "Businesses that file in class " + str(n) + " often also need " + ", ".join(f"class {r}" for r in related[:-1]) + (" or " if len(related) > 1 else "") + f"class {related[-1]}, depending on what they sell.")]
    prev_link = f'<a href="/trade-mark-classes/class-{n-1}/">‹ Class {n-1}</a>' if n > 1 else ""
    next_link = f'<a href="/trade-mark-classes/class-{n+1}/">Class {n+1} ›</a>' if n < 45 else ""
    page(f"/trade-mark-classes/class-{n}/", f"Trade Mark Class {n}: {name} | What It Covers | Brand Register",
         f"Trade mark class {n} covers {name.lower()}. See examples, the businesses that need it, related classes and the cost to register a UK trade mark in class {n}.",
         f"""<div class="wrap"><article><h1>Trade mark class {n}: {esc(name)}</h1>
<div class="answer">Class {n} is a {kind} class. It covers {esc(summary[0].lower() + summary[1:])}</div>
<h2>Examples of class {n} {kind}</h2><ul class="ticks">{ex}</ul>
<h2>Who usually needs class {n}</h2><p>{esc(who)}</p>
<h2>Watch out for</h2><p class="note">{esc(note)}</p>
<h2>Related classes</h2><ul>{rel}</ul>
<h2>Cost to register in class {n}</h2><p>£{P_FILING} all in if class {n} is your only class, including the £{UKIPO} UKIPO fee. £{P_CLASS} if you add it as an extra class.</p>
<h2>Questions</h2>{faq_html(q)}
<p><a class="btn" href="/start/">Register in class {n}</a> <a class="btn alt" href="/trade-mark-search/">Free check first</a></p>
<p>{prev_link} &nbsp; <a href="/trade-mark-classes/">All classes</a> &nbsp; {next_link}</p></article></div>""",
         schema=faq_schema(q), crumbs=[("Trade mark classes", "/trade-mark-classes/"), (f"Class {n}", f"/trade-mark-classes/class-{n}/")], priority=0.6)

# ---------------------------------------------------------------- guides
GUIDES = []

def guide(slug, title, h1, desc, answer, body, qas):
    GUIDES.append((slug, h1, desc))
    art = {"@type": "Article", "headline": h1, "description": desc, "datePublished": TODAY, "dateModified": TODAY,
           "author": {"@type": "Organization", "name": BRAND}, "publisher": {"@id": SITE + "/#org"}, "mainEntityOfPage": SITE + f"/guides/{slug}/"}
    page(f"/guides/{slug}/", title, desc,
         f"""<div class="wrap"><article><h1>{esc(h1)}</h1><p class="small">Updated {date.today().strftime('%-d %B %Y')}</p>
<div class="answer"><strong>Short answer:</strong> {answer}</div>{body}<h2>Questions</h2>{faq_html(qas)}
<p><a class="btn" href="/start/">Register your trade mark</a> <a class="btn alt" href="/trade-mark-search/">Free check</a></p></article></div>""",
         schema=[art, faq_schema(qas)], crumbs=[("Guides", "/guides/"), (h1, f"/guides/{slug}/")], priority=0.8)

guide("trade-mark-cost-uk", "How Much Does a UK Trade Mark Cost in 2026? | Brand Register",
      "How much does a UK trade mark cost in 2026?",
      "Current UKIPO trade mark fees for 2026: £205 online for one class, £60 per extra class, Right Start £125 plus £125, paper £250 and renewal £245. Plus what filing services charge.",
      f"£{UKIPO} to file online for one class and £{UKIPO_CLASS} for each extra class, paid to the UKIPO. Filing services add their own fee on top. Brand Register charges £{P_FILING} all in for one class.",
      f"""<h2>Official UKIPO fees (from 1 April 2026)</h2><table><tr><th>Fee</th><th>Amount</th></tr>
<tr><td>Standard online application, one class</td><td>£205</td></tr><tr><td>Each extra class</td><td>£60</td></tr>
<tr><td>Right Start, first payment</td><td>£125 plus £30 per extra class</td></tr><tr><td>Right Start, second payment</td><td>£125 plus £30 per extra class</td></tr>
<tr><td>Paper application, one class</td><td>£250</td></tr><tr><td>Series of marks, each version after the second</td><td>£60</td></tr>
<tr><td>Renewal online, one class</td><td>£245</td></tr><tr><td>Renewal, each extra class</td><td>£60</td></tr></table>
<p class="small">Source: GOV.UK trade mark fees, updated for April 2026.</p>
<h2>What filing services charge</h2>{COMPARE}
<h2>Ways to keep the cost down</h2><ul><li>Choose only the classes you really trade in. Every extra class adds £60 in official fees.</li><li>Register the name as a word mark first. It covers the name in any style.</li><li>Search before you file. Official fees are not refunded if your application fails.</li></ul>""",
      [("Is the UKIPO fee refundable?", "No. Once an application is filed, the official fee is not refunded even if the application is refused or opposed. Right Start lets you pay half first and see the examination result before paying the rest."),
       ("Do I pay VAT on UKIPO fees?", "No. Official UKIPO fees are not subject to VAT."),
       ("How much is it to renew a UK trade mark?", "£245 online for one class plus £60 for each extra class, every ten years.")])

guide("right-start-vs-standard", "Right Start vs Standard Trade Mark Application | Brand Register",
      "Right Start vs standard trade mark application: which is better?",
      "Right Start lets you pay £125 upfront and see the UKIPO’s examination result before paying the second £125. Compare it with the £205 standard online application.",
      "Standard costs £205 for one class, paid at once. Right Start costs £250 in total, paid as £125 upfront and £125 within 28 days of the examination report if you want to continue. Right Start costs £45 more but you can stop after the first payment.",
      """<h2>Side by side</h2><table><tr><th></th><th>Standard (online)</th><th>Right Start (online)</th></tr>
<tr><td>Fee for one class</td><td>£205</td><td>£125 + £125 = £250</td></tr><tr><td>Each extra class</td><td>£60</td><td>£30 + £30 = £60</td></tr>
<tr><td>When you pay</td><td>All on filing</td><td>Half on filing, half after the examination report</td></tr>
<tr><td>Best for</td><td>Marks you have searched and are confident about</td><td>Marks with some risk of a distinctiveness objection</td></tr></table>
<h2>When Right Start makes sense</h2><p>If your mark is close to describing what you sell, the examiner may object. Right Start lets you find out for £125 and walk away without paying the rest. If you have searched properly and your mark is distinctive, standard filing is cheaper.</p>
<h2>What we use</h2><p>Our £299 price uses the standard online application. If we think your mark is borderline, we will tell you before filing and talk you through Right Start.</p>""",
      [("How long do I have to pay the second Right Start fee?", "28 days from the examination report."),
       ("Does Right Start make registration more likely?", "No. The examination is the same. It only changes when you pay.")])

guide("how-long-does-a-trade-mark-take", "How Long Does It Take to Register a UK Trade Mark? | Brand Register",
      "How long does it take to register a UK trade mark?",
      "A UK trade mark usually registers in three to four months if nobody objects. See each stage: examination, publication, the two month opposition period and registration.",
      "About three to four months from filing if there are no objections or oppositions. Objections or an opposition can add months, sometimes over a year.",
      """<h2>The timeline</h2><table><tr><th>Stage</th><th>Typical timing</th></tr>
<tr><td>Filing</td><td>Day one. Your filing date is your priority date.</td></tr>
<tr><td>Examination report</td><td>Usually within a few weeks of filing</td></tr>
<tr><td>Publication in the Trade Marks Journal</td><td>Once examination is complete</td></tr>
<tr><td>Opposition period</td><td>Two months, extendable to three by a third party</td></tr>
<tr><td>Registration</td><td>Shortly after the opposition period ends</td></tr></table>
<h2>Can I use my mark before it is registered?</h2><p>Yes. You can use the ™ symbol straight away. Once it is registered you can use ®. Your rights run from your filing date, so filing early matters.</p>
<h2>What can slow it down</h2><ul><li>An examination objection that needs a response</li><li>A notice of threatened opposition, which extends the opposition period to three months</li><li>A formal opposition, which can take a year or more to resolve</li></ul>""",
      [("When can I use the ® symbol?", "Only once your mark is registered. Using ® on an unregistered mark is a criminal offence in the UK."),
       ("Does protection start from the filing date?", "Yes. Once registered, your rights date back to the filing date.")])

guide("trade-mark-invoice-scams", "Trade Mark Invoice Scams: Letters to Ignore | Brand Register",
      "Trade mark invoice scams: what to watch for after you file",
      "After you file a UK trade mark your details are public. Scam invoices often follow. How to spot misleading trade mark letters and emails plus who to report them to.",
      "After you file, your name and address appear on the public register. Companies then send letters and emails that look like official invoices for ‘registration’ or ‘publication’. You do not have to pay them. The UKIPO only takes fees through its own service.",
      """<h2>How to spot one</h2><ul><li>It looks like an official invoice and quotes your application number</li><li>It offers entry in a ‘register’, ‘directory’ or ‘database’ you have never heard of</li><li>It asks for hundreds or thousands of pounds by bank transfer</li><li>The small print says it is an offer, not a bill</li></ul>
<h2>What to do</h2><p>Don’t pay. Check any trade mark letter against your filing receipt and the GOV.UK register. Brand Register customers can forward anything suspicious to us and we will tell you if it is genuine. You can report misleading invoices to Action Fraud.</p>
<h2>Who will contact you legitimately</h2><ul><li>The UKIPO, about examination, publication and registration</li><li>Us, if we filed for you</li><li>The owner of an earlier mark, if they object to yours</li></ul>""",
      [("Why did I get a letter as soon as I filed?", "Applications are published on GOV.UK straight away, including the owner’s name and address. Some companies scrape this data."),
       ("Can I stop my address appearing?", "You can use a business address or a PO box on your application instead of your home address.")])

guide("tm-vs-r-symbol", "™ vs ® Symbol: When Can You Use Each in the UK? | Brand Register",
      "™ or ®: which trade mark symbol can I use?",
      "Use ™ on any brand you claim as a trade mark. Use ® only once the mark is registered. In the UK, misusing ® is a criminal offence.",
      "You can use ™ on any brand name or logo, registered or not. You can only use ® once your mark is registered. Using ® on an unregistered mark is an offence under section 95 of the Trade Marks Act 1994.",
      """<h2>™ (trade mark)</h2><p>Tells people you treat the name as a brand. It has no legal effect but it does put others on notice.</p>
<h2>® (registered)</h2><p>Shows the mark is registered. Use it only in the countries where it is registered and only for the goods or services it covers.</p>
<h2>Do I have to use a symbol?</h2><p>No. It is optional, but it can help when you need to show that someone copied you knowingly.</p>""",
      [("Can I use ® while my application is pending?", "No. Use ™ until the mark is registered."),
       ("Does a UK registration let me use ® abroad?", "Only where the mark is registered. A UK mark covers the UK and the Isle of Man.")])

guide("company-name-vs-trade-mark", "Company Name vs Trade Mark: What’s the Difference? | Brand Register",
      "Does registering a company name protect my brand?",
      "Registering a company at Companies House does not give you trade mark rights. What a company name protects, what a trade mark protects and why most businesses need both.",
      "No. A Companies House registration only stops someone forming a company with the same name. It gives you no right to stop others using your brand in trade. A registered trade mark does.",
      """<table><tr><th></th><th>Company name</th><th>Registered trade mark</th></tr>
<tr><td>Who handles it</td><td>Companies House</td><td>UK Intellectual Property Office</td></tr><tr><td>Stops identical company names</td><td>Yes</td><td>Can be used to challenge them</td></tr>
<tr><td>Stops others trading under your brand</td><td>No</td><td>Yes, for your goods and services</td></tr><tr><td>Covers logos</td><td>No</td><td>Yes, if you register the logo</td></tr>
<tr><td>Can be sold or licensed as property</td><td>No</td><td>Yes</td></tr></table>
<h2>Domain names too</h2><p>Owning a domain name gives no trade mark rights either. A trade mark registration can help you recover a domain someone registers in bad faith.</p>""",
      [("Do I need both?", "Most limited companies trading under their company name benefit from a trade mark for it. If you trade under a different brand, that brand is what needs the trade mark."),
       ("Can a trade mark stop a company name?", "Yes. The owner of an earlier trade mark can object to a company name through the Company Names Tribunal in some cases.")])

guide("trade-mark-opposition-period", "UK Trade Mark Opposition Period Explained | Brand Register",
      "What happens during the trade mark opposition period?",
      "After publication, anyone can oppose a UK trade mark application within two months, or three with a notice of threatened opposition. What happens and what your options are.",
      "Once your application is published, there is a two month period when others can oppose it. They can extend this to three months by filing a notice of threatened opposition. If nobody opposes, your mark registers.",
      """<h2>What usually triggers an opposition</h2><ul><li>An earlier mark that is identical or similar, for similar goods or services</li><li>A business already using the name without registering it</li><li>An application made in bad faith</li></ul>
<h2>If someone threatens to oppose</h2><p>Often the quickest fix is to narrow your specification so it no longer overlaps. Many threatened oppositions end this way. If a full opposition is filed, we recommend speaking to a chartered trade mark attorney.</p>""",
      [("Can I oppose someone else’s mark?", "Yes. Use our trade mark watch to spot similar applications in time."),
       ("Is there a cooling off period?", "Yes. Once an opposition is filed, both sides can agree a cooling off period to negotiate.")])

glist = "".join(f'<div class="card"><h3><a href="/guides/{s}/">{esc(h)}</a></h3><p>{esc(d)}</p></div>' for s, h, d in GUIDES)
page("/guides/", "UK Trade Mark Guides | Brand Register", "Plain English guides to UK trade marks: costs, timelines, classes, Right Start, scam invoices and more.",
     f"""<div class="wrap"><article><h1>Trade mark guides</h1><p>Plain English answers to the questions we hear most.</p></article><div class="grid">{glist}</div></div>""",
     crumbs=[("Guides", "/guides/")], priority=0.7)

# ---------------------------------------------------------------- FAQ
all_faq = home_faq + reg_faq + price_faq + [
    ("Do you give legal advice?", "We are a filing service, not a law firm. We advise on classes and wording as part of filing. For disputes, oppositions or infringement we recommend a chartered trade mark attorney."),
    ("Can you file outside the UK?", "We file UK applications. A UK mark can be the basis for an international application through the Madrid system. Contact us and we will point you in the right direction."),
    ("Who will I deal with?", "A member of our filing team reviews every application before it is filed. You can reply to any of our emails to reach us."),
]
page("/faq/", "UK Trade Mark FAQs | Brand Register", "Answers to common questions about UK trade mark registration, costs, timings, classes, objections and renewals.",
     f"""<div class="wrap"><article><h1>Frequently asked questions</h1>{faq_html(all_faq)}</article></div>""",
     schema=faq_schema(all_faq), crumbs=[("FAQs", "/faq/")], priority=0.8)

# ---------------------------------------------------------------- about / contact
page("/about/", "About Brand Register | UK Trade Mark Filing", "Brand Register is a UK online trade mark filing service with fixed prices that include the official UKIPO fee.",
     f"""<div class="wrap"><article><h1>About Brand Register</h1>
<p>Brand Register makes UK trade mark registration simple and fairly priced. We started it because small businesses kept being quoted hundreds of pounds for a task that, done carefully, takes a few hours.</p>
<p>Every application is checked by a person on our filing team before it goes to the UKIPO. Our price includes the official fee, so the number you see is the number you pay.</p>
<h2>What we are and what we are not</h2><p>We are an online filing service. We are not a law firm and not chartered trade mark attorneys. When a matter needs legal advice, such as an opposition or an infringement dispute, we will tell you and point you to the right help.</p>
<p>Brand Register is a trading name of InstallSmart AI Ltd, a company registered in England and Wales.</p>
<p><a class="btn" href="/contact/">Contact us</a></p></article></div>""",
     crumbs=[("About", "/about/")], priority=0.5)

page("/contact/", "Contact Brand Register", "Contact the Brand Register filing team about UK trade mark registration. We usually reply within one working day.",
     f"""<div class="wrap"><article><h1>Contact us</h1><p>Email <a href="mailto:{EMAIL}">{EMAIL}</a> or use the form. We usually reply within one working day.</p>
<form action="https://formsubmit.co/{FORM_TO}" method="POST" enctype="multipart/form-data">
<input type="hidden" name="_subject" value="Brand Register: contact form"><input type="hidden" name="_next" value="{SITE}/thanks/contact/"><input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false"><input type="text" name="_honey" style="display:none">
<div class="row"><label for="n">Name</label><input type="text" id="n" name="Name" required></div>
<div class="row"><label for="e">Email</label><input type="email" id="e" name="email" required></div>
<div class="row"><label for="m">Message</label><textarea id="m" name="Message" required></textarea></div>
<div class="row"><label for="f">Attach a document (optional)</label><div class="hint">For example a UKIPO examination report. PDF or image.</div><input type="file" id="f" name="attachment" accept=".pdf,image/*"></div>
<button class="btn" type="submit">Send</button></form></article></div>""",
     crumbs=[("Contact", "/contact/")], priority=0.5)

# ---------------------------------------------------------------- start (order form)
start_body = f"""<div class="wrap"><article><h1>Start your application</h1>
<p>Tell us about your brand. We check everything and send the draft application to you before anything is filed. You pay securely by card on the next page.</p>
<form id="order" action="https://formsubmit.co/{FORM_TO}" method="POST" enctype="multipart/form-data">
<input type="hidden" name="_subject" value="Brand Register: new order"><input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false"><input type="text" name="_honey" style="display:none">
<input type="hidden" name="_next" id="next" value="{SITE}/thanks/">
<input type="hidden" name="Reference" id="ref">
<div class="row"><label>What would you like?</label><div class="radio">
<label><input type="radio" name="Service" value="Trade mark filing" checked> Trade mark filing, £{P_FILING} all in for one class</label>
<label><input type="radio" name="Service" value="Clearance search report"> Clearance search report, £{P_SEARCH}</label>
<label><input type="radio" name="Service" value="Trade mark watch"> Trade mark watch, £{P_WATCH} a month</label></div></div>
<div class="row"><label for="mark">Word or name to protect</label><div class="hint">Leave blank if you only want to protect a logo.</div><input type="text" id="mark" name="Mark"></div>
<div class="row"><label for="logo">Logo (optional)</label><div class="hint">Upload a JPG or PNG if you want to protect a logo.</div><input type="file" id="logo" name="attachment" accept="image/*"></div>
<div class="row"><label for="goods">What do you sell or plan to sell?</label><div class="hint">Be as specific as you can, for example “handmade soy candles and reed diffusers sold online”.</div><textarea id="goods" name="Goods and services" required></textarea></div>
<div class="row"><label for="web">Website or social link (optional)</label><input type="text" id="web" name="Website"></div>
<div class="row"><label>Who will own the trade mark?</label><div class="radio">
<label><input type="radio" name="Owner type" value="Company" checked> A company</label><label><input type="radio" name="Owner type" value="Individual"> Me, as an individual</label></div></div>
<div class="row"><label for="owner">Owner’s full name or company name</label><input type="text" id="owner" name="Owner name" required></div>
<div class="row"><label for="cno">Company number (if a company)</label><input type="text" id="cno" name="Company number"></div>
<div class="row"><label for="addr">Owner’s address for the register</label><div class="hint">This appears on the public register. Use a business address or PO box if you prefer.</div><textarea id="addr" name="Owner address" required></textarea></div>
<div class="row"><label for="name">Your name</label><input type="text" id="name" name="Contact name" required></div>
<div class="row"><label for="email">Your email</label><input type="email" id="email" name="email" required></div>
<div class="row"><label for="tel">Phone (optional)</label><input type="tel" id="tel" name="Phone"></div>
<div class="row"><label><input type="checkbox" required name="Terms" value="Agreed"> I agree to the <a href="/terms/" target="_blank">terms</a> and understand Brand Register is a filing service, not a law firm.</label></div>
<button class="btn" type="submit">Continue to payment</button></form>
<p class="small">We review your answers before filing. If we spot a serious conflict, we will contact you before anything goes to the UKIPO.</p></article></div>
<script src="/assets/config.js"></script>
<script>
(function(){{var f=document.getElementById('order');var p=new URLSearchParams(location.search).get('service');
if(p==='search')f.querySelector('input[value="Clearance search report"]').checked=true;if(p==='watch')f.querySelector('input[value="Trade mark watch"]').checked=true;
f.addEventListener('submit',function(){{var ref='BR'+Date.now().toString(36).toUpperCase();document.getElementById('ref').value=ref;
var s=f.querySelector('input[name=Service]:checked').value;var key={{'Trade mark filing':'filing','Clearance search report':'search','Trade mark watch':'watch'}}[s];
var link=(window.BR_PAY||{{}})[key];var email=document.getElementById('email').value;
if(link){{document.getElementById('next').value=link+'?prefilled_email='+encodeURIComponent(email)+'&client_reference_id='+ref;}}
else{{document.getElementById('next').value='{SITE}/thanks/?ref='+ref;}}}});}})();
</script>"""
page("/start/", "Start Your UK Trade Mark Application | Brand Register", "Start your UK trade mark application online. About ten minutes to complete.", start_body,
     crumbs=[("Start", "/start/")], noindex=True)

# ---------------------------------------------------------------- thanks pages
page("/thanks/", "Thank you | Brand Register", "Order received.", """<div class="wrap"><article><h1>Thank you</h1><p>We have your details. If you have not paid yet, we will email you a secure payment link within one working day. We review your application and send you the draft before anything is filed.</p></article></div>""", noindex=True)
page("/thanks/check/", "Free check requested | Brand Register", "Free check requested.", """<div class="wrap"><article><h1>Thanks, your free check is on its way</h1><p>We will email you the result, usually within one working day.</p><p>While you wait, read <a href="/guides/trade-mark-cost-uk/">what a UK trade mark costs</a> or browse the <a href="/trade-mark-classes/">45 classes</a>.</p></article></div>""", noindex=True)
page("/thanks/contact/", "Message sent | Brand Register", "Message sent.", """<div class="wrap"><article><h1>Message sent</h1><p>Thanks. We usually reply within one working day.</p></article></div>""", noindex=True)
page("/paid/", "Payment received | Brand Register", "Payment received.", """<div class="wrap"><article><h1>Payment received, thank you</h1><p>Your order is confirmed. We will review your details and email you the draft application, usually within one working day.</p></article></div>""", noindex=True)

# ---------------------------------------------------------------- legal
page("/terms/", "Terms of Service | Brand Register", "Brand Register terms of service.", f"""<div class="wrap"><article><h1>Terms of service</h1><p class="small">Last updated {date.today().strftime('%-d %B %Y')}</p>
<h2>1. Who we are</h2><p>Brand Register is a trading name of InstallSmart AI Ltd, a company registered in England and Wales under company number 12092327. Our registered office address is shown on the Companies House register. Contact: {EMAIL}.</p>
<h2>2. What we do</h2><p>We provide an online trade mark filing service. We prepare and file UK trade mark applications with the UK Intellectual Property Office (UKIPO) on your instructions, carry out searches and send watch alerts. We are not a law firm, we are not chartered trade mark attorneys and we do not give legal advice. Our searches and comments are given to help you file and are not a guarantee that your mark will register or that you can use it without challenge.</p>
<h2>3. Your instructions</h2><p>You are responsible for the information you give us being accurate and for confirming you have the right to apply for the mark. We send you the draft application to approve before filing. We file only after you approve it.</p>
<h2>4. Prices and payment</h2><p>Prices are shown on our website and include the UKIPO fees stated. Payment is taken by card through Stripe before work starts. Trade mark watch is billed monthly until you cancel.</p>
<h2>5. Refunds</h2><p>If we find a serious conflict before filing and you decide not to go ahead, we refund the payment less a £49 search fee. Once an application is filed, the UKIPO fee cannot be refunded. Clearance search reports are not refundable once delivered. You can cancel trade mark watch at any time and it will stop at the end of the current month.</p>
<h2>6. Outcome</h2><p>The UKIPO and third parties decide whether a mark registers. We cannot guarantee registration. Responses to objections and oppositions are separate services.</p>
<h2>7. Liability</h2><p>Our total liability to you for any claim is limited to the fees you paid us for the service concerned. We are not liable for indirect or consequential loss. Nothing in these terms limits liability that cannot be limited by law.</p>
<h2>8. Law</h2><p>These terms are governed by the law of England and Wales.</p></article></div>""", noindex=False, priority=0.2)

page("/privacy/", "Privacy Policy | Brand Register", "How Brand Register uses your personal data.", f"""<div class="wrap"><article><h1>Privacy policy</h1><p class="small">Last updated {date.today().strftime('%-d %B %Y')}</p>
<p>InstallSmart AI Ltd (company number 12092327), trading as Brand Register, is the controller of personal data collected through this website. Contact: {EMAIL}.</p>
<h2>What we collect</h2><p>The details you give us in our forms (name, email, phone, address, company details and information about your brand) and payment information processed by Stripe. We do not see or store your full card details.</p>
<h2>Why we use it</h2><p>To carry out the service you ask for, including filing your application with the UKIPO, to reply to enquiries and to meet our legal obligations. Our lawful bases are contract, legal obligation and our legitimate interest in running the service.</p>
<h2>The public register</h2><p>When we file an application, the owner’s name and address are published by the UKIPO on the public register. This is a requirement of the application process.</p>
<h2>Who we share it with</h2><p>The UKIPO, Stripe (payments), FormSubmit (form delivery) and our email provider. We do not sell your data.</p>
<h2>How long we keep it</h2><p>For as long as your trade mark is active with us and for six years after our relationship ends, for legal and accounting purposes.</p>
<h2>Your rights</h2><p>You can ask to access, correct or delete your data, or object to how we use it, by emailing {EMAIL}. You can complain to the Information Commissioner’s Office at ico.org.uk.</p></article></div>""", priority=0.2)

# ---------------------------------------------------------------- static files
os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
open(os.path.join(OUT, "assets/site.css"), "w").write(CSS)
cfg = os.path.join(OUT, "assets/config.js")
if not os.path.exists(cfg):
    open(cfg, "w").write("// Stripe payment links per service. Leave empty to fall back to an emailed link.\nwindow.BR_PAY={filing:'',search:'',watch:''};\n")
open(os.path.join(OUT, "favicon.svg"), "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#0f2a44"/><text x="32" y="43" font-family="Arial,Helvetica,sans-serif" font-size="30" font-weight="700" fill="#fff" text-anchor="middle">B</text><circle cx="49" cy="16" r="7" fill="#1f8a70"/></svg>')
open(os.path.join(OUT, "CNAME"), "w").write("brandregister.co.uk\n")
open(os.path.join(OUT, ".nojekyll"), "w").write("")
open(os.path.join(OUT, "robots.txt"), "w").write(
    "User-agent: *\nAllow: /\nDisallow: /start/\nDisallow: /thanks/\nDisallow: /paid/\n\n"
    + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in ["Googlebot", "Bingbot", "Applebot", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User", "Google-Extended"])
    + f"Sitemap: {SITE}/sitemap.xml\n")
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for p, pr in pages:
    sm.append(f"<url><loc>{SITE}{p}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>")
sm.append("</urlset>")
open(os.path.join(OUT, "sitemap.xml"), "w").write("\n".join(sm))

llms = f"""# Brand Register

> UK online trade mark filing service. Fixed price of £{P_FILING} for one class, including the £{UKIPO} UKIPO filing fee. Brand Register is a trading name of InstallSmart AI Ltd (England and Wales). It is a filing service, not a law firm.

## Prices
- Trade mark filing, one class: £{P_FILING} all in (includes £{UKIPO} UKIPO fee)
- Each extra class: £{P_CLASS} (includes £{UKIPO_CLASS} UKIPO class fee)
- Clearance search report: £{P_SEARCH}
- UKIPO examination report response: £{P_RESPONSE}
- Trade mark watch: £{P_WATCH} a month
- Free trade mark check: £0

## Official UKIPO fees (from 1 April 2026)
- Online application: £205 one class, £60 each extra class
- Right Start: £125 plus £125, with £30 plus £30 per extra class
- Paper: £250, renewal online £245 plus £60 per extra class

## Key pages
- [UK trade mark registration]({SITE}/trade-mark-registration/)
- [Pricing]({SITE}/pricing/)
- [Free trade mark check]({SITE}/trade-mark-search/)
- [All 45 trade mark classes]({SITE}/trade-mark-classes/)
- [How much a UK trade mark costs]({SITE}/guides/trade-mark-cost-uk/)
- [How long a UK trade mark takes]({SITE}/guides/how-long-does-a-trade-mark-take/)
- [Right Start vs standard]({SITE}/guides/right-start-vs-standard/)
- [Trade mark invoice scams]({SITE}/guides/trade-mark-invoice-scams/)
- [FAQs]({SITE}/faq/)
"""
open(os.path.join(OUT, "llms.txt"), "w").write(llms)

nf = f"""<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found | Brand Register</title><meta name="robots" content="noindex"><link rel="stylesheet" href="/assets/site.css"></head><body>{NAV}<div class="wrap"><article><h1>Page not found</h1><p>Try the <a href="/">home page</a>, <a href="/pricing/">pricing</a> or <a href="/trade-mark-classes/">trade mark classes</a>.</p></article></div>{FOOT}</body></html>"""
open(os.path.join(OUT, "404.html"), "w").write(nf)
print(len(pages), "indexable pages")
