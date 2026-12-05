# SJ Interiors Admin Dashboard — Detailed Implementation Plan

## Executive Summary

Build a fully-branded, PWA-capable admin dashboard for SJ Interiors that manages all public website content and provides business tools (proposals, quotations, invoices). The admin follows the proven neo-admin architecture: FastHTML + Faststrap + Supabase + HTMX, with a dark-first glassmorphism design system matching the SJ Interiors purple/gold brand.

**Separate app** at `C:\Users\Meshell\Desktop\FastHTML\sj_admin` (sibling to `sj_interiors`).

---

## 1. Project Structure

```
sj_admin/
├── main.py                          # Entrypoint (serve)
├── conftest.py                      # Pytest fixtures
├── test_app.py                      # Smoke tests
├── requirements.txt                 # Dependencies
├── vercel.json                      # Vercel deployment
├── .env / .env.example              # Environment variables
├── .gitignore / .vercelignore
├── sync_supabase_schema.py          # Schema sync script
│
├── app/
│   ├── __init__.py
│   ├── main.py                      # FastHTML app shell
│   ├── config.py                    # Settings dataclass
│   ├── theme.py                     # Faststrap theme + defaults
│   ├── schema.py                    # Declarative CRUD config (Field + TableConfig)
│   │
│   ├── domain/
│   │   ├── __init__.py
│   │   └── models.py                # Frozen dataclasses for all entities
│   │
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── supabase_client.py       # Service-role client singleton
│   │   ├── auth_repository.py       # Login/auth logic
│   │   ├── category_repository.py   # CRUD for categories
│   │   ├── product_repository.py    # CRUD for products
│   │   ├── service_repository.py    # CRUD for services
│   │   ├── inquiry_repository.py    # Inquiries + status management
│   │   ├── order_repository.py      # Orders + status tracking
│   │   ├── brand_repository.py      # Brand config CRUD
│   │   ├── media_repository.py      # Supabase Storage uploads
│   │   ├── document_repository.py   # Proposals, quotations, invoices
│   │   ├── document_pdf.py          # PDF generation (ReportLab)
│   │   └── sql/
│   │       ├── 001_admin_schema.sql # New tables: admin_users, documents, document_items
│   │       └── 002_admin_rls.sql    # Admin RLS policies
│   │
│   ├── routes/
│   │   ├── __init__.py              # setup_routes(app)
│   │   ├── auth.py                  # /login, /logout
│   │   ├── dashboard.py             # /, /dashboard/metrics
│   │   ├── categories.py            # /categories, /categories/save
│   │   ├── products.py              # /products, /products/save, /products/upload-image
│   │   ├── services.py              # /services, /services/save
│   │   ├── inquiries.py             # /inquiries, /inquiries/save
│   │   ├── orders.py                # /orders, /orders/save
│   │   ├── documents.py             # /documents (proposals/quotes/invoices)
│   │   ├── media.py                 # /media, /media/upload
│   │   └── settings.py              # /settings, /settings/save
│   │
│   └── presentation/
│       ├── __init__.py
│       ├── shell.py                 # page_frame(), sidebar, bottom nav, mobile drawer
│       ├── page_helpers.py          # Shared form widgets
│       └── pages/
│           ├── __init__.py
│           ├── auth.py              # Login page
│           ├── dashboard.py         # Overview with metrics
│           ├── categories.py        # Category list/editor
│           ├── products.py          # Product list/editor
│           ├── services.py          # Service list/editor
│           ├── inquiries.py         # Inquiry inbox
│           ├── orders.py            # Order pipeline
│           ├── documents.py         # Document workspace (proposals/quotes/invoices)
│           ├── media.py             # Media library
│           └── settings.py          # Brand config, account settings
│
└── assets/
    ├── css/
    │   ├── custom.css               # Entry point
    │   ├── _brand.css               # SJ Interiors brand tokens (purple/gold)
    │   ├── _typography.css          # Font stacks
    │   ├── _layout.css              # Sidebar, mobile nav, grid
    │   ├── _surfaces.css            # Cards, surfaces
    │   └── _interactions.css        # Buttons, forms, filters
    ├── js/
    │   └── admin.js                 # Client-side behaviors
    ├── icon-192.png                 # PWA icon
    └── icon-512.png                 # PWA icon
```

---

## 2. New Database Tables

### `admin_users` — Admin authentication
```sql
create table if not exists admin_users (
    id uuid primary key default gen_random_uuid(),
    username text unique not null,
    password_hash text not null,
    full_name text,
    is_active boolean default true,
    created_at timestamptz default now()
);
```

### `documents` — Proposals, quotations, invoices
```sql
create type document_kind as enum ('proposal', 'quotation', 'invoice');
create type document_status as enum ('draft', 'sent', 'viewed', 'accepted', 'declined', 'paid', 'expired');

create table if not exists documents (
    id uuid primary key default gen_random_uuid(),
    kind document_kind not null,
    document_number text unique not null,
    inquiry_id uuid references inquiries(id),
    customer_name text not null,
    customer_phone text,
    customer_email text,
    title text not null,
    subtitle text,
    notes text,
    terms text,
    status document_status default 'draft',
    valid_until date,
    total_amount numeric(12,2) default 0,
    currency text default 'NGN',
    access_token text unique default gen_random_uuid()::text,
    created_at timestamptz default now(),
    updated_at timestamptz default now()
);
```

### `document_items` — Line items for documents
```sql
create table if not exists document_items (
    id uuid primary key default gen_random_uuid(),
    document_id uuid references documents(id) on delete cascade,
    description text not null,
    quantity numeric(10,2) default 1,
    unit_price numeric(12,2) not null,
    total numeric(12,2) generated always as (quantity * unit_price) stored,
    sort_order int default 0,
    created_at timestamptz default now()
);
```

