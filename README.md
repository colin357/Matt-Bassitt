# Northwestern Home Loans — website rebuild

New site for **northwesternhomeloans.com** (Matt Bassitt), rebranded as
*Northwestern Home Loans powered by Advantage Mortgage, Inc.* with the truck logo.

Plain static HTML/CSS/JS — no framework, no monthly platform fee. Host anywhere
(Vercel, Netlify, Cloudflare Pages) and point the GoDaddy DNS at it.

## Layout

```
src/
  data/site.json      phone, email, addresses, NMLS numbers, social links, form endpoint
  data/team.json      team members, photos, NMLS, application links
  data/faq.json       FAQ content (renders on /faq/ and home, plus FAQPage schema)
  data/reviews.json   client reviews (empty = section shows Google review buttons only)
  data/closings.json  closing photos gallery (empty = hidden)
  partials/layout.html  header, footer, compliance text
  pages/*.html        page bodies (header comment = title, description, URL)
public/               built site (this is what gets deployed)
  assets/             css, js, images
build.py              regenerates public/ from src/
```

Edit anything in `src/`, then run:

```bash
python3 build.py
```

Preview locally:

```bash
cd public && python3 -m http.server 8000
```

URLs match the old WordPress site (`/about/`, `/team/`, `/loan-programs/`,
`/mortgage-tools/`, `/community-involvement/`, `/contact/`, `/application/`,
`/privacy-policy/`, `/terms-conditions/`) so existing links and search rankings
carry over. New pages: `/reviews/` and `/faq/`. `sitemap.xml` and `robots.txt`
are generated.

## Adding reviews

Copy reviews from the CRM reputation dashboard into `src/data/reviews.json`:

```json
[
  {"name": "Jane D.", "detail": "First-time buyer · Redmond, OR", "rating": 5, "text": "Matt made it easy..."}
]
```

Reviews with `"home": true` show on the home and about pages (otherwise the first three); all of them show on `/reviews/`.

## Adding closing photos

Put images in `public/assets/img/closings/` and list them in `src/data/closings.json`:

```json
[{"photo": "smith-family.jpg", "alt": "The Smith family with their keys", "caption": "Welcome home, Smiths! · Bend"}]
```

## Before launch — open items

- [ ] **Logo:** `public/assets/img/logo-truck.svg` is a hand-redrawn stand-in of the
      truck logo. Replace with the original artwork (SVG preferred; or a transparent
      PNG and update `logo` in `site.json`).
- [ ] **Licensing footer:** now uses Advantage Mortgage's NMLS #1770599 and state licenses
      (copied from their site footer). The old NWHL Inc. NMLS #2517686 line was removed;
      Advantage compliance may need to approve the site.
- [ ] **Privacy policy:** `/privacy-policy/` is a short notice linking to Advantage
      Mortgage's full policy. Swap in their full text if compliance prefers.
- [ ] **Application links:** kept the current my1003app links. Advantage is moving to new
      application links (Arive). Update `apply` in `team.json` when Matt sends them.
- [ ] **Kati Brown's apply link:** on the old site her button went to Jake Brown's
      application (2509753). The new site uses `.../2505972/register` (her NMLS) — verify.
- [ ] **Contact form:** with `form_endpoint` empty it opens the visitor's email app.
      Set `form_endpoint` in `site.json` to a form service URL (or CRM webhook) to
      submit in the background.
- [ ] **Salem office:** still listed — confirm it stays after the merger.
- [ ] **Closing photos:** add from Matt (see above). Add more reviews as they come in.
- [ ] **DNS:** deploy, then update GoDaddy records to the new host.
