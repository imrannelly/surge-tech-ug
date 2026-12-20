# Surge Tech UG SEO Audit Report

## Scope and baseline

- Audited the existing static Netlify storefront, client-side catalogue, Supabase loading path, routing helper, sitemap generator, robots file and admin save path.
- Bundled catalogue checked: 116 active products, 116 valid canonical product URLs, zero duplicate IDs/slugs and zero missing bundled image paths.
- The local sandbox could not resolve the public Supabase hostname. The build therefore exercised its designed bundled-catalogue fallback. A Netlify deploy/preview must verify the live public view before production approval.

## Issues found and fixed

| Issue | Fix |
| --- | --- |
| Category metadata used legacy `.html` identities and did not match the intended clean URLs. | Clean category canonicals are now `/phones`, `/laptops`, `/macbooks`, `/accessories` and `/services`; legacy category URLs permanently redirect to them. |
| Category, landing and product pages had little or no useful initial HTML for non-JavaScript crawlers. | The build produces canonical static entry pages with initial title, description, canonical, Open Graph, Twitter Card, JSON-LD and no-script crawlable content. JavaScript continues to refresh the live catalogue for visitors. |
| Sitemap was generated only from `products-data.js`. | The build now requests the public `storefront_products` view first and safely falls back to bundled data. A Netlify sitemap function queries the same public view at request time, cached for five minutes. |
| Sitemap contained legacy category URLs. | Generated sitemap uses only canonical clean category, local landing and product URLs, with product `lastmod` where Supabase provides it. |
| Internal category links mixed legacy and canonical paths. | Primary navigation, selector, footer and runtime category breadcrumbs now use clean paths. Legacy links remain safely redirected. |
| Equal or lower old prices could be displayed as a misleading old price. | Old prices only render when the old price is genuinely greater than the current price. |
| Utility pages depended on JavaScript for noindex. | Build output now includes initial `noindex` controls and canonicals for admin, cart, wishlist, checkout, confirmation and search pages. |

## Files changed

- `generate-seo-routes.py` — public-catalogue sitemap input, clean redirects and prerendered SEO entry pages.
- `prepare-netlify.sh` — runs route/SEO generation after distribution assets are copied.
- `netlify/functions/sitemap.js` — live, public-catalogue sitemap endpoint.
- `netlify.toml` — Netlify functions directory and `/sitemap.xml` rewrite.
- `seo.js` — canonical page metadata and clean breadcrumb category URLs.
- `ecommerce.js` — canonical internal category links and accurate old-price display.
- `index.html` — complete initial homepage metadata.
- `sitemap.xml` — regenerated canonical fallback sitemap.

## Validation performed

- JavaScript syntax checks passed for `ecommerce.js`, `seo.js` and the sitemap function.
- Python compilation passed for the route generator and product-route audit.
- `prepare-netlify.sh` completed successfully.
- Product-route audit: 116/116 valid URLs; zero duplicate IDs, local IDs or slugs; zero missing bundled images.
- Generated sitemap: 132 canonical HTTPS URLs; no `.html` category/product URLs.
- Generated category/product entry pages contain title, canonical, Open Graph and Twitter Card metadata.
- Generated utility pages contain initial noindex metadata.

## Keyword-to-page map

| Search intent | Canonical page |
| --- | --- |
| Laptops for sale in Kampala | `/laptops` |
| UK-used laptops in Kampala | `/used-laptops-kampala` |
| Phones in Kampala | `/phones` and `/phones-kampala` |
| iPhone prices in Uganda | `/iphone-kampala` |
| MacBook prices in Uganda | `/macbooks` and `/macbooks-kampala` |
| HP, Dell, Lenovo laptops in Uganda | `/hp-laptops-uganda`, `/dell-laptops-uganda`, `/lenovo-laptops-uganda` |
| Computer accessories in Kampala | `/accessories` and `/computer-accessories-kampala` |
| Laptop repair in Kampala | `/services` and `/laptop-repair-kampala` |

## Remaining owner / preview checks

1. Create a Netlify deploy preview and confirm its public `/sitemap.xml` response. The function was tested locally against the actual public Supabase response of 99 active records and returned 115 URLs, including `/phones/iphone-16`, `/phones/iphone-14-plain` and `/laptops/macbook-pro-2019-i9`.
2. Use Google Rich Results Test on one phone, one laptop and one MacBook detail URL. Product markup is generated from catalogue fields and must be checked against current live data.
3. Review the reported iPhone 14 Pro condition/description discrepancy directly in Supabase before changing either field; this audit did not automatically relabel any product.
4. Verify Search Console ownership, submit the sitemap and monitor Page Indexing, Product rich results and Core Web Vitals. No verification token or analytics identifier was invented.
5. Confirm each product photograph against the actual stock item in the admin dashboard. Filename-only checks cannot establish product-image accuracy.

## Work still outstanding

- **Preview deployment:** Not completed in this checkout. There is no linked Netlify site configuration and neither Netlify CLI nor `npx` is installed, so no preview URL can be produced without an authenticated Netlify connection.
- **Mobile performance:** No new Lighthouse measurement or image-format conversion was completed in this change. Existing responsive CSS was preserved, but the requested repeated mobile performance tests remain outstanding.
- **Product-image accuracy:** Not completed. The implementation verifies local-path existence only; confirming that each photo depicts the advertised stock requires owner/admin review of the live catalogue.
- **Live admin-save integration:** Not executed because it requires an authorized Supabase admin session and must not alter production data for testing. The changed SEO code does not modify the product save schema or payload.

## Product-routing regression follow-up

- **Root cause:** 43 of 99 active Supabase records currently use a public `slug` different from their stable `local_id`. The old clean-route resolver accepted either value, so a stale bundled pathname could resolve to a different live record that happened to retain the former local ID.
- **Fix:** Clean product paths now resolve only when both the URL category and current public slug match the same live record. Stable IDs remain supported for legacy `product.html?id=` URLs only. Generated redirects additionally point former clean local-ID paths to their current canonical slugs.
- **Static-build safety:** Product static pages and product-specific redirects are emitted only when the build can read the live public catalogue. When Supabase is unavailable, generic product routing is used instead of stale bundled product files that could shadow live records.
- **Live catalogue test:** All 99 active records were inspected. There are 97 indexable records with unique canonical paths; static title, name, first image, price and canonical path checks passed for each. All 118 local image references exist, and all 153 distinct remote image URLs returned HTTP 200.
- **Excluded placeholders:** `new-product-58023` and `new-product-52789` are active Supabase placeholder records named “New Product.” They remain untouched in Supabase but are excluded from sitemap, redirects and static SEO output, consistent with the storefront’s existing placeholder suppression.

## Deliberately unchanged

- Supabase schema, product IDs, stock, prices, descriptions, images, cart, wishlist, checkout, WhatsApp and admin save functionality.
- Existing service layout, service cards and public no-price presentation.
- Unrelated untracked product images and the pre-existing `Images/.DS_Store` modification.