---

## 3. Pages — Detailed Specifications

### 3.1 Login Page (`/login`)
**Layout**: Centered card on dark gradient background with SJ Interiors logo
- Username + password fields
- "Sign In" button with loading state
- Session-based auth (8-hour rolling TTL)
- Redirects to `/` after login

### 3.2 Dashboard Overview (`/`)
**Layout**: Metrics row + quick actions + recent activity

**Metrics Row** (4 cards):
- **Total Products** — count with icon
- **Active Inquiries** — count of `status='new'` inquiries
- **Orders Processing** — count of `status='processing'` orders
- **Revenue This Month** — sum of order totals

**Quick Actions Grid**:
- "Add Product" → `/products?new=1`
- "New Proposal" → `/documents?kind=proposal&new=1`
- "View Inquiries" → `/inquiries`
- "Settings" → `/settings`

**Recent Activity Feed**:
- Last 5 inquiries (with status badges)
- Last 5 orders (with status badges)
- Auto-refreshes every 30s via HTMX `AutoRefresh`

### 3.3 Categories Management (`/categories`)
**Layout**: Two-panel workspace (list + editor)

**List Panel**:
- Searchable list of all categories
- Each row: icon, label, slug, sort_order, active toggle
- "Add Category" button

**Editor Panel** (on select or Add):
- Label (text)
- Slug (text, auto-generated from label)
- Description (textarea)
- Icon (Bootstrap icon picker or text input)
- Image URL (with media library picker)
- Sort Order (number)
- Is Active (toggle)
- Save/Delete buttons

### 3.4 Products Management (`/products`)
**Layout**: Two-panel workspace (list + editor)

**List Panel**:
- Search + category filter pills
- Each row: thumbnail, name, category, price, stock status, featured toggle
- "Add Product" button

**Editor Panel**:
- Name (text)
- Slug (text, auto-generated)
- Category (select from categories)
- Price (text, e.g. "NGN 24,500")
- Description (textarea)
- Highlight/Badge text (text)
- Stock Status (select: In Stock / Made to Order / Discontinued)
- Is Featured (toggle)
- Is Active (toggle)
- Primary Image URL (with media library picker)
- Gallery Images (JSONB array, media picker)
- Save/Delete buttons

### 3.5 Services Management (`/services`)
**Layout**: Two-panel workspace (list + editor)

**List Panel**:
- Each row: icon, title, sort_order, active toggle
- "Add Service" button

**Editor Panel**:
- Title (text)
- Slug (text, auto-generated)
- Summary (textarea, short)
- Description (textarea, full)
- Icon (Bootstrap icon)
- Image URL (media picker)
- Sort Order (number)
- Is Active (toggle)
- Save/Delete buttons

### 3.6 Inquiry Inbox (`/inquiries`)
**Layout**: Two-panel workspace (list + detail)

**List Panel**:
- Filter pills: All / New / Contacted / Ordered / Closed
- Each row: customer name, source badge, status, date
- Unread indicator for `status='new'`

**Detail Panel**:
- Customer info: name, phone, email
- Source badge
- Message content
- Selected services (if service inquiry)
- Linked product (if product inquiry)
- Status dropdown (New → Contacted → Ordered → Closed)
- Internal notes textarea
- Quick action: "Convert to Order" button
- Quick action: "Create Proposal" button
- Quick action: "WhatsApp" button

### 3.7 Orders Pipeline (`/orders`)
**Layout**: Two-panel workspace (list + detail)

**List Panel**:
- Filter pills: All / Processing / Shipped / Delivered / Cancelled
- Each row: order number, customer, items count, status badge, date

**Detail Panel**:
- Order number (generated: SJ-YYYY-NNNN)
- Customer info
- Items list (JSONB, editable)
- Status dropdown with timeline visualization
- Notes textarea
- Created/updated timestamps

### 3.8 Document Workspace (`/documents`)
**Layout**: Two-panel workspace (list + editor)

**List Panel**:
- Filter pills: All / Proposals / Quotations / Invoices
- Filter by status: Draft / Sent / Viewed / Accepted / Declined / Paid
- Each row: document number, kind badge, customer, total, status, date
- "New Document" dropdown: Proposal / Quotation / Invoice

**Editor Panel**:
- **Header Section**: Document kind, number, title, subtitle
- **Customer Section**: Name, phone, email, link to inquiry
- **Line Items Table**: Dynamic rows with auto-calculate totals
- **Notes & Terms**: Internal notes, terms & conditions
- **Actions**: Save as Draft, Generate PDF, Send to Customer, Copy link

### 3.9 Media Library (`/media`)
**Layout**: Grid gallery with upload
- Grid of all uploaded images
- Upload button (drag & drop or file picker)
- Click to view/edit metadata
- Delete with confirmation
- Uploads to Supabase Storage `admin-media` bucket

### 3.10 Settings (`/settings`)
**Layout**: Stacked cards
- **Brand Configuration**: Business name, subtitle, tagline, WhatsApp, phones, address, socials
- **Hero Slides**: List with add/remove/reorder
- **Value Points**: List with add/remove
- **Wholesale Benefits**: List with add/remove
- **Account**: Change username/password

---

## 4. Document Generation

### 4.1 PDF Generation
- Use **ReportLab** for PDF generation
- Branded PDF templates with SJ Interiors purple/gold colors

