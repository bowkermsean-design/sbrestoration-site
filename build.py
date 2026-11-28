"""RETIRED one-time migration script — do not run.

It rebuilt docs/ from the old Netlify page (2026-11-28). Since then docs/ is
edited directly and the form posts to the Google Apps Script handler in
apps-script/ (not FormSubmit), so running this would undo those changes.
Kept only as a record of how the SEO upgrade was made. See BRIEF.md.
"""
import base64, json, os, re, sys

if "--i-know-this-is-retired" not in sys.argv:
    sys.exit("build.py is retired: edit docs/ directly. See BRIEF.md.")

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "live-backup-2026-11-28.html")
OUT = os.path.join(HERE, "docs")
SITE = "https://sbrestorationmi.com/"

html = open(SRC, encoding="utf-8").read()

# Drop the scripts Netlify injects after </html> (it re-injects them on deploy).
html = html[: html.index("</html>") + len("</html>")] + "\n"

os.makedirs(os.path.join(OUT, "images"), exist_ok=True)

def save(name, b64):
    with open(os.path.join(OUT, "images", name), "wb") as f:
        f.write(base64.b64decode(b64))
    return "/images/" + name

# 1. CSS background photo
m = re.search(r"url\(data:image/jpeg;base64,([A-Za-z0-9+/=]+)\)", html)
html = html.replace(m.group(0), "url(/images/shop-background.jpg)")
save("shop-background.jpg", m.group(1))

# 2. <img> tags: file name + new alt text, keyed by the current alt text
images = {
    "SB Restoration logo": ("sb-restoration-logo.png",
        "SB Restoration logo"),
    "Boat helm and rear seating in tan and navy upholstery": ("boat-helm-rear-seating-tan-navy-zeeland-mi.jpg",
        "Boat helm and rear seating reupholstered in tan and navy, SB Restoration, Zeeland MI"),
    "Boat rear bench and bolsters in grey upholstery": ("boat-rear-bench-bolsters-grey-zeeland-mi.jpg",
        "Boat rear bench and bolsters reupholstered in grey marine upholstery, Zeeland MI"),
    "Two bucket seats and a bench in brown diamond-stitched upholstery": ("boat-bucket-seats-bench-brown-diamond-stitch-zeeland-mi.jpg",
        "Boat bucket seats and rear bench in brown diamond-stitched upholstery, Zeeland MI"),
    "Boat seat reupholstered in black and brown": ("boat-seat-black-brown-zeeland-mi.jpg",
        "Boat seat reupholstered in black and brown, Zeeland MI"),
    "Two white boat cushions with a blue stripe": ("boat-cushions-white-blue-stripe-zeeland-mi.jpg",
        "Two white boat cushions with a blue stripe, marine upholstery in Zeeland MI"),
}
def fix_img(m):
    tag = m.group(0)
    alt = re.search(r'alt="([^"]*)"', tag).group(1)
    name, new_alt = images[alt]
    b64 = re.search(r'src="data:image/\w+;base64,([^"]+)"', tag).group(1)
    path = save(name, b64)
    tag = re.sub(r'src="data:[^"]+"', f'src="{path}"', tag)
    return tag.replace(f'alt="{alt}"', f'alt="{new_alt}"')
html, n = re.subn(r'<img\b[^>]*src="data:[^"]+"[^>]*>', fix_img, html)
assert n == 6, n
assert "base64" not in html

# 3. <head>: title, description, canonical, Open Graph, LocalBusiness data
title = "Boat &amp; Auto Upholstery in Zeeland, MI | SB Restoration"
desc = ("Marine and auto upholstery in Zeeland, MI, serving Holland, Lake Macatawa and the Lakeshore. "
        "Pontoon, helm and bow seats. Send photos for an estimate.")
html = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", html)
html = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', html)

towns = ["Zeeland", "Holland", "Saugatuck", "Douglas", "Grand Haven", "Spring Lake", "Hudsonville"]
services = ["Boat upholstery", "Pontoon seat recovering", "Helm and captain's chair upholstery",
            "Bow and sun-pad cushions", "Boat snap and seam repair", "Full boat interior upholstery",
            "Cushion pickup from winter boat storage", "Car and classic car upholstery"]
