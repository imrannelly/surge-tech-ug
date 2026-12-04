#!/usr/bin/env python3
"""Regression checks for Surge Tech UG product identity and clean routing.

This script audits bundled data, and optionally a Supabase export saved as JSON. It
is intentionally dependency-free so it can run in the Netlify build environment.
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CATEGORY_PATHS = {"phones", "laptops", "macbooks", "accessories", "services"}


def slugify(value):
    return re.sub(r"[^a-z0-9]+", "-", str(value or "").lower()).strip("-")


def canonical_slug(product):
    return slugify(product.get("slug") or product.get("localId") or product.get("local_id") or product.get("id") or product.get("name"))


def product_path(product):
    category = str(product.get("category") or "").strip().lower()
    slug = canonical_slug(product)
    return f"/{category}/{slug}" if category in CATEGORY_PATHS and slug else ""


def comparable(value):
    return slugify(value).replace("-", "")


def identifiers(product):
    values = [product.get(key) for key in ("slug", "localId", "local_id", "id", "dbId", "db_id", "uuid")]
    values.extend(product.get("legacyIds") or product.get("legacy_ids") or [])
    return {comparable(value) for value in values if comparable(value)}


def bundled_products():
    source = (ROOT / "products-data.js").read_text(encoding="utf-8")
    match = re.search(r"window\.SURGE_PRODUCTS\s*=\s*(\[.*\]);\s*$", source, re.S)
    if not match:
        raise ValueError("Could not read window.SURGE_PRODUCTS from products-data.js")
    return json.loads(match.group(1))


def report(products, label):
    active = [product for product in products if product.get("active", True)]
    errors = []
    paths = Counter()
    slugs = Counter()
    ids = Counter()
    local_ids = Counter()
    missing_images = 0
    missing_image_paths = 0
    for product in active:
        path = product_path(product)
        slug = canonical_slug(product)
        if not product.get("id"): errors.append((product.get("name"), "missing ID"))
        if not (product.get("localId") or product.get("local_id")): errors.append((product.get("name"), "missing local ID"))
        if not slug: errors.append((product.get("name"), "missing canonical slug"))
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug or ""): errors.append((product.get("name"), "malformed slug"))
        if str(product.get("category") or "").lower() not in CATEGORY_PATHS: errors.append((product.get("name"), "invalid category"))
        if not str(product.get("name") or "").strip(): errors.append((product.get("id"), "missing name"))
        if product.get("price") in (None, ""): errors.append((product.get("id"), "missing price"))
        images = product.get("images") or []
        if not images: missing_images += 1
        for image in images:
            image = str(image or "").strip()
            if image and not re.match(r"^(?:https?:|data:|/)", image, re.I) and not (ROOT / image).is_file():
                missing_image_paths += 1
                errors.append((product.get("id"), f"missing image path: {image}"))
        if not path: errors.append((product.get("id"), "invalid canonical path"))
        if comparable(slug) not in identifiers(product): errors.append((product.get("id"), "canonical slug does not resolve"))
        paths[path] += 1
        slugs[slug] += 1
        ids[str(product.get("id") or "")] += 1
        local_ids[str(product.get("localId") or product.get("local_id") or "")] += 1
    duplicates = {name: [value for value, count in counter.items() if value and count > 1] for name, counter in {"paths": paths, "slugs": slugs, "ids": ids, "local_ids": local_ids}.items()}
    for key, values in duplicates.items():
        errors.extend((value, f"duplicate {key[:-1]}") for value in values)
    return {
        "catalogue": label,
        "total_products": len(products),
        "active_products": len(active),
        "valid_product_urls": len(active) - len({item[0] for item in errors}),
        "broken_product_urls": len(errors),
        "duplicate_slugs": len(duplicates["slugs"]),
        "duplicate_ids": len(duplicates["ids"]),
        "duplicate_local_ids": len(duplicates["local_ids"]),
        "missing_images": missing_images,
        "missing_image_paths": missing_image_paths,
        "errors": errors,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--supabase-export", type=Path, help="Optional Supabase rows JSON export")
    args = parser.parse_args()
    bundled = bundled_products()
    bundled_report = report(bundled, "bundled")
    output = {"bundled": bundled_report}
    if args.supabase_export:
        supabase = json.loads(args.supabase_export.read_text(encoding="utf-8"))
        supabase = supabase.get("products", supabase) if isinstance(supabase, dict) else supabase
        supabase_report = report(supabase, "supabase")
        bundled_keys = {comparable(canonical_slug(product)) for product in bundled}
        supabase_keys = {comparable(canonical_slug(product)) for product in supabase}
        output["supabase"] = supabase_report
        output["products_only_in_supabase"] = len(supabase_keys - bundled_keys)
        output["products_only_in_bundled"] = len(bundled_keys - supabase_keys)
    print(json.dumps(output, indent=2))
    if any(section.get("broken_product_urls") for section in output.values() if isinstance(section, dict) and "broken_product_urls" in section):
        sys.exit(1)


if __name__ == "__main__":
    main()
