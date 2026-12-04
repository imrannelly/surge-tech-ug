# Surge Tech UG Supabase Schema Compatibility Audit

Audit date: 2026-12-04

## Root cause

The live `products` table does **not** have a `top_rated` column, but the deployed admin save payload included `top_rated`. PostgREST correctly rejected the request because its schema cache had no such column.

`top_rated` was not used by the storefront, homepage collections, filters, sorting or product schema. It existed only as an admin checkbox and a save payload value. The correct fix is therefore to remove that unsupported, unused field rather than add an inactive database column.

## Live production schema discovered

Read-only inspection of the existing production Supabase `products` table found these columns:

`id`, `local_id`, `name`, `slug`, `category`, `subcategory`, `brand`, `model`, `condition`, `price`, `old_price`, `currency`, `stock`, `status`, `rating`, `reviews`, `images`, `short_description`, `description`, `specs`, `tags`, `featured`, `top_selling`, `service_group`, `active`, `whatsapp_template`, `created_at`, `updated_at`.

The current application save payload now uses exactly this compatible field set (excluding server-owned `id` and `created_at`).

## Compatibility result

| Field | Live column | Application behavior |
| --- | --- | --- |
| `top_rated` | Missing | Removed from the admin form, normalization and Supabase payload because it is unused. |
| `legacy_ids` | Missing | Optional future alias support only; it is read defensively but never sent in save requests. |
| `featured` | Present | Retained and saved as a boolean. |
| `top_selling` | Present | Retained and saved as a boolean. |
| `active` | Present | Retained and saved as a boolean. |
| `condition` | Present | Retained; `Used` and `UK Used` remain distinct values. |
| `rating` | Present | Retained as a numeric field. |
| `old_price` | Present | Retained as the previous/discount price. |
| `local_id` and `slug` | Present | Retained as stable product identity and canonical routing fields. |

## Database migration decision

No live database change is required for this fix. The schema cache error was caused by an unnecessary client field, not by a missing required database feature. Removing the client dependency is safer than altering the production table with unused data.

The existing `supabase-schema.sql` was aligned with this decision: it no longer defines or exposes `top_rated`. No table was dropped, recreated, reset, or modified; existing products remain unchanged.

## RLS and live-save testing

The public read-only request confirms that the storefront can read the production `products` table. The repository does not contain an authorized Supabase admin session or database-management credential, so no production product was changed and no test product was created during this audit. This avoids modifying live customer data without an authenticated administrator.

After deployment, sign in through the existing admin UI and test one existing product by changing and saving its rating, condition, price, Featured and Top Selling flags. The deployed payload no longer includes `top_rated`; the previous schema-cache error must not occur.