### 4.2 Public Document Portal
- Each document gets a unique `access_token`
- Public URL: `/documents/{token}` (no auth required)
- Shows document with accept/decline buttons

### 4.3 Document Numbering
- Proposals: `PRO-YYYY-NNNN`
- Quotations: `QTN-YYYY-NNNN`
- Invoices: `INV-YYYY-NNNN`
- Auto-incrementing per year

---

## 5. Navigation Structure

### Desktop Sidebar
- **Brand Block**: SJ Interiors logo initials + "Admin" subtitle
- **Overview**: Dashboard (standalone)
- **Content Group**: Categories, Products, Services
- **Business Group**: Inquiries, Orders, Documents
- **Tools Group**: Media, Settings

### Mobile Bottom Nav (4 items + Menu)
- Overview, Products, Inquiries, Documents, Menu (drawer)

---

## 6. Theme & Branding

### Color Palette (matching public site)
- Primary: `#6E45C9` (purple)
- Secondary: `#D8BC73` (gold)
- Success: `#6CD8A4`
- Danger: `#FF727E`
- Dark BG: `#1a1128`
- Surface: `rgba(110, 69, 201, 0.08)`

### Typography
- Headings: Space Grotesk (400-700)
- Body: Inter (300-600)

### Design Language
- Dark-first glassmorphism (backdrop-filter: blur)
- Rounded cards with subtle shadows
- Purple accent on active states
- Gold for secondary actions

---

## 7. Implementation Phases

### Phase A — Foundation (Days 1-2)
1. Create project structure
2. Set up `config.py`, `theme.py`, `main.py`
3. Implement auth (login/logout/session)
4. Build `shell.py` (sidebar, bottom nav, mobile drawer)
5. Create login page
6. Set up CSS architecture

### Phase B — Dashboard (Day 3)
1. Dashboard overview with metrics
2. Quick actions grid
3. Recent activity feed
4. Auto-refresh polling

### Phase C — Content Management (Days 4-6)
1. Categories CRUD
2. Products CRUD
3. Services CRUD
4. Media library with Supabase Storage

### Phase D — Business Tools (Days 7-9)
1. Inquiry inbox with status management
2. Orders pipeline
3. Document workspace (proposals/quotations/invoices)
4. PDF generation with ReportLab
5. Public document portal

### Phase E — Settings & Polish (Days 10-11)
1. Brand config management
2. Hero slides management
3. Account settings
4. PWA setup
5. Testing

### Phase F — Deployment (Day 12)
1. Vercel configuration
2. Environment variables
3. Schema deployment
4. Seed data
5. Final testing

---

## 8. Key Files to Reference

---

## 9. Remediation and Completion Roadmap (2026-12-04)

### 9.1 Current State and Delivery Goal

This section supersedes the original day-based schedule above for the remaining work. The existing dashboard is implemented, but the audit found that the local environment mixes static storefront content, empty admin repositories, and process-local demo records. The target is one authoritative Supabase dataset managed from `sj_admin` and read by `sj_interiors`, with changes visible on the public site promptly and without a redeploy.

The site is deployed for preview/testing, not production. All current database and demo records are disposable test data. This permits a planned test-data reset or reseed, but changes should still be scoped and reviewed: preserve schema and app structure, do not broadly drop tables or delete unrelated assets, and do not run a destructive reset against an environment until the target Supabase project is positively identified.

### 9.2 Operating Rules

- Supabase is the source of truth for editable site content and operational records. Remove application-level demo fallbacks after Supabase seed data is present and verified.
- Keep only non-business presentation defaults in code (for example, a layout-safe empty state or a generic fallback alt string). Do not silently substitute product, price, testimonial, service, hero, or customer data.
- A repository must distinguish `not configured`, `query failed`, and `successful empty result`. Do not convert query exceptions into a successful empty collection or demo content.
- Mutations report success only after a confirmed database/storage write. Failure paths remain visible and actionable.
- Keep credentials and service-role keys server-side. Public site reads use a publishable/anon key with narrow RLS policies; admin writes use the service role only on the server.
- Do not claim real-time updates based only on a short cache TTL. Prefer Supabase Realtime subscriptions for already-open pages where practical, plus explicit cache invalidation/refetch after successful admin mutations. For server-rendered Vercel pages, use short bounded caching or no cache for editable data.
- Use migrations and idempotent seed scripts. Keep destructive test-data cleanup isolated to explicit commands/scripts and require an environment/project assertion before execution.

### 9.3 Phase 0 — Baseline, Data Inventory, and Environment Guardrails

**Goal:** Identify exactly which Supabase project each app targets, make the current test dataset reviewable, and prevent accidental production targeting during cleanup.

**Work:**

1. Inspect both `.env.example` files, Vercel project settings, deployment environment variables, and local Supabase values without printing secrets. Record project reference, environment (local/preview/production), app URL, and key type in a private operator checklist.
2. Add a safe diagnostics view/command that reports Supabase configured/connected, project reference, and table/storage availability, never the key itself.
3. Inventory existing rows and storage objects by table/bucket and classify them as test/demo. Export a backup snapshot before any cleanup, even though the data is disposable.
4. Create an explicit test-only cleanup/reseed script with an allowlist of owned tables and a required expected project reference. Do not implement generic `DROP SCHEMA`/unbounded deletion.
5. Resolve the public app's current uncommitted `app.py`/`routes.py` changes with the owner before implementation; retain those edits and incorporate their intent rather than overwriting them.

**Acceptance:** Both apps report the same Supabase project reference in the intended preview environment; no secrets appear in diagnostics/logs; cleanup refuses to run if the expected project reference/environment does not match; current data inventory and backup locations are recorded.

