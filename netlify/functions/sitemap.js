const SITE_URL = "https://surgetechug.com";
const SUPABASE_URL = "https://khakiagqsqwhrvxvdmci.supabase.co";
const SUPABASE_ANON_KEY = "sb_publishable_dGo9iA-LLThluMM89rBwhQ_DHJUp35x";
const categories = new Set(["phones", "laptops", "macbooks", "accessories", "services"]);
const staticPaths = [
  ["/", "weekly", "1.0"], ["/phones", "weekly", "0.9"], ["/laptops", "weekly", "0.9"], ["/macbooks", "weekly", "0.9"], ["/accessories", "weekly", "0.9"], ["/services", "monthly", "0.8"],
  ["/used-laptops-kampala", "weekly", "0.9"], ["/laptops-kampala", "weekly", "0.9"], ["/phones-kampala", "weekly", "0.9"], ["/macbooks-kampala", "weekly", "0.9"], ["/iphone-kampala", "weekly", "0.9"],
  ["/hp-laptops-uganda", "weekly", "0.8"], ["/dell-laptops-uganda", "weekly", "0.8"], ["/lenovo-laptops-uganda", "weekly", "0.8"], ["/computer-accessories-kampala", "weekly", "0.8"], ["/laptop-repair-kampala", "monthly", "0.8"],
];
const xml = (value) => String(value || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/\"/g, "&quot;").replace(/'/g, "&apos;");
const slugify = (value) => String(value || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
const productPath = (product) => `/${categories.has(product.category) ? product.category : "products"}/${slugify(product.slug || product.local_id || product.id)}`;
const isIndexableProduct = (product) => !(String(product.name || "").trim().toLowerCase() === "new product" && String(product.local_id || product.slug || "").toLowerCase().startsWith("new-product"));
const entry = (path, frequency, priority, lastmod = "") => `  <url>\n    <loc>${xml(SITE_URL + path)}</loc>${lastmod ? `\n    <lastmod>${xml(lastmod.slice(0, 10))}</lastmod>` : ""}\n    <changefreq>${frequency}</changefreq>\n    <priority>${priority}</priority>\n  </url>`;

exports.handler = async () => {
  try {
    const query = new URLSearchParams({ select: "id,local_id,slug,category,updated_at", active: "eq.true", order: "updated_at.desc" });
    const response = await fetch(`${SUPABASE_URL}/rest/v1/storefront_products?${query}`, { headers: { apikey: SUPABASE_ANON_KEY, Authorization: `Bearer ${SUPABASE_ANON_KEY}` } });
    if (!response.ok) throw new Error(`Supabase returned ${response.status}`);
    const products = await response.json();
    const urls = [...staticPaths.map(([path, frequency, priority]) => entry(path, frequency, priority)), ...products.filter((product) => isIndexableProduct(product) && categories.has(product.category) && slugify(product.slug || product.local_id || product.id)).map((product) => entry(productPath(product), "weekly", "0.7", product.updated_at))];
    return { statusCode: 200, headers: { "content-type": "application/xml; charset=utf-8", "cache-control": "public, s-maxage=300, stale-while-revalidate=86400" }, body: `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.join("\n")}\n</urlset>\n` };
  } catch (error) {
    return { statusCode: 503, headers: { "content-type": "text/plain; charset=utf-8", "cache-control": "no-store" }, body: "Sitemap is temporarily unavailable. Please retry shortly." };
  }
};
