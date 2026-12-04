#!/bin/sh
set -eu

rm -rf dist
mkdir -p dist
python3 generate-seo-routes.py
python3 audit-product-routing.py
cp ./*.html dist/
cp ecommerce.css ecommerce.js products-data.js product-routing.js supabase-config.js seo.js dist/
cp -R Images dist/Images
cp robots.txt dist/
cp sitemap.xml dist/
cp favicon.ico favicon-16x16.png favicon-32x32.png apple-touch-icon.png dist/
cp android-chrome-192x192.png android-chrome-512x512.png site.webmanifest dist/
find dist -name '.DS_Store' -delete