### 9.4 Phase 1 — Close Data Exposure and Fix Authentication/Persistence Boundaries

**Goal:** Ensure only intended public content is public, portal tokens are unguessable and scoped, and failed Supabase calls never masquerade as persisted changes.

**Work:**

1. Add a forward-only migration in `sj_admin/app/infrastructure/sql/` to remove broad anonymous `SELECT` policies on `orders`, `documents`, and `document_items`, and remove unrestricted anonymous document updates. Keep public reads only for active `categories`, `products`, `services`, and the explicitly public subset of `brand_config`.
2. Do not expose private settings (SMTP credentials, admin/profile data, internal contact settings) through the same unrestricted `brand_config` public policy. Split public presentation configuration from private operational settings or provide a restricted public view/RPC.
3. Route customer document access through narrowly scoped server endpoints that validate a cryptographically random token, document state, expiry/revocation, and allowed action. Public endpoints may return only the selected document and necessary line items. Remove `get_document_by_id` as a public download fallback.
4. Replace the fixed demo document tokens and other production-reachable seeded customers, orders, inquiries, and documents. Since current records are test data, rotate/revoke those tokens and reseed only safe previews. Never seed production with known access tokens.
5. Review public order lookup for enumeration: use a sufficiently unguessable lookup credential or require a second customer attribute; return minimal status data and rate-limit attempts.
6. Replace hard-coded local admin fallback authentication with persistent account records or a managed auth provider. Remove default credentials from all deployable code paths, hash passwords with a dedicated password hashing library and per-user salts, add login throttling, and keep password reset tokens hashed, expiring, single-use, and persistently consumed.
7. Update all repositories so reads and writes return explicit result/error states. Do not write to `_LOCAL_*` and then return success after a remote failure. Remove process-local business state and seeded data from order, inquiry, document, product, category, service, media, feedback, auth, and audit repositories.
8. Ensure every admin mutation remains behind authentication, uses POST, validates CSRF/origin protections appropriate to the session setup, validates input server-side, and logs a non-sensitive audit event only after confirmed persistence.

**Acceptance:** Anonymous Supabase requests cannot list orders/documents or update documents; valid random portal tokens reveal one scoped document; invalid/expired/revoked tokens return not-found/expired; all fixed demo tokens fail; CRUD failure tests show an error and leave no apparent successful state; admin has no known default login; no in-memory repository returns a persisted-success response.

### 9.5 Phase 2 — Canonical Content Model and One-Time Test-Data Seed

**Goal:** Move the existing public website's intentional content from `content.py` and `services.py` fallbacks into the same Supabase schema used by admin CRUD.

**Work:**

1. Define a canonical content contract covering:
   - `brand_config`: public identity, tagline, contact/social links, hero slides, value points, wholesale benefits, lookbook and transformation content, approved testimonials.
   - `categories`: slug, label, description, icon, image, active state, stable sort order.
   - `products`: name, slug, category slug, description, NGN price stored as a validated numeric amount plus currency, highlight, primary/gallery image URLs, stock state, featured/active flags, sort order.
   - `services`: title, slug, summary, description, icon, image, active flag, stable sort order, optional structured intake prompt configuration.
   - `client_feedback`: submitted reviews and complaints, with publication/decision fields and moderation audit.
2. Reconcile existing schema differences and add a migration for missing fields/constraints/indexes rather than maintaining two competing definitions. Prefer one authoritative migration source; have both apps reference it or keep a clearly documented shared schema contract.
3. Normalize price representation without losing current display behavior. Validate positive amounts, format NGN consistently in the view layer, and do not parse presentation strings such as `"NGN 24,500"` for sorting.
4. Write an idempotent seed/import command that translates the current `content.py` categories/products/services and brand presentation data into Supabase rows. Use stable slugs/upserts, preserve only intended real brand information, and label or omit obviously fictional testimonials/customer stories pending owner review.
5. Upload local/approved imagery to the configured Supabase Storage bucket, store returned public URLs in rows, and verify URLs are accessible under the intended bucket policy. Retain existing assets until usage is confirmed; no broad asset deletion.
6. Add schema validation at repository boundaries and indexes for active/sort/category/search access patterns.

**Acceptance:** Running the seed twice creates no duplicates; catalog counts and slugs are stable; all seeded image URLs load; product prices sort numerically; every public-content field editable in admin has a defined database field/key and documented validation.

### 9.6 Phase 3 — Supabase-Only Public Website and Responsive Admin Content Studio

**Goal:** Remove public business-data fallback and make every public content surface editable through admin.

**Public app files:** `sj_interiors/services.py`, `routes.py`, `components.py`, `content.py`, `supabase_client.py`, `app.py`.

**Admin files:** `sj_admin/app/infrastructure/{brand,category,product,service,media}_repository.py`, matching `app/routes/` and `app/presentation/pages/` modules.

**Work:**

