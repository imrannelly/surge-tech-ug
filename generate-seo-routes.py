#!/usr/bin/env python3
"""Build canonical routes, crawlable HTML fallbacks and sitemap data."""
import html
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
SITE_URL = "https://surgetechug.com"
CATEGORY_PATHS = {"phones": "phones", "laptops": "laptops", "macbooks": "macbooks", "accessories": "accessories", "services": "services"}
CATEGORY_META = {
    "phones": ("Phones for Sale in Kampala, Uganda | Surge Tech UG", "Shop tested phones and iPhones in Kampala, Uganda. Compare current models, prices and availability at Surge Tech UG."),
    "laptops": ("Laptops for Sale in Kampala, Uganda | Surge Tech UG", "Shop tested Dell, HP, Lenovo and other laptops in Kampala, Uganda. Compare specifications, prices and availability at Surge Tech UG."),
    "macbooks": ("MacBook Prices in Uganda | Surge Tech UG", "Browse tested MacBook Air and MacBook Pro laptops in Kampala, Uganda. Compare current specifications, prices and availability."),
    "accessories": ("Computer & Phone Accessories in Kampala | Surge Tech UG", "Shop computer and phone accessories in Kampala, Uganda, including chargers, storage, stands, keyboards and audio essentials."),
    "services": ("Laptop Repair & Design Services in Kampala | Surge Tech UG", "Request laptop repair, phone repair, software support and design services in Kampala, Uganda from Surge Tech UG."),
}
LANDINGS = {
    "used-laptops-kampala": ("Used Laptops in Kampala | Surge Tech UG", "Browse tested UK-used laptops in Kampala with clear specifications and current availability from Surge Tech UG."),
    "laptops-kampala": ("Laptops in Kampala, Uganda | Surge Tech UG", "Explore laptops for work, study and business in Kampala from Surge Tech UG."),
    "phones-kampala": ("Phones in Kampala, Uganda | Surge Tech UG", "Shop tested smartphones and iPhones in Kampala, Uganda from Surge Tech UG."),
    "macbooks-kampala": ("MacBooks in Kampala, Uganda | Surge Tech UG", "Compare available MacBook Air and MacBook Pro options in Kampala, Uganda."),
    "iphone-kampala": ("iPhone Prices in Uganda | Surge Tech UG", "Browse available tested iPhones in Kampala, Uganda and confirm current stock with Surge Tech UG."),
    "hp-laptops-uganda": ("HP Laptops in Uganda | Surge Tech UG", "Browse tested HP laptops in Uganda with specifications and current availability."),
    "dell-laptops-uganda": ("Dell Laptops in Uganda | Surge Tech UG", "Shop tested Dell laptops in Uganda and compare Latitude, XPS and Inspiron options."),
    "lenovo-laptops-uganda": ("Lenovo Laptops in Uganda | Surge Tech UG", "Explore tested Lenovo laptops in Uganda for work, study and everyday use."),
    "computer-accessories-kampala": ("Computer Accessories in Kampala | Surge Tech UG", "Shop computer accessories in Kampala including chargers, storage, keyboards, mice and stands."),
    "laptop-repair-kampala": ("Laptop Repair in Kampala, Uganda | Surge Tech UG", "Ask Surge Tech UG about laptop repair, diagnostics, software support and replacement services in Kampala."),
}


def slugify(value):
    return re.sub(r"[^a-z0-9]+", "-", str(value or "").lower()).strip("-")


def product_path(product):
    category = CATEGORY_PATHS.get(product.get("category"), "products")
    return f"/{category}/{slugify(product.get('slug') or product.get('localId') or product.get('local_id') or product.get('id'))}"


def bundled_products():
    source = (ROOT / "products-data.js").read_text(encoding="utf-8")
    match = re.search(r"window\.SURGE_PRODUCTS\s*=\s*(\[.*\]);\s*$", source, re.S)
    if not match:
        raise SystemExit("Could not read window.SURGE_PRODUCTS from products-data.js")
    return [item for item in json.loads(match.group(1)) if item.get("active", True)]


def live_products():
    config = (ROOT / "supabase-config.js").read_text(encoding="utf-8")
    url = re.search(r'SUPABASE_URL\s*=\s*"([^"]+)"', config)
    key = re.search(r'SUPABASE_ANON_KEY\s*=\s*"([^"]+)"', config)
    if not url or not key:
        return []
    query = urllib.parse.urlencode({"select": "id,local_id,slug,name,category,brand,model,condition,price,currency,stock,images,short_description,description,specs,active,updated_at", "active": "eq.true", "order": "updated_at.desc"})
    request = urllib.request.Request(f"{url.group(1)}/rest/v1/storefront_products?{query}", headers={"apikey": key.group(1), "Authorization": f"Bearer {key.group(1)}"})
    try:
        with urllib.request.urlopen(request, timeout=8) as response:
            rows = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError) as error:
        print(f"SEO build: public Supabase catalogue unavailable ({error}); using bundled fallback.")
        return []
    return [{
        "id": row.get("local_id") or row.get("slug") or row.get("id"), "localId": row.get("local_id") or row.get("slug") or row.get("id"), "slug": row.get("slug") or row.get("local_id") or row.get("id"),
        "name": row.get("name") or "Untitled product", "category": row.get("category") or "accessories", "brand": row.get("brand") or "Surge Tech", "model": row.get("model") or "",
        "condition": row.get("condition") or "", "price": row.get("price") or 0, "currency": row.get("currency") or "UGX", "stock": row.get("stock") or 0,
        "images": row.get("images") or [], "shortDescription": row.get("short_description") or row.get("description") or "", "description": row.get("description") or row.get("short_description") or "",
        "specs": row.get("specs") or {}, "active": row.get("active", True), "updatedAt": row.get("updated_at") or "",
    } for row in rows if row.get("active", True)]


