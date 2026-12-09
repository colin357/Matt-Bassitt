#!/usr/bin/env python3
"""Build the Northwestern Home Loans static site.

Reads src/pages/*.html (each with a small header block), wraps them in
src/partials/layout.html, renders data-driven blocks from src/data/*.json,
and writes clean-URL pages into public/ (e.g. public/about/index.html).

Usage:  python3 build.py
"""
import datetime
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "public"


def load(name):
    return json.loads((SRC / "data" / name).read_text())


SITE = load("site.json")
TEAM = load("team.json")
FAQ = load("faq.json")
REVIEWS = load("reviews.json")
CLOSINGS = load("closings.json")
YEAR = str(datetime.date.today().year)
e = html.escape


# ---------- blocks ----------
def faq_items(items):
    return "\n".join(
        f'<details><summary>{e(i["q"])}</summary><div><p>{e(i["a"])}</p></div></details>'
        for i in items
    )


def faq_block(mode):
    if mode == "home":
        items = [i for g in FAQ for i in g["items"] if i.get("home")]
        return f'<div class="faq">{faq_items(items)}</div>'
    out = []
    for g in FAQ:
        out.append(f'<div class="faq-group"><h2>{e(g["group"])}</h2>{faq_items(g["items"])}</div>')
    return '<div class="faq">' + "\n".join(out) + "</div>"


def faq_jsonld():
    items = [i for g in FAQ for i in g["items"]]
    data = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": i["q"],
             "acceptedAnswer": {"@type": "Answer", "text": i["a"]}}
            for i in items
        ],
    }
    return data


def person_card(p, apply_only=False):
    img = f'<img src="/assets/img/team/{e(p["photo"])}" alt="{e(p["name"])}, {e(p["role"])}" loading="lazy" width="400" height="400">'
    nmls = f'<span class="nmls">NMLS #{e(p["nmls"])}' + (f' · Lic. in {e(p["lic"])}' if p["lic"] else "") + "</span>" if p["nmls"] else ""
    contact = "" if apply_only else (
        f'<a href="tel:{e(p["tel"])}">{e(p["phone"])}</a>'
        f'<a href="mailto:{e(p["email"])}">{e(p["email"])}</a>'
    )
    btn = f'<a class="btn btn-red" href="{e(p["apply"])}" target="_blank" rel="noopener">Apply with {e(p["name"])}</a>' if p["apply"] else ""
    return (f'<article class="person">{img}<div class="body"><h3>{e(p["name"])}</h3>'
            f'<span class="role">{e(p["role"])}</span>{contact}{nmls}{btn}</div></article>')


def team_block(mode):
    people = TEAM
    if mode == "apply":
        people = [p for p in TEAM if p["apply"]]
        return '<div class="grid-3">' + "".join(person_card(p, True) for p in people) + "</div>"
    if mode == "advisors":
        people = [p for p in TEAM if p["apply"]]
    elif mode == "support":
        people = [p for p in TEAM if not p["apply"]]
    return '<div class="grid-3">' + "".join(person_card(p) for p in people) + "</div>"


def reviews_link():
    return f'https://search.google.com/local/reviews?placeid={SITE["google_place_id"]}'


def review_write_link():
    return f'https://search.google.com/local/writereview?placeid={SITE["google_place_id"]}'


def reviews_block(mode):
    items = ([r for r in REVIEWS if r.get("home")] or REVIEWS[:3]) if mode == "home" else REVIEWS
    cards = ""
    if items:
        cards = '<div class="reviews">' + "".join(
            f'<article class="review"><div class="stars" aria-label="{int(r.get("rating", 5))} out of 5 stars">{"★" * int(r.get("rating", 5))}</div>'
            f'<blockquote>“{e(r["text"])}”</blockquote>'
            f'<cite>{e(r["name"])}<span>{e(r.get("detail", ""))}</span></cite></article>'
            for r in items) + "</div>"
    cta = (
        '<div class="review-cta"><p><strong>See what Central Oregon borrowers are saying.</strong><br>'
        'Read our latest reviews on Google, or share your own experience.</p>'
        f'<div class="btn-row" style="margin:0"><a class="btn arrow" href="{reviews_link()}" target="_blank" rel="noopener">Read Google Reviews</a>'
        f'<a class="btn btn-ghost" href="{review_write_link()}" target="_blank" rel="noopener">Leave a Review</a></div></div>'
    )
    return cards + cta