1. Make public read services return typed success/error results and query active Supabase rows only. Delete the static `PRODUCTS`, `CATEGORIES`, and service fallback paths only after Phase 2 data and parity checks pass. Remove editorial/business fallback content from routes/components; preserve generic empty/error UI.
2. Implement consistent public cache behavior. After admin mutations, invalidate relevant caches; where pages remain open, subscribe to narrow Realtime table changes and refetch. Realtime events are hints: refetch canonical rows and handle disconnect/reconnect, duplicate/out-of-order events, and permission failures. For stateless Vercel requests, use a short, explicit data cache or no cache rather than process-global stale state.
3. Add public-content editors for brand settings, hero slides, value points, social links, wholesale benefits, lookbook and transformation entries, and testimonials. Existing settings forms cover only part of this content; ensure every field rendered publicly has an owner-facing editor or is intentionally fixed and documented.
4. Improve product/category/service forms: numeric price and currency, image picker with actual Storage URL, ordering, active/featured state, validation, preview, and publish confirmation. Prevent deleting categories still referenced by products or provide a clear reassignment flow.
5. Add media constraints: file size/type/extension verification, safe generated object names, no overwrite collisions, upload cleanup on failed row save, and an explicit public/private bucket decision. A client-supplied MIME type alone is not sufficient validation.
6. Add safe empty/loading/stale/error states and an admin-visible connection indicator. Do not display successful empty catalog when the query failed.
7. Confirm that `app.py`'s CDN/environment detection uses parsed truth values (`"False"` must not be truthy), both apps load expected CSS/JS/fonts with a deliberate local/offline strategy, and Vercel static assets use correct cache headers (avoid immutable caching for mutable content URLs unless filenames are versioned).

**Acceptance:** Admin create/edit/archive of category, product, service, hero and testimonial changes appears publicly without redeploy; public app shows a useful error/maintenance state on database failure and does not resurrect deleted/static demo products; Realtime reconnect and manual refetch restore current data; no console/network errors attributable to the apps.

### 9.7 Phase 4 — Reliable Customer Leads, Feedback, Orders, and Documents

**Goal:** Make public submissions durable and make business workflows truthful, linked, and recoverable.

**Work:**

1. Public contact, service inquiry, and feedback handlers validate server-side, apply basic anti-spam/rate limits, write through the service endpoint, and show success only after persistence. Generate a reference ID for each confirmed submission. Preserve an alternate phone/WhatsApp path if the database write fails.
2. Ensure public feedback does not trust submitted `kind`, `rating`, customer identity, or status blindly. Validate enumerated values, bound field lengths, normalize phones, and keep reviews unpublished until explicitly approved by an admin. Separate complaint fields from review fields where useful.
3. Connect inquiry detail to create quotation/proposal/order actions using stable IDs; preserve selected services, source, customer contact, notes, and status history. Add owner assignment only if it reflects the actual two-owner workflow.
4. Define allowed status transitions for inquiries, orders, and documents. Validate transitions server-side, make status controls explain downstream effects, and keep payment claimed distinct from payment confirmed.
5. Harden document generation: unique server-generated numbers/tokens, immutable issued-document snapshots or version history, validated decimal calculations and rounding, currency, expiry, explicit payment records, receipt generated only from confirmed payment, token revocation/regeneration, and preview before send.
6. Add email/WhatsApp dispatch as an explicit user action with visible sent/failed result, retry safety, idempotency, and no credential display. Keep test-email sending separate from saving settings and label it as an external action.
7. Replace seeded local inquiry/order/document records with an explicit preview fixture mode outside normal runtime. Never label fake orders, receipts or payment references as real, paid, viewed, or sent.
8. Fix dashboard metrics to use one consistent data source and report `unavailable` on query failure. Explain metric definitions and refresh state; do not show zero as if confirmed when the request failed.

**Acceptance:** Each public lead appears once in admin after confirmed submission; failed submissions are clearly recoverable and not reported as received; inquiry-to-document relationships remain intact; retries do not duplicate orders/documents/emails; only confirmed payments can produce paid receipts; dashboard totals match repository queries and show unavailable on connection errors.

### 9.8 Phase 5 — Verification, Preview Deployment, and Production Readiness Gate

**Goal:** Verify the integrated experience and security model before promoting beyond preview.

**Checks:**

1. Add focused repository/service/route tests for Supabase success, empty result, exception, permission denial, timeout, and write failure. Stub Supabase clients; never point automated tests at the disposable shared database.
2. Run configured unit/smoke tests and static checks in each repository. Add RLS integration checks against a dedicated test Supabase project or local Supabase stack.
3. Run Playwright end-to-end against local apps and a Vercel preview at 375, 768, and 1280 widths. Cover public navigation/search/filter/sort/quick view/quote bag, inquiry validation and success/failure, order lookup privacy, admin login/session expiry, catalog editing, media, feedback moderation, document preview/PDF/decision/payment claim, and sign-out. Use isolated test records and clean up only those records by ID.
4. Verify direct unauthenticated API/table access, document tokens, invalid/expired tokens, XSS-safe user-provided content, file upload restrictions, route protection, session cookie flags, CSRF protection, login throttling, and secret redaction in logs.
5. Verify local, preview, and production env separation; Vercel function/build logs; storage bucket policies; email sender; custom domains; redirects; CSP/response headers; static asset loading; and cold-start behavior. Do not claim production behavior from localhost tests.
6. Verify the two apps target the same preview Supabase project and compatible schema version before either preview is promoted. Keep rollback migration/scripts and database backup available.

**Production readiness gate:** no public order/document listing or broad mutation; no fixed/demo credentials or tokens; no runtime business-data fallbacks; all critical forms and admin CRUD persist and report truthfully; no unresolved critical/high findings; fresh preview E2E passes; real owner confirms public content and prices; secrets are rotated and stored in deployment configuration; rollback plan is documented.

### 9.9 Suggested Execution Order and Dependencies