def esc(value):
    return html.escape(str("" if value is None else value), quote=True)


def is_indexable_product(product):
    return not (
        str(product.get("name") or "").strip().lower() == "new product"
        and str(product.get("localId") or product.get("local_id") or product.get("id") or "").lower().startswith("new-product")
    )


def absolute_image(image):
    image = str(image or "/android-chrome-512x512.png")
    return image if image.startswith("http") else f"{SITE_URL}/{image.lstrip('/')}"


def document(title, description, canonical_path, page, content, schema=None):
    canonical = f"{SITE_URL}{canonical_path}"
    image = f"{SITE_URL}/android-chrome-512x512.png"
    json_ld = f'<script type="application/ld+json">{json.dumps(schema, separators=(",", ":"))}</script>' if schema else ""
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><meta name="description" content="{esc(description)}"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{canonical}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:type" content="website"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{image}"><meta property="og:site_name" content="Surge Tech UG"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(description)}"><meta name="twitter:image" content="{image}"><link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png"><link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet"><link rel="stylesheet" href="/ecommerce.css">{json_ld}</head><body><main class="st-container" data-page="{page}">{content}</main><script src="/products-data.js" defer></script><script src="/product-routing.js" defer></script><script src="/seo.js" defer></script><script src="/supabase-config.js" defer></script><script src="/ecommerce.js" defer></script></body></html>'''


def breadcrumb_schema(name, path):
    return {"@context": "https://schema.org", "@graph": [{"@type": "WebPage", "name": name, "url": f"{SITE_URL}{path}"}, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL + "/"}, {"@type": "ListItem", "position": 2, "name": name, "item": f"{SITE_URL}{path}"}]}]}


def write_static_page(path, content):
    directory = DIST / path.strip("/")
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "index.html").write_text(content, encoding="utf-8")


def product_title(product):
    name = product.get("name") or "Technology product"
    if product.get("category") == "macbooks": return f"{name} Price in Uganda | Surge Tech UG"
    if product.get("category") in {"phones", "laptops"}: return f"{name} in Kampala, Uganda | Surge Tech UG"
    return f"{name} | Surge Tech UG"


def write_prerendered_pages(products):
    for category, (title, description) in CATEGORY_META.items():
        relevant = [p for p in products if p.get("category") == category and is_indexable_product(p)]
        links = "".join(f'<li><a href="{product_path(p)}">{esc(p.get("name"))}</a></li>' for p in relevant)
        content = f'<noscript><section class="page-hero"><h1>{esc(title.split(" | ")[0])}</h1><p>{esc(description)}</p></section><section class="section"><h2>Available products</h2><ul>{links}</ul></section></noscript>'
        write_static_page(category, document(title, description, f"/{category}", category, content, breadcrumb_schema(title.split(" | ")[0], f"/{category}")))
    for slug, (title, description) in LANDINGS.items():
        content = f'<noscript><section class="page-hero"><h1>{esc(title.split(" | ")[0])}</h1><p>{esc(description)}</p><p><a href="/laptops">Browse available products</a></p></section></noscript>'
        write_static_page(slug, document(title, description, f"/{slug}", "landing", content, breadcrumb_schema(title.split(" | ")[0], f"/{slug}")))
    for product in filter(is_indexable_product, products):
        path = product_path(product)
        image = absolute_image((product.get("images") or [""])[0])
        description = product.get("shortDescription") or product.get("description") or f"{product.get('name')} available from Surge Tech UG in Kampala, Uganda."
        schema = {"@context": "https://schema.org", "@graph": [{"@type": "Product", "name": product.get("name"), "description": description, "image": [image], "sku": product.get("id"), "brand": {"@type": "Brand", "name": product.get("brand") or "Surge Tech UG"}, "offers": {"@type": "Offer", "url": f"{SITE_URL}{path}", "priceCurrency": product.get("currency") or "UGX", "price": product.get("price") or 0, "availability": "https://schema.org/InStock" if int(product.get("stock") or 0) > 0 else "https://schema.org/OutOfStock"}}]}
        content = f'<noscript><article class="detail-card"><h1>{esc(product.get("name"))}</h1><img src="{esc(image)}" alt="{esc(product.get("name"))} in Kampala, Uganda" width="700" height="700"><p>{esc(description)}</p><p>Price: {esc(product.get("currency") or "UGX")} {esc(product.get("price"))}</p><p><a href="/{CATEGORY_PATHS.get(product.get("category"), "products")}">Browse related products</a></p></article></noscript>'
        write_static_page(path, document(product_title(product), description[:160], path, "product", content, schema))


