/* Shared canonical product-route utilities. Keep this file dependency-free so it
   can run before both SEO metadata and the storefront renderer. */
(() => {
  const CATEGORY_PATHS = Object.freeze({
    phone: "phones",
    phones: "phones",
    laptop: "laptops",
    laptops: "laptops",
    macbook: "macbooks",
    macbooks: "macbooks",
    accessory: "accessories",
    accessories: "accessories",
    service: "services",
    services: "services",
  });

  const decode = (value) => {
    try { return decodeURIComponent(String(value || "").replace(/\+/g, " ")).trim(); }
    catch { return String(value || "").trim(); }
  };
  const slugify = (value) => decode(value).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
  const categoryPath = (category) => CATEGORY_PATHS[String(category || "").trim().toLowerCase()] || "products";
  const productIdentifier = (product) => product && [product.slug, product.localId, product.local_id, product.id, product.dbId, product.db_id, product.uuid]
    .map((value) => String(value || "").trim()).find(Boolean) || "";
  const productSlug = (product) => slugify(product?.slug || product?.localId || product?.local_id || product?.id || product?.name || "");
  const productPath = (product) => {
    const slug = productSlug(product);
    return slug ? `/${categoryPath(product?.category)}/${encodeURIComponent(slug)}` : "";
  };
  const comparableIdentifier = (value) => slugify(value).replace(/-/g, "");

  window.SurgeProductRouting = { categoryPath, productIdentifier, productSlug, productPath, comparableIdentifier, slugify };
})();