| Order | Phase | Depends on | Can run alongside |
| --- | --- | --- | --- |
| 1 | Phase 0 — project/data inventory | None | Documentation and test harness review |
| 2 | Phase 1 — access and persistence | Phase 0 project identification | Add isolated repository failure tests |
| 3 | Phase 2 — canonical schema and seed | Phase 0 inventory; schema decisions | Draft admin/public content field mapping |
| 4 | Phase 3 — single-source content and admin editors | Phases 1 and 2 | Visual/accessibility refinement |
| 5 | Phase 4 — leads and document lifecycle | Phases 1 and 2; shared error contract | Dashboard/workflow UI refinement |
| 6 | Phase 5 — integrated verification | Phases 1–4 | Preview-only test data seeding |

Do not begin with a broad reset. First confirm the target project, make a backup, close public data exposure, then use the explicit test-data cleanup/reseed path if needed. The current preview deployment may remain available during implementation, but it must not be promoted to production until the readiness gate passes.

### 9.10 Audit Evidence to Carry Into Implementation

- Local apps responded at `http://127.0.0.1:5057` and `http://127.0.0.1:5063`; supplied admin login succeeded. The admin dashboard showed zero catalog counts while the storefront rendered static products/categories and the admin displayed in-memory demo inquiries/orders/documents.
- Anonymous GET requests to `/documents/preview/token-qtn-meshell-2026`, `/documents/preview/token-pro-meshell-2026`, and `/documents/preview/token-inv-meshell-2026` returned 200; corresponding `/documents/pdf/{token}` requests returned PDFs. Treat those tokens as compromised test values and revoke them in the preview database if present.
- `supabase_schema.sql` includes broad public SELECT policies for orders, documents, and document items and an unrestricted public document update policy. Replace via migration; do not rely on editing only the checked-in schema because deployed policies may already exist.
- Admin repositories include process-local `_LOCAL_*` stores and seeded business records. Storefront `services.py` falls back to static `content.py` catalog/services and converts query failures into empty results that routes then replace with static content.
- The public repository had pre-existing uncommitted changes in `app.py` and `routes.py` at audit time. Preserve and review them during implementation.
- Playwright sampled public home/shop, product quick view, public contact form rendering, admin login/dashboard/catalog/inquiries/orders/documents; 375px width showed no horizontal overflow on sampled pages. Full workflow coverage and preview deployment verification remain outstanding.

### 9.11 Implementation Progress (2026-12-04)

This is a work-in-progress status; it does not mean the production-readiness gate is met.

| Area | Progress | Evidence / remaining work |
| --- | --- | --- |
| Phase 0 project identification | Partial | Both local `.env` files point at Supabase project reference `zekxadnuciejhfmsgytf`; local ports are 5057/5063 and both set `VERCEL=False`. Public repo has a local Vercel project link; admin repo does not. Live row counts and the deployed admin Vercel project remain unverified. |
| Public database security | Applied; service-role schema access verified | Owner reports migrations 001 and 002 applied. A service-role read-only schema check confirmed `client_feedback`, admin reset fields, and document-token expiry fields exist. Anonymous/RLS behavior still needs a dedicated direct-access check. |
| Checked-in master RLS schema | Updated | `sj_interiors/supabase_schema.sql` no longer creates broad public order/document reads or anonymous document updates; public brand configuration is allowlisted. Existing deployed policies still require the forward migration. |
| Document token handling | Implemented in source | Fixed seeded document records/tokens and local token lookup were removed. Public PDF downloads resolve by token only; the printable-by-ID route now requires admin login. Portal view/decision/comment/payment-claim handlers return a document only after a confirmed Supabase update. |
| Admin document persistence | Partial | Document reads and create/update/delete/status paths now fail closed instead of using process-local storage. Replacing document line items is not yet transactional; finish this with a database RPC/transaction and test partial-failure recovery. |
| Admin inquiries, orders, and feedback | Implemented in source, not runtime-verified | Removed seeded in-memory demo records and local-success fallbacks from these repositories. Reads and mutations now use Supabase results and return empty/None/False when unavailable or unsuccessful. Route-level unavailable-vs-empty messaging and feedback schema compatibility still need review. |
| Phase 1 authentication and repositories | Local login verified; security gate partial | Removed embedded founder/default credentials and local admin users; added Argon2 password hashing, hashed expiring reset tokens, explicit bootstrap CLI, login throttling, generated local session key / required Vercel secret, same-origin mutation checks, and Supabase-only product/category/service/inquiry/order/feedback/audit/document operations. Owner created the first account. Playwright login to the local admin server succeeded; shared rate limiting, token-based CSRF, and the deployed admin Vercel target remain unverified. |
| Phase 1 client document links | Implemented in source; migration required | Tokens are random, expire after 30 days, can be revoked or rotated, and are rejected when missing/expired/revoked. Migration adds/backfills expiry fields and rotates known demo tokens. |
| Phase 1 security and admin live setup | Local setup verified; deployment target unknown | Migrations 001 and 002, admin account, and local Playwright login are confirmed. Migration 005 is also applied per owner. Deployed admin Vercel target is unknown. Same-origin checks and in-process login throttling do not provide shared rate limiting or token-based CSRF defense. |
| Phase 2 canonical catalog/content contract | Applied and live data observed | Migration 003 was applied and catalog/brand data imported. Admin dashboard and repository reads show 12 products, 6 categories, and 6 services. Product editing supports numeric amount/currency, display-price synchronization, sort order, and active/featured state. |
| Verification | Code and preview-browser checks pass; original listener is stale | Storefront suite: 14 passed after fixing stale test assumptions. Admin app compiles and focused checks pass. Playwright verified current storefront home/shop on localhost:5058 and authenticated admin dashboard/settings/product/category/media pages on localhost:5063. The configured storefront process on localhost:5057 still serves an older `Home | Store` build. |
| Remaining phases | Phase 3 in progress | Phase 3: restart localhost:5057 from current source; move remaining public marketing copy into editable Supabase brand content; verify editor saves refresh the public site; add only owner-verified testimonials/transformation stories. Phase 4: complete inquiry/review/order/document end-to-end checks, transactional document line-item saves, and failure-state review. Phase 5: full browser verification and intended Vercel preview confirmation. Security follow-up: shared login throttling and token-based CSRF defense. |