def write_redirects(products):
    lines = ["# Generated by generate-seo-routes.py. Do not edit manually.", "# Legacy category routes -> canonical clean URLs (301)."]
    for old, target in (("/Phones.html", "/phones"), ("/Laptops.html", "/laptops"), ("/Macbooks.html", "/macbooks"), ("/accessories.html", "/accessories"), ("/services.html", "/services"), ("/computers.html", "/laptops"), ("/computer-accessories.html", "/accessories"), ("/Graphic%20Design.html", "/services"), ("/laptopstand.html", "/accessories"), ("/airpods.html", "/accessories")):
        lines.append(f"{old} {target} 301!")
    lines += ["", "# Legacy product query URLs -> canonical clean URLs (301)."]
    seen_legacy_ids = set()
    seen_legacy_paths = set()
    for product in filter(is_indexable_product, products):
        for identifier in (product.get("id"), product.get("localId"), product.get("local_id"), product.get("slug")):
            identifier = str(identifier or "").strip()
            if not identifier or identifier in seen_legacy_ids: continue
            seen_legacy_ids.add(identifier)
            lines.append(f"/product.html id={identifier} {product_path(product)} 301!")
        # Preserve formerly shared clean URLs without allowing them to render
        # another product when a stable local ID and public slug diverge.
        legacy_path = f"/{CATEGORY_PATHS.get(product.get('category'), 'products')}/{slugify(product.get('localId') or product.get('local_id') or product.get('id'))}"
        if legacy_path != product_path(product) and legacy_path not in seen_legacy_paths:
            seen_legacy_paths.add(legacy_path)
            lines.append(f"{legacy_path} {product_path(product)} 301!")
    lines += ["", "# Generic product fallback for new Supabase products not present at build time."]
    for category in CATEGORY_PATHS.values(): lines.append(f"/{category}/* /product.html 200")
    (DIST / "_redirects").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_sitemap(products):
    entries = [("/", "weekly", "1.0", "")]
    entries += [(f"/{slug}", "monthly" if slug == "laptop-repair-kampala" else "weekly", "0.8" if "uganda" in slug or "accessories" in slug else "0.9", "") for slug in LANDINGS]
    entries += [(f"/{category}", "monthly" if category == "services" else "weekly", "0.8" if category == "services" else "0.9", "") for category in CATEGORY_META]
    entries += [(product_path(p), "weekly", "0.7", str(p.get("updatedAt") or p.get("updated_at") or "")[:10]) for p in products if is_indexable_product(p)]
    xml = ["<?xml version=\"1.0\" encoding=\"UTF-8\"?>", '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, frequency, priority, lastmod in entries:
        xml += ["  <url>", f"    <loc>{SITE_URL}{path}</loc>"]
        if lastmod: xml.append(f"    <lastmod>{lastmod}</lastmod>")
        xml += [f"    <changefreq>{frequency}</changefreq>", f"    <priority>{priority}</priority>", "  </url>"]
    xml.append("</urlset>")
    output = "\n".join(xml) + "\n"
    (ROOT / "sitemap.xml").write_text(output, encoding="utf-8")
    (DIST / "sitemap.xml").write_text(output, encoding="utf-8")


def write_utility_metadata():
    """Keep private and transactional pages out of search before JS executes."""
    pages = {
        "admin.html": ("Admin Dashboard | Surge Tech UG", "noindex,nofollow"),
        "cart.html": ("Your Cart | Surge Tech UG", "noindex,follow"),
        "wishlist.html": ("Your Wishlist | Surge Tech UG", "noindex,follow"),
        "checkout.html": ("Checkout | Surge Tech UG", "noindex,follow"),
        "confirmation.html": ("Order Confirmation | Surge Tech UG", "noindex,follow"),
        "search.html": ("Search | Surge Tech UG", "noindex,follow"),
    }
    for filename, (title, robots) in pages.items():
        target = DIST / filename
        if not target.exists(): continue
        source = target.read_text(encoding="utf-8")
        source = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", source, count=1, flags=re.S)
        canonical = f"{SITE_URL}/{filename}"
        tags = f'<meta name="robots" content="{robots}"><link rel="canonical" href="{canonical}">'
        source = source.replace("</head>", tags + "\n</head>", 1)
        target.write_text(source, encoding="utf-8")


def main():
    live = live_products()
    products = live or bundled_products()
    print(f"SEO build: using {len(products)} active {'Supabase' if live else 'bundled'} products.")
    # Bundled data is a client-side availability fallback, not a safe source
    # for static identities when Supabase is temporarily unavailable. Static
    # product pages/redirects are emitted only from the live public catalogue;
    # generic routing keeps new live products reachable in every build.
    static_products = live if live else []
    write_redirects(static_products)
    write_sitemap(products)
    write_prerendered_pages(static_products)
    write_utility_metadata()


if __name__ == "__main__": main()
