# Surge Tech UG clean product URL migration

## New canonical URL pattern

Every active product now uses its product-data category and slug:

- `/phones/:slug`
- `/laptops/:slug`
- `/macbooks/:slug`
- `/accessories/:slug`
- `/services/:slug`

For example, `product.html?id=iphone-14-pro-128gb` is now canonically `/phones/iphone-14-pro-128gb`.

## Compatibility and Netlify routing

- `generate-seo-routes.py` reads `products-data.js` during each Netlify build.
- It creates one forced 301 redirect per active legacy product URL in `dist/_redirects`.
- It creates one 200 rewrite per clean URL to the existing `product.html?id=:id` renderer.
- The browser keeps the clean URL while the existing product page JavaScript resolves the product slug from the path.
- Existing bookmarks and search-engine links using `product.html?id=...` are permanently redirected to their matching clean canonical URL.

## SEO updates

- The generated sitemap contains only canonical category pages and clean product URLs.
- Product canonical tags and Product JSON-LD use the clean URL.
- Product cards, category results, featured products, related products, and search suggestions now link to the clean URL.

## Validation completed

- 116 active products generated 116 legacy 301 rules and 116 clean rewrites.
- Every active product has one clean sitemap URL.
- The existing product renderer still accepts legacy query URLs and clean path URLs.

## Operational note

When the bundled product catalogue changes, run the Netlify build (or `sh prepare-netlify.sh`) so the redirect map and sitemap are regenerated. Products managed only in a remote database need to be exported into `products-data.js`, or handled by a future server-side routing layer, before their redirects can be generated at build time.