### 9.12 Inquiry and Order Workflow Phase (2026-12-05)

| Phase slice | Progress | Evidence / remaining work |
| --- | --- | --- |
| Customer contact and service requests | Implemented and browser-verified on current source | A contact submission persisted and appeared in the admin inquiry list/detail. A multi-service request displayed its success confirmation and arrived in admin with selected service and scope. The no-service validation path rejects incomplete requests. A controlled mocked contact persistence failure returned the expected error message instead of success. |
| Inquiry follow-up and order lookup | Implemented and browser-verified on current source | Inquiry status and follow-up notes saved. The inquiry prefilled the order customer name and phone. An order was created, moved to Shipped, and found on the public tracker only with the matching phone; a mismatched phone did not reveal the order. Disposable audit rows were removed and verified absent. |
| Feedback and testimonial approval | Implemented and browser-verified on current source | A public review appeared as pending in admin; Publish made it visible on the home page, and Unpublish removed it after reload. A complaint appeared in the admin queue, was assigned, resolved with a note, and displayed as resolved. Public testimonial loading now combines curated brand content with approved feedback rows. Exact audit feedback rows were deleted and verified absent. |
| Workflow hardening | Implemented in source; compile and focused checks pass | Contact copy no longer promises a two-hour response or reports a failed save as received. Service requests validate required selections and scope values and only confirm success after persistence. Contact/service submit buttons disable during submission. Admin WhatsApp links convert local Nigerian numbers to international format and safely encode message text. Status updates validate accepted values and note fields can be cleared. New order references use a longer random code to reduce same-minute collisions. |
| Atomic documents and public portal | Implemented and live-verified against the preview database | Migration 007 RPCs are available. A document with two lines was created, atomically edited to one replacement line with recalculated total, and exact test records were deleted. An overflowing line-item insert failed and left no document header. Admin UI create/edit passed; clearing notes persisted. The public token portal rendered, recorded view, acceptance, and a comment. An invoice payment claim persisted as `payment_pending`, not paid. |
| Storefront startup and canonical listener | Source startup fixed; 5057 remains owned by a stale inaccessible process | `python app.py` used FastHTML's Windows reloader, whose spawned process lost `.env` values. `app.py` now runs without that reloader and reads `PORT` when supplied. The exact command was verified on 5069: health reports `sj-interiors`, and the home route returns current brand/catalog content. An older listener still answers on 5057 with `Home | Store` and unavailable content; Windows reports its PID but does not expose that process to this session, so its terminal must be stopped before 5057 can be reused. |
| Verification | Both app trees compile; current storefront browser smoke passes | `python -m compileall -q .` completed successfully in both app trees. Storefront launcher now uses `reload=False`; local `.env` and default port are set to 5058 to route around the stale 5057 listener. Live health and home checks pass on 5058. Playwright loaded home, shop, services, about, contact, and order lookup there; no console errors or warnings were reported. Earlier admin checks on 5067 passed document create/edit, portal acceptance/comment/payment claim, and showed no portal console errors after the loading-bar guard. |
| Remaining Phase 4 work | Application behavior complete; new local port verified | Run `python app.py` in `sj_interiors` and use `http://127.0.0.1:5058`; the old 5057 process remains untouched. No document workflow blocker remains in the preview database. |
| Remaining Phase 5 work | Browser smoke started; full audit incomplete | Complete keyboard and responsive checks across all storefront and admin flows, recheck all admin pages on a current SJ admin instance, confirm both Vercel project targets, then run preview deployment/data/security checks. No deployment was made. |

The browser-created audit inquiries, order, review, complaint, and documents were removed by exact unique markers and verified absent. No changes were deployed. The deployed Vercel projects and production data were not tested. Migrations 001 through 007 are applied according to owner confirmation; the document RPCs were also verified against Supabase.

Earlier Phase 3 notes: migrations 001 through 006 were applied according to owner confirmation; the empty `socials` value was backfilled with the two profiles present in `content.py`. The public storefront suite passed 14 tests. This 2026-12-05 Phase 4/5 addendum supersedes earlier port notes: the current app is running and browser-checked on 5058; the pre-existing 5057 listener was not stopped or modified. The local launcher disables FastHTML's Windows reloader to preserve environment loading. No Vercel deployment was made.

### 9.13 Phase 4/5 Addendum — Local Port Handoff

- **Completed:** Set the storefront `.env` port to 5058 and changed the `app.py` fallback port to 5058. The currently running source app reports healthy as `sj-interiors`; its home page returns `200`, has the `Home | SJ Interiors` title, and does not show unavailable-data states. Playwright opened home, shop, services, about, contact, and order lookup on 5058; no browser console errors or warnings were reported.
- **Completed:** Authenticated to the local admin at 5063 and navigated its categories, products, services, inquiries, feedback, orders, documents, media, settings, and audit-trail pages. The admin browser reported zero console errors. Its footer previously linked the storefront to port 5057, so `PUBLIC_SITE_URL` in the admin `.env` and the config fallback were updated to 5058.
- **Still required:** Restart the existing admin process to load the updated storefront URL, then confirm its footer link opens 5058. The old storefront listener on 5057 remains untouched. Keep using 5058 locally; the change does not update either Vercel deployment. Remaining Phase 5 work: complete keyboard and responsive checks across storefront and admin flows, verify the admin after restart, confirm both Vercel project targets, and finish preview-only deployment/data/security checks.