def closings_block(_mode):
    if not CLOSINGS:
        return ""
    figs = "".join(
        f'<figure><img src="/assets/img/closings/{e(c["photo"])}" alt="{e(c.get("alt", "Happy homeowners at closing"))}" loading="lazy">'
        f'<figcaption>{e(c.get("caption", ""))}</figcaption></figure>'
        for c in CLOSINGS)
    return ('<section class="bg-white"><div class="wrap"><div class="section-head center">'
            '<span class="eyebrow">Welcome Home</span><h2>Recent closings</h2>'
            '<p class="lede">A few of the Central Oregon families we\'ve helped get the keys.</p></div>'
            f'<div class="gallery">{figs}</div></div></section>')


BLOCKS = {"faq": faq_block, "team": team_block, "reviews": reviews_block, "closings": closings_block}


# ---------- structured data ----------
def org_jsonld():
    data = {
        "@context": "https://schema.org",
        "@type": ["MortgageLender", "LocalBusiness"],
        "name": SITE["name"],
        "url": SITE["url"],
        "logo": SITE["url"] + "/assets/img/logo-circle.png",
        "image": SITE["url"] + "/assets/img/home-3.jpg",
        "telephone": "+1-" + SITE["phone"],
        "email": SITE["email"],
        "parentOrganization": {"@type": "Organization", "name": SITE["powered_by"]},
        "address": {
            "@type": "PostalAddress",
            "streetAddress": SITE["bend_street"],
            "addressLocality": "Bend",
            "addressRegion": "OR",
            "postalCode": "97703",
            "addressCountry": "US",
        },
        "geo": {"@type": "GeoCoordinates", "latitude": 44.0603, "longitude": -121.3137},
        "openingHoursSpecification": [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
            "opens": "08:30", "closes": "17:00",
        }],
        "areaServed": ["Bend, OR", "Redmond, OR", "Sisters, OR", "Sunriver, OR", "La Pine, OR",
                       "Prineville, OR", "Madras, OR", "Salem, OR", "Central Oregon"],
        "hasMap": SITE["maps_url"],
        "sameAs": [SITE["facebook"], SITE["instagram"], SITE["linkedin"]],
        "identifier": "NMLS #" + SITE["advantage_nmls"],
        "employee": [{
            "@type": "Person", "name": p["name"], "jobTitle": p["role"],
            **({"identifier": "NMLS #" + p["nmls"]} if p["nmls"] else {}),
        } for p in TEAM],
    }
    return data


def jsonld_tags(*objs):
    return "\n".join(
        '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False).replace("</", "<\\/") + "</script>"
        for o in objs)


# ---------- page rendering ----------
HEADER_RE = re.compile(r"\A<!--(.*?)-->\s*", re.S)


def parse(page_text):
    m = HEADER_RE.match(page_text)
    meta = {}
    for line in m.group(1).strip().splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    return meta, page_text[m.end():]


def fill(text, extra=None):
    vals = {**SITE, "year": YEAR, **(extra or {})}

    def block(m):
        name, _, mode = m.group(1).partition(":")
        return BLOCKS[name](mode)

    text = re.sub(r"\{\{(faq|team|reviews|closings)(?::(?:[a-z]+))?\}\}",
                  lambda m: block(re.match(r"\{\{(.*)\}\}", m.group(0))), text)
    return re.sub(r"\{\{(\w+)\}\}", lambda m: str(vals.get(m.group(1), m.group(0))), text)


def main():
    layout = (SRC / "partials" / "layout.html").read_text()
    paths = []
    for f in sorted((SRC / "pages").glob("*.html")):
        meta, body = parse(f.read_text())
        path = meta["path"]
        ld = [org_jsonld()]
        if meta.get("faq_schema") == "yes":
            ld.append(faq_jsonld())
        page = layout.replace("{{content}}", body)
        page = fill(page, {"title": e(meta["title"]), "description": e(meta["description"]),
                           "path": path, "jsonld": jsonld_tags(*ld)})
        # mark the current nav item
        if path != "/":
            page = page.replace(f'<a href="{path}">', f'<a href="{path}" aria-current="page">', 1)
        leftover = re.findall(r"\{\{\w+(?::\w+)?\}\}", page)
        if leftover:
            raise SystemExit(f"{f.name}: unfilled placeholders {leftover}")
        if path == "/":
            dest = OUT / "index.html"
        elif path == "/404/":
            dest = OUT / "404.html"
        else:
            dest = OUT / path.strip("/") / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(page)
        if meta.get("sitemap", "yes") == "yes":
            paths.append(path)
        print("built", dest.relative_to(ROOT))

    today = datetime.date.today().isoformat()
    urls = "".join(f"<url><loc>{SITE['url']}{p}</loc><lastmod>{today}</lastmod></url>" for p in paths)
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE['url']}/sitemap.xml\n")
    print("built public/sitemap.xml, public/robots.txt")


if __name__ == "__main__":
    main()
