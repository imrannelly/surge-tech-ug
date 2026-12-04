# Surge Tech UG Product Routing Audit Report

Audit date: 2026-12-04

## Executive result

The remaining broken product-card problem was architectural: the Netlify build generated rewrites only for the bundled catalogue, while the storefront can load a newer and different catalogue from Supabase at runtime. A product visible from Supabase but absent from `products-data.js` could therefore receive a clean link that Netlify did not serve.

The storefront now has category-specific wildcard rewrites for every product route family. Any valid product currently loaded from Supabase can use a clean URL immediately, without a manual HTML file, static route entry, or `products-data.js` edit.

## Root cause and resolution

| Finding | Resolution |
| --- | --- |
| Per-product Netlify rewrites were generated only from `products-data.js`. | Added generic 200 rewrites for `/phones/*`, `/laptops/*`, `/macbooks/*`, `/accessories/*` and `/services/*` to `product.html`. |
| Clean route generation existed in more than one JavaScript module. | Added `product-routing.js` as the single shared canonical path and slug utility used by the storefront and SEO modules. |
| Supabase product identifiers can differ from bundled identifiers. | The reusable resolver checks slug, local ID, database ID/UUID and legacy IDs; it resolves after the current Supabase-first catalogue load. |
| Old clean or query identifiers could risk wrong fallback content. | Unknown product requests show a professional Product Not Found state with valid alternatives. They never render a different product. |
| A locally stored image path could fail from a nested clean URL. | Existing root-relative asset/image normalization was retained and verified in the product template. |

## Catalogue audit results

| Metric | Bundled catalogue | Live Supabase catalogue |
| --- | ---: | ---: |
| Total active products | 116 | 119 |
| Valid reversible canonical URLs | 116 | 119 |
| Broken product URLs | 0 | 0 |
| Duplicate slugs | 0 | 0 |
| Duplicate IDs | 0 | 0 |
| Duplicate local IDs | 0 | 0 |
| Missing image lists | 0 | 0 |
| Missing local image paths | 0 | 0 |

- Products only in Supabase: **46**.
- Products only in bundled data: **43**.
- Generated bundled legacy query-string 301 redirects: **116**.
- Generic category route rewrites: **5**.

The Supabase/bundled differences confirm why static per-product rules alone were insufficient. The generic rewrites remove that dependency for runtime navigation. The sitemap remains generated from the bundled catalogue; it is a crawl-discovery mechanism, not a routing dependency.

## Verification completed

- Inspected `ecommerce.js`, product/category templates, `products-data.js`, `products.json`, `seo.js`, route generator, build script, Netlify configuration, Supabase schema, admin workflow, existing audit reports and recent Git history.
- Built `dist` with `sh prepare-netlify.sh`.
- Ran `audit-product-routing.py` for the bundled catalogue and the live public Supabase catalogue.
- Validated every active product's identifier, local ID, canonical slug, category, price, images, generated path and round-trip resolution.
- Validated generated redirect output, sitemap XML and required favicon/manifest deployment assets.
- Confirmed clean product templates load their CSS, JavaScript, logo and product images from root-relative paths.
- Confirmed product cards, search suggestions, wishlist cards, related products and collection cards all obtain links through the shared canonical path function.
- Confirmed Flash Sales filters out services and only displays discounted physical products.

## Files changed

- `product-routing.js` — shared canonical category, slug and path logic.
- `ecommerce.js` — uses the shared route utility and preserves legacy IDs while normalizing records.
- `seo.js` — uses the same canonical product path.
- All storefront HTML entry pages — load the shared utility before SEO and storefront code.
- `generate-seo-routes.py` — adds generic product rewrites while retaining generated legacy redirects and sitemap entries.
- `prepare-netlify.sh` — deploys the shared utility and runs the routing regression audit before packaging.
- `audit-product-routing.py` — reproducible catalogue/routing regression audit with optional Supabase export comparison.
- `supabase-schema.sql` — documents optional `legacy_ids` support for deployments that want alias persistence.

## Important deployment note

The current public Supabase `storefront_products` view does not yet expose `legacy_ids`. This does not block routing: stable slugs, local IDs and database IDs are already resolved. The schema migration is included for future alias persistence and should be run through the Supabase SQL editor before enabling database-backed legacy aliases.

## Production deployment status

The local build and catalogue audits pass. Production has not been declared updated in this report; it must be committed and pushed to `main`, then the existing Netlify deployment must complete successfully. After that deployment, verify live representative URLs and submit the updated sitemap in Google Search Console.