### 9.14 Phase 5 Addendum — Hero Media and Responsive Smoke

- **Fixed:** The Supabase `hero_slides` row pointed at `https://example.com/slide1.jpg`; the `admin-media` bucket had no objects. Restored the four interior-photo slides and alt text from the existing project content into the editable Supabase brand record. Checked each source returned JPEG content and then verified all four images loaded in the 5058 browser carousel (natural widths 1200–1600px). The owners can replace these stock images later through the admin editor.
- **Fixed:** At a 375px viewport, the hero content row and featured-product grid caused horizontal page overflow because Bootstrap row gutters extended beyond unpadded wrappers. Added matching mobile hero padding and horizontal padding to the product grid, and bumped the stylesheet cache key. Rechecked 375px and 1440px: document width matched viewport at both sizes. Admin dashboard also fit 375px with no horizontal overflow. Keyboard focus reaches the visible “Skip to main content” link on the first Tab. Storefront and admin browser sessions had zero console errors; storefront had zero warnings.
- **Still required:** The local admin process at 5063 was started before `PUBLIC_SITE_URL` changed and still advertises 5057 until restarted; restart it and verify the footer link. The storefront Vercel project is locally linked as `sj_interiors`; the admin repo has no local `.vercel/project.json`, so its deployment target is not yet identified. Complete remaining admin keyboard and workflow checks and preview deployment/data/security verification before calling Phase 5 complete. No deployment was made.

### 9.15 Phase 5 Addendum — Admin and Anonymous Access

- **Completed:** Owner restarted the local admin. After a fresh Playwright login, all three “Public Site” links pointed to `http://localhost:5058/`. At a 375px viewport, all 11 admin routes (overview, categories, products, services, inquiries, feedback, orders, documents, media, settings, audit trail) had no horizontal overflow; console reported no errors or warnings. Keyboard focus reached a visible sidebar link. Unauthenticated direct requests to `/settings` and `/documents` returned 303 redirects to login.
- **Completed:** Supabase anonymous API checks denied reads of `orders`, `documents`, `admin_users`, `audit_logs`, and `client_feedback` with PostgreSQL permission error 42501. Querying the known private brand key `smtp_password` returned no rows. No records were written during these checks.
- **Remaining Phase 5 gate:** `vercel whoami` reports this workstation is logged out. Storefront is locally linked to Vercel project `sj_interiors`; the admin repo has no `.vercel` link. Therefore I could not verify either live preview deployment, deployment environment variables, project/domain mapping, or remotely deployed security/data behavior. Log in to the intended Vercel team and link/identify the admin project before those checks. No deployment was made.

- `C:\Users\Meshell\Desktop\FastHTML\neo-admin\app\main.py` — App shell pattern
- `C:\Users\Meshell\Desktop\FastHTML\neo-admin\app\presentation\shell.py` — Layout pattern
- `C:\Users\Meshell\Desktop\FastHTML\neo-admin\app\schema.py` — Declarative CRUD
- `C:\Users\Meshell\Desktop\FastHTML\neo-admin\app\infrastructure\deal_pdf.py` — PDF generation
- `C:\Users\Meshell\Desktop\FastHTML\neo-admin\app\presentation\pages\deals.py` — Document workspace
- `C:\Users\Meshell\Desktop\FastHTML\sj_interiors\supabase_schema.sql` — Current schema
- `C:\Users\Meshell\Desktop\FastHTML\sj_interiors\components.py` — Brand styling reference
### 9.16 Phase 5 Addendum — Document Accuracy and Mobile Presentation

- **Completed in source:** Removed fabricated default line item pricing and sample receipt products from ordinary new document flows; new quotes, proposals, invoices, and quick receipts start with one blank, labeled line item. Added a live estimated total and 44px touch targets for mobile item editing.
- **Completed in source:** Document save validates document type, requires a non-empty priced line item, rejects malformed/non-finite/negative prices and non-positive quantities, and validates receipt amounts. Partial receipts record the transaction amount; the invoice keeps cumulative paid and outstanding amounts and is only marked paid when its balance reaches zero. Overpayment is rejected.
- **Completed in source:** PDFs now use the saved terms, omit hard-coded bank/deposit language, escape user-authored ReportLab paragraph content, and sanitize document numbers used as filenames. Public portal shows stacked item cards at phone widths and a detail table on desktop. Saved terms replace fixed terms/account text in the portal.
- **Verified:** Python compileall passed. FastStrap 0.10.2 signature check reports zero issues for the document page. FastStrap route smoke reports zero problems (public pages 200; authenticated pages correctly redirect unauthenticated access to login). Local Playwright authenticated at 5068: document editor rendered 200; no console errors/warnings; at 375px document width matched viewport, line-item fields were 44px tall, and added rows retained labels. Portal HTML rendered mobile cards and desktop table. Sample quotation and receipt PDFs generated; terms appeared and the fixed demo account did not. A mocked calculation check confirmed a 300 payment on a 1,000 invoice with 200 previously paid leaves 500 outstanding; a 900 overpayment was rejected.
- **Still required:** Run a full saved invoice → partial receipt → final receipt lifecycle against an isolated preview dataset after owner confirmation, including reopening the linked invoice and downloading each PDF. Confirm the actual terms, validity period, payment instructions, and receipt policy with both co-owners before using this wording on customer documents. End-to-end deployment checks remain blocked by the local Vercel CLI session not being logged in; no deployment was made.