data = {
    "@context": "https://schema.org",
    "@type": "LocalBusiness",
    "@id": SITE + "#business",
    "name": "SB Restoration",
    "description": "Marine and automotive upholstery shop in Zeeland, Michigan, serving boat owners on Lake Macatawa and across the Lakeshore.",
    "url": SITE,
    "telephone": "+1-616-312-6582",
    "image": SITE + "images/boat-helm-rear-seating-tan-navy-zeeland-mi.jpg",
    "logo": SITE + "images/sb-restoration-logo.png",
    "address": {"@type": "PostalAddress", "streetAddress": "1987 92nd Ave", "addressLocality": "Zeeland",
                "addressRegion": "MI", "postalCode": "49464", "addressCountry": "US"},
    "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
        "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
        "opens": "09:00", "closes": "17:00"}],
    "areaServed": [{"@type": "City", "name": f"{t}, MI"} for t in towns],
    "sameAs": ["https://g.page/r/CedwOFQkOAeyEAI"],
    "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Upholstery services",
        "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s}} for s in services]},
}
og_img = SITE + "images/boat-helm-rear-seating-tan-navy-zeeland-mi.jpg"
head_add = f"""<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="canonical" href="{SITE}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="SB Restoration">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE}">
<meta property="og:image" content="{og_img}">
<script type="application/ld+json">
{json.dumps(data, indent=1, ensure_ascii=False)}
</script>
"""
anchor = '<link rel="preconnect" href="https://fonts.googleapis.com">'
assert html.count(anchor) == 1
html = html.replace(anchor, head_add + anchor)

# 4. Footer address: add the city and state (the one visible change)
old_foot = '<a href="https://www.google.com/maps/search/?api=1&amp;query=1987+92nd+Ave+49464" target="_blank" rel="noopener">1987 92nd Ave, 49464</a>'
new_foot = '<a href="https://www.google.com/maps/search/?api=1&amp;query=1987+92nd+Ave+Zeeland+MI+49464" target="_blank" rel="noopener">1987 92nd Ave, Zeeland, MI 49464</a>'
assert html.count(old_foot) == 1
html = html.replace(old_foot, new_foot)

# 5. Form: send to FormSubmit.co (emails each request with photos attached) instead of Netlify Forms.
# Swap FORM_TARGET for FormSubmit's random alias once the form is activated, so the address isn't in the page.
FORM_TARGET = os.environ.get("FORM_TARGET")
if not FORM_TARGET:
    sys.exit("Set FORM_TARGET to your email address (first time) or FormSubmit's alias, e.g. FORM_TARGET=abc123 python3 build.py")
def swap(old, new):
    global html
    assert html.count(old) == 1, old
    html = html.replace(old, new)

swap("<form enctype='multipart/form-data' id='estimateForm' method='POST' name='estimate'>",
     f"<form enctype='multipart/form-data' id='estimateForm' method='POST' name='estimate' action='https://formsubmit.co/{FORM_TARGET}'>")
swap('<input type="hidden" name="form-name" value="estimate">\n', "")
swap('<input type="hidden" name="subject" value="New estimate request from your website">',
     '<input type="hidden" name="_subject" value="New estimate request from your website">\n'
     f'    <input type="hidden" name="_next" value="{SITE}thanks.html">\n'
     '    <input type="hidden" name="_template" value="table">')
swap('<input name="bot-field" tabindex="-1" autocomplete="off">',
     '<input name="_honey" tabindex="-1" autocomplete="off">')
# Submit handler: after photos are prepared, let the browser send a normal upload (FormSubmit's AJAX can't carry files).
start = html.index(" try{\n  const data=new FormData(form);")
end = html.index("}finally{send.disabled=false}\n", start) + len("}finally{send.disabled=false}\n")
html = html[:start] + " form.submit();\n" + html[end:]

thanks = html  # thank-you page reuses the head/CSS/header/footer
t_start = thanks.index('<main id="top">')
t_end = thanks.index("</main>") + len("</main>")
thanks = (thanks[:t_start] +
    '<main id="top">\n <div class="wrap hero">\n  <div>\n   <h1>Thanks!</h1>\n'
    '   <p>We got your request and will get back to you with an estimate. Questions in the meantime? Call or text 616-312-6582.</p>\n'
    '   <a class="btn" href="/">Back to home</a>\n  </div>\n </div>\n</main>' + thanks[t_end:])
thanks = thanks[:thanks.index("<script>\nconst form")] + "</body>\n</html>\n"
thanks = re.sub(r"<title>.*?</title>", "<title>Thanks | SB Restoration</title>", thanks)
thanks = thanks.replace('<meta name="description"', '<meta name="robots" content="noindex">\n<meta name="description"', 1)
open(os.path.join(OUT, "thanks.html"), "w", encoding="utf-8").write(thanks)
open(os.path.join(OUT, "CNAME"), "w").write("sbrestorationmi.com")
open(os.path.join(OUT, ".nojekyll"), "w").write("")

open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(html)
open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")
open(os.path.join(OUT, "sitemap.xml"), "w").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    f"  <url><loc>{SITE}</loc><lastmod>2026-11-28</lastmod></url>\n"
    "</urlset>\n")
print("built", OUT)
