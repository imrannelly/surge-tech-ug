(() => {
  const SITE_URL = "https://surgetechug.com";
  const SITE_NAME = "Surge Tech UG";
  const HOME_LOGO = `${SITE_URL}/android-chrome-512x512.png`;
  const pageMeta = {
    "index.html": ["Laptops & Phones for Sale in Kampala | Surge Tech UG", "Shop tested UK-used laptops, iPhones, MacBooks, phones and accessories in Kampala, Uganda. Order from Surge Tech UG online or via WhatsApp."],
    "phones.html": ["Phones for Sale in Kampala, Uganda | Surge Tech UG", "Shop tested iPhones, Samsung, Tecno, Infinix and Redmi phones in Kampala. Ask Surge Tech UG about stock, warranty and delivery across Uganda."],
    "laptops.html": ["Laptops for Sale in Kampala, Uganda | Surge Tech UG", "Shop tested UK-used Dell, HP, Lenovo and Asus laptops in Kampala, Uganda. Compare specifications, prices and availability at Surge Tech UG."],
    "macbooks.html": ["MacBook Prices in Uganda | Surge Tech UG", "Buy tested MacBook Air and MacBook Pro laptops in Kampala, Uganda. Explore available specifications, pricing and delivery from Surge Tech UG."],
    "accessories.html": ["Computer & Phone Accessories in Kampala | Surge Tech UG", "Shop laptop accessories, chargers, stands, storage, audio and phone essentials in Kampala, Uganda from Surge Tech UG."],
    "services.html": ["Laptop Repair & Design Services in Kampala | Surge Tech UG", "Get laptop repair, phone repair, software installation, graphic design and website services in Kampala, Uganda from Surge Tech UG."],
    "product.html": ["Tech Products in Kampala, Uganda | Surge Tech UG", "Shop tested laptops, phones, MacBooks and accessories in Kampala, Uganda from Surge Tech UG."],
    "search.html": ["Search Tech Products | Surge Tech UG", "Search Surge Tech UG for laptops, phones, MacBooks and accessories available in Kampala, Uganda."],
    "cart.html": ["Your Cart | Surge Tech UG", "Review your selected Surge Tech UG products before checkout."],
    "wishlist.html": ["Your Wishlist | Surge Tech UG", "View your saved products at Surge Tech UG."],
    "checkout.html": ["Checkout | Surge Tech UG", "Complete your order for delivery in Kampala or across Uganda with Surge Tech UG."],
    "confirmation.html": ["Order Confirmation | Surge Tech UG", "Your Surge Tech UG order confirmation and next steps."],
    "admin.html": ["Admin Dashboard | Surge Tech UG", "Secure administration area for Surge Tech UG."],
  };
  const noIndexPages = new Set(["search.html", "cart.html", "wishlist.html", "checkout.html", "confirmation.html", "admin.html"]);
  const canonicalPaths = { "phones.html": "phones", "laptops.html": "laptops", "macbooks.html": "macbooks", "accessories.html": "accessories", "services.html": "services" };
  const productPath = (product) => window.SurgeProductRouting?.productPath(product) || "";
  const currentFile = () => {
    const path = (location.pathname.split("/").pop() || "index.html").toLowerCase();
    return ({ phones: "phones.html", laptops: "laptops.html", macbooks: "macbooks.html", accessories: "accessories.html", services: "services.html" }[path] || path);
  };
  const absolute = (value = "") => /^https?:\/\//i.test(value) ? value : new URL(value.replace(/^\//, ""), `${SITE_URL}/`).href;
  const upsertMeta = (selector, attributes) => {
    let node = document.head.querySelector(selector);
    if (!node) { node = document.createElement("meta"); document.head.appendChild(node); }
    Object.entries(attributes).forEach(([key, value]) => node.setAttribute(key, value));
    return node;
  };
  const upsertLink = (rel, href) => {
    let node = document.head.querySelector(`link[rel="${rel}"]`);
    if (!node) { node = document.createElement("link"); node.rel = rel; document.head.appendChild(node); }
    node.href = href;
  };
  const setJsonLd = (id, value) => {
    let node = document.getElementById(id);
    if (!node) { node = document.createElement("script"); node.id = id; node.type = "application/ld+json"; document.head.appendChild(node); }
    node.textContent = JSON.stringify(value);
  };
  const pageName = (file) => ({ "index.html": "Home", "phones.html": "Phones", "laptops.html": "Laptops", "macbooks.html": "MacBooks", "accessories.html": "Accessories", "services.html": "Services", "product.html": "Products" }[file] || "Surge Tech UG");
  const configure = ({ title, description, image = HOME_LOGO, type = "website", canonical = location.href, robots } = {}) => {
    document.title = title;
    upsertMeta('meta[name="description"]', { name: "description", content: description });
    upsertMeta('meta[name="robots"]', { name: "robots", content: robots || (currentFile() === "admin.html" ? "noindex,nofollow" : noIndexPages.has(currentFile()) ? "noindex,follow" : "index,follow,max-image-preview:large" ) });
    upsertLink("canonical", canonical);
    upsertMeta('meta[property="og:title"]', { property: "og:title", content: title });
    upsertMeta('meta[property="og:description"]', { property: "og:description", content: description });
    upsertMeta('meta[property="og:type"]', { property: "og:type", content: type });
    upsertMeta('meta[property="og:url"]', { property: "og:url", content: canonical });
    upsertMeta('meta[property="og:image"]', { property: "og:image", content: absolute(image) });
    upsertMeta('meta[property="og:site_name"]', { property: "og:site_name", content: SITE_NAME });
    upsertMeta('meta[name="twitter:card"]', { name: "twitter:card", content: "summary_large_image" });
    upsertMeta('meta[name="twitter:title"]', { name: "twitter:title", content: title });
    upsertMeta('meta[name="twitter:description"]', { name: "twitter:description", content: description });
    upsertMeta('meta[name="twitter:image"]', { name: "twitter:image", content: absolute(image) });
  };
  const baseSchema = () => ({ "@context": "https://schema.org", "@graph": [
    { "@type": "Organization", "@id": `${SITE_URL}/#organization`, name: SITE_NAME, url: SITE_URL, logo: HOME_LOGO, sameAs: [] },
    { "@type": "LocalBusiness", "@id": `${SITE_URL}/#localbusiness`, name: SITE_NAME, url: SITE_URL, image: HOME_LOGO, telephone: "+256776036580", priceRange: "UGX", address: { "@type": "PostalAddress", addressLocality: "Kampala", addressCountry: "UG" }, areaServed: [{ "@type": "City", name: "Kampala" }, { "@type": "Country", name: "Uganda" }], parentOrganization: { "@id": `${SITE_URL}/#organization` } },
    { "@type": "WebSite", "@id": `${SITE_URL}/#website`, url: SITE_URL, name: SITE_NAME, publisher: { "@id": `${SITE_URL}/#organization` }, potentialAction: { "@type": "SearchAction", target: `${SITE_URL}/search.html?q={search_term_string}`, "query-input": "required name=search_term_string" } },
  ] });
  const addBreadcrumb = (schema, items) => schema["@graph"].push({ "@type": "BreadcrumbList", itemListElement: items.map((item, index) => ({ "@type": "ListItem", position: index + 1, name: item.name, item: item.url })) });
  const standard = () => {
    const file = currentFile();
    const [title, description] = pageMeta[file] || pageMeta["index.html"];
    const canonical = file === "index.html" ? `${SITE_URL}/` : `${SITE_URL}/${canonicalPaths[file] || file}`;
    configure({ title, description, canonical });
    const schema = baseSchema();
    addBreadcrumb(schema, [{ name: "Home", url: `${SITE_URL}/` }, ...(file === "index.html" ? [] : [{ name: pageName(file), url: canonical }])]);
    setJsonLd("surge-site-schema", schema);
  };
  const productAlt = (product, index = 0) => `${product.name} ${product.condition || ""} ${product.category || "tech product"} in Kampala, Uganda${index ? ` – image ${index + 1}` : ""}`.replace(/\s+/g, " ").trim();
  const updateProduct = (product) => {
    if (!product) return;
    const specs = Object.values(product.specs || {}).filter(Boolean).slice(0, 3).join(", ");
    const title = `${product.name}${specs ? ` | ${specs}` : ""} | Surge Tech UG`;
    const description = `${product.condition || "Tested"} ${product.name}${specs ? ` with ${specs}` : ""}. Available from Surge Tech UG in Kampala, Uganda. Ask about stock, warranty and delivery.`.slice(0, 160);
    const canonical = absolute(productPath(product));
    const image = product.images?.[0] || HOME_LOGO;
    configure({ title, description, image, type: "product", canonical, robots: "index,follow,max-image-preview:large" });
    const schema = baseSchema();
    addBreadcrumb(schema, [{ name: "Home", url: `${SITE_URL}/` }, { name: pageName(`${product.category}.html`), url: absolute(({ phones: "phones", laptops: "laptops", macbooks: "macbooks", accessories: "accessories", services: "services" }[product.category] || "")) }, { name: product.name, url: canonical }]);
    schema["@graph"].push({ "@type": "Product", name: product.name, description, image: (product.images || []).map(absolute), sku: product.id, brand: { "@type": "Brand", name: product.brand || SITE_NAME }, itemCondition: product.condition === "Brand New" ? "https://schema.org/NewCondition" : "https://schema.org/UsedCondition", offers: { "@type": "Offer", url: canonical, priceCurrency: product.currency || "UGX", price: Number(String(product.price || 0).replace(/[^0-9.]/g, "")) || 0, availability: (product.stock || 0) > 0 ? "https://schema.org/InStock" : "https://schema.org/OutOfStock", seller: { "@id": `${SITE_URL}/#localbusiness` } } });
    setJsonLd("surge-site-schema", schema);
  };
  const updateLanding = (landing) => {
    if (!landing) return;
    const canonical = `${SITE_URL}/${landing.slug}`;
    configure({ title: landing.title, description: landing.description, canonical, image: HOME_LOGO, type: "website", robots: "index,follow,max-image-preview:large" });
    const schema = baseSchema();
    addBreadcrumb(schema, [{ name: "Home", url: `${SITE_URL}/` }, { name: landing.h1, url: canonical }]);
    schema["@graph"].push({ "@type": "WebPage", name: landing.h1, description: landing.description, url: canonical, isPartOf: { "@id": `${SITE_URL}/#website` }, about: { "@id": `${SITE_URL}/#localbusiness` } });
    schema["@graph"].push({ "@type": "FAQPage", mainEntity: (landing.faqs || []).map((faq) => ({ "@type": "Question", name: faq.q, acceptedAnswer: { "@type": "Answer", text: faq.a } })) });
    setJsonLd("surge-site-schema", schema);
  };
  window.SurgeSEO = { standard, updateProduct, updateLanding, productAlt, productPath };
  standard();
})();
