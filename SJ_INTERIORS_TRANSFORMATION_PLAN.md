# SJ Interiors — Premium Cinematic Storefront Transformation Plan

**Document Status:** Phase 1 Audit & Transformation Blueprint (No application code, CSS, schema, or assets modified)  
**Project Root:** `C:\Users\Meshell\Desktop\FastHTML\sj_interiors`  
**Audit Date:** December 19, 2026  
**Framework Stack:** FastHTML `0.14.13` · Faststrap `0.11.1` · Bootstrap 5.3 · HTMX · Supabase · Vercel (`@vercel/python` + `@vercel/static`)

---

## 1. Executive Summary

SJ Interiors (`SJ Interiors — Deco and Beddings`) is an operational FastHTML + Faststrap + Supabase storefront serving retail and wholesale buyers in Ilorin, Kwara State, and nationwide across Nigeria. Its core commercial engine is **WhatsApp-first**: customers browse curated categories and products, inspect items in a Quick View modal, assemble multi-item orders in a `localStorage`-backed WhatsApp Quote Bag drawer, submit structured service inquiries, look up order statuses, and submit reviews or support tickets.

Our baseline audit confirms that the application is **functionally healthy** (14/14 pytest tests passing, all 7 public routes returning HTTP 200, 0 JS console errors, 0 horizontal overflow at 1280px and 375px), and `https://sjinterios.vercel.app/` is live. However, the **visual identity, photography coherence, typography, vertical pacing, and component discipline** fall well short of a luxury interior furnishing and lifestyle brand:

1. **Generic SaaS/Startup Aesthetic:** `"Trebuchet MS"` typography, bright purple-to-lavender gradients, `2rem` rounded cards, heavy purple drop shadows, and pill badges on every heading make the storefront feel like a generic tech template rather than a tactile, editorial interior design house.
2. **Critical Photography Mismatches:** Only `hero_slides` (4 images) currently use Supabase Storage (`admin-media/storefront/hero-01.jpg`–`04.jpg`). All 6 categories, 12 products, and 6 services rely on **6–8 repeated Unsplash stock photos**, including a **kitchen photo** used for curtains (`Soft Sheer Curtain Pair`, `Pleated Blackout Curtain Set`, `Sitting Room Curtains`), a **staircase photo** used for duvets, and a **dining table** used for window blinds. `about_image_url` and `contact_image_url` are currently empty (`""`) in Supabase, leaving blank columns on `/about` and `/contact`.
3. **Below-the-Fold Push & Floating Control Collisions:** Excessive top padding (`.interior-hero` + `.content-section`) pushes Shop products and Services steps below the fold on both desktop and mobile. On 375px mobile, the floating Quote Bag button and floating WhatsApp button collide with the hero visual panel and card content.
4. **Dark-Mode & Faststrap Contract Debt:** `app.py` configures `mode="light"` while `site_nav()` exposes a dark-mode toggle (`data-bs-theme="dark"`), yet `product_card()` and `service_inquiry_form()` hardcode `bg-white`, `bg-light`, and `text-dark`, breaking dark mode. Additionally, Faststrap's `check_signatures.py` reports 65 signature issues caused by `from fasthtml.common import *` colliding with `faststrap.Input` / `faststrap.Label`.

This plan proposes a disciplined transformation to an **Editorial Warmth ("Atelier Linen & Brass")** direction—combining Faststrap's **Editorial Light** and **Warm Commerce** principles—paired with a structured CSS partial architecture (`assets/css/`), verified Faststrap `0.11.1` components, restrained GSAP `3.15.1` choreography, and a bespoke image/video generation plan, while preserving **100% of existing routes, HTMX endpoints, Supabase queries, and WhatsApp conversion flows**.

---

## 2. Verified Project Baseline

### 2.1 Git & Local Workspace State
- `[VERIFIED]` `git branch --show-current` → `main`, up to date with `origin/main`.
- `[VERIFIED]` Latest commit: `c38a5f7` (`Restore mobile storefront hero feature panel`), preceded by `20d1aeb` (`Restore storefront hero media presentation`) and `b33a880` (`feat: serve owner-managed storefront content`).
- `[VERIFIED]` Untracked local artifacts (preserved, untouched): `.playwright-cli/`, `phase-feedback-5056.err.log`, `phase-feedback-5056.out.log`, `phase-inquiry-5060.err.log`, `phase-inquiry-5060.out.log`.

### 2.2 Runtime & Package Versions
- `[VERIFIED]` Python: `3.13.7` (`C:\Users\Meshell\Desktop\FastHTML\.venv\Scripts\python.exe`).
- `[VERIFIED]` FastHTML: `0.14.13`.
- `[VERIFIED]` Faststrap: `0.11.1` (matches `faststrap-app-builder` API baseline).
- `[VERIFIED]` `requirements.txt` → lists `python-fasthtml>=0.12.33`, `faststrap>=0.6.1`, `supabase>=2.0`, `python-dotenv`, `cachetools>=5.3.0`.

### 2.3 Deployment URL Verification
- `[VERIFIED]` `https://sjinterios.vercel.app/` → **LIVE** (`HTTP 200`, `Title: Home | SJ Interiors`, HTML length `58202` bytes).
- `[VERIFIED]` `https://sj-interios.vercel.app/` → **INVALID** (`HTTP 404 Not Found`).

### 2.4 Automated Baseline Checks
- `[VERIFIED]` `pytest test_app.py -v` → **14 passed, 4 warnings in 81.86s** (all tests run against live Supabase).
- `[VERIFIED]` `check_deploy.py` → **0 issues** (`Exit code 0`).
- `[VERIFIED]` `check_signatures.py` → **65 problems** across `components.py` and `routes.py` (primarily `Input(type=...)` and `Label(fr=..., cls=...)` due to `fasthtml.common` vs `faststrap` name collisions, plus missing `name` on `bag-customer-name` / `bag-customer-phone`).
- `[VERIFIED]` `smoke_render.py app:app` → All 11 full-page/API GET routes return `200`. Three HTMX fragment routes (`/shop/results`, `/shop/filter`, `/shop/search`) emit `hx-target #quickViewModalBody not found on this page` warnings because they return partial HTML without the `page_shell` modal container.
- `[VERIFIED]` Live Playwright browser check (`1280×800` desktop & `375×812` mobile across `/`, `/shop`, `/services`, `/about`, `/contact`, `/order-lookup`, `/feedback`):
  - **Horizontal overflow:** `False` on all 7 routes at both 1280px and 375px.
  - **JS console/page errors:** `0` across all 7 routes.
  - **Images:** On `/`, `17` `<img>` tags rendered with `3` reporting `naturalWidth === 0` at initial load (inactive Bootstrap carousel slides `hero-02.jpg`–`hero-04.jpg` have `loading="lazy"` inside hidden `.carousel-item` elements). On `/about` and `/contact`, `imgs=0` because `about_image_url` and `contact_image_url` are empty in Supabase.

### 2.5 Live Supabase Public Data Snapshot
- `[VERIFIED]` `services.py → get_brand_config_result()` → `ok=True`, 30 keys in `brand_config` (`storefront_copy` has 33 keys).
- `[VERIFIED]` `hero_slides`: **4** items (hosted on `zekxadnuciejhfmsgytf.supabase.co/storage/v1/object/public/admin-media/storefront/hero-01.jpg`–`04.jpg`).
- `[VERIFIED]` `lookbook_items`: **0** items in live `brand_config` (section currently hidden).
- `[VERIFIED]` `transformations`: **0** items in live `brand_config` (section currently hidden).
- `[VERIFIED]` `testimonials`: **0** items in live `brand_config` and 0 published rows returned by `get_testimonials()` (section currently hidden).
- `[VERIFIED]` `categories`: **6** active rows (`bedsheets`, `duvets`, `curtains`, `pillows`, `blinds`, `decor`).
- `[VERIFIED]` `products`: **12** active rows.
- `[VERIFIED]` `services`: **6** active rows (`sitting_curtains`, `bedroom_curtains`, `interior_decor_blinds`, `bedroom_bedding`, `kitchenware_utensils`, `logistics_workmanship`).

---

## 3. Unknowns & Unresolved Questions

- `[UNKNOWN]` **Admin Dashboard / External Mutations:** Whether a separate admin application writes to `brand_config`, `products`, `categories`, `services`, `client_feedback`, or `orders`, and what image dimensions/aspect ratios the admin uploader enforces.
- `[UNKNOWN]` **Live `client_feedback` Table Schema:** `services.py → get_testimonials()` and `insert_client_feedback()` query `client_feedback`, which is **not** defined in local `supabase_schema.sql` (presumably added in an external admin migration).
- `[UNKNOWN]` **Original Photography Ownership:** Whether SJ Interiors has real showroom/completed-project photography available to replace the Unsplash stock URLs, or whether AI-generated/curated studio imagery will be used for product/category placeholders until real photos are uploaded.
- `[UNKNOWN]` **WhatsApp Click Tracking Wiring:** `routes.py → track_whatsapp_click()` (`GET /track/whatsapp-click`) exists, and `services.py → insert_whatsapp_click()` exists, but no frontend `hx_get="/track/whatsapp-click"` call is currently wired to WhatsApp buttons in `components.py`. Confirm whether this should be wired during implementation.
- `[UNKNOWN]` **Dark Mode Intent:** Whether the owner intentionally wants a dark mode toggle (`theme_toggle` in `site_nav()`), or prefers a single curated light editorial mode (`mode="light"` as currently set in `app.py`).
- `[UNKNOWN]` **Business Proof & Credentials:** Exact year founded, number of completed projects, delivery SLAs, return/exchange policy, and showroom opening hours (none exist in `brand_config` or `content.py`).

---

## 4. Existing Architecture Map

- **Entrypoint & Config:**
  - `[VERIFIED]` `app.py` → initializes `FastHTML(secret_key=..., session_cookie="sj_interiors_session")`, calls `add_bootstrap(app, theme=SJ_INTERIORS_THEME, mode="light", use_cdn=bool(os.getenv("VERCEL")), font_family=...)`, calls `setup_sj_interiors_defaults()`, mounts `./assets` at `/assets` when not on Vercel, appends `/assets/custom.css?v=...`, and registers `setup_site_routes(app)`.
  - `[VERIFIED]` `theme.py` → defines `BRAND_COLORS` (`#6E45C9` purple, `#D8BC73` gold, `#2A1D45` text, `#1D1234` deep) and `SJ_INTERIORS_THEME = create_theme(...)`, plus `set_component_defaults` for `Button`, `Badge`, `Navbar`.
  - `[VERIFIED]` `vercel.json` → routes `assets/**` via `@vercel/static` (1-year immutable cache) and `/(.*)` to `/app.py` via `@vercel/python`, with security headers (`X-Frame-Options: DENY`, `nosniff`, etc.).
- **Data Layer (`supabase_client.py` & `services.py`):**
  - `[VERIFIED]` `supabase_client.py` → singleton `get_public_client()` (anon key) and `get_service_client()` (service key for inserts into `inquiries`, `client_feedback`, and lookups on `orders`).
  - `[VERIFIED]` `services.py` → wraps public reads in `DataResult[T]` (`get_brand_config_result()` cached with `TTLCache(maxsize=1, ttl=5)`, `get_categories_result()`, `get_products_result()`, `get_services_result()`), plus `get_testimonials()`, `insert_client_feedback()`, `insert_inquiry()`, `insert_whatsapp_click()`, `get_order_by_number()`, and `get_public_content_version()` (SHA-256 hash polled every 20s by `page_shell`).
  - `[VERIFIED]` `content.py` → static seed/reference dataclasses (`HERO_SLIDES`, `CATEGORIES`, `PRODUCTS`, `SERVICE_CATEGORIES`, `TESTIMONIALS`, `TRANSFORMATIONS`), used by `seed_supabase.py`—**not** used as runtime fallback by `routes.py`.
- **Presentation & Routing (`components.py` & `routes.py`):**
  - `[VERIFIED]` `components.py` → `page_shell()` wraps every page (except `/feedback`, see Section 5!) with `Title`, `skip_to_content_link()`, `site_nav()`, `Main`, `site_footer()`, `floating_whatsapp_button()`, `floating_quote_bag_button()`, `quote_bag_drawer()`, `product_quick_view_modal()`, and inline `<script>` for `/content/version` polling, `toggleTheme()`, and `localStorage` Quote Bag (`sj_quote_bag`).
  - `[VERIFIED]` `routes.py` → registers 7 page routes (`/`, `/shop`, `/services`, `/about`, `/contact`, `/order-lookup`, `/feedback`), 2 API routes (`/health`, `/content/version`), and 8 HTMX/action endpoints (`/shop/product-modal/{slug}`, `/shop/results`, `/shop/filter`, `/shop/search`, `/contact/submit`, `/services/inquiry`, `/track/whatsapp-click`, `/order-lookup/result`, `/feedback/submit`).

---

## 5. Current-Page Audit

| Page / Route | Current Purpose & Verified Functionality | Visual & UX Weaknesses | Content / Mobile Gaps & Preservation Requirements |
| :--- | :--- | :--- | :--- |
| **Home (`/`)**<br>`routes.py → home_page()` | Hero carousel (`#sjHero`), featured categories (up to 5), 6 featured products, conditional lookbook, conditional before/after, conditional testimonials, wholesale CTA. | Hero side visual (`_hero_visual`) repeats `hero-01.jpg` inside an arch and tilts `hero-02.jpg` (a kitchen) over a bedroom. Category cards have 18rem images + circular icons + pill badges; product cards repeat identical styling. | Lookbook, Before/After, and Testimonials are hidden because live `brand_config` has 0 items for them. On 375px mobile, floating Quote Bag + WhatsApp buttons overlap `_hero_visual`. **Preserve:** `#sjHero`, CTAs, featured grid, Quick View, Quote Bag. |
| **Shop (`/shop`)**<br>`routes.py → shop_page()` | Category filter pills, live HTMX search (`hx_get="/shop/results"`), sort dropdown (`featured`, `price_asc`, `price_desc`, `name_asc`), product grid with Quick View & Quote Bag. | ~150px empty gap between `.interior-hero` and `.content-section` pushes products below the fold. All 12 products use only 6 repeated photos (2 per category). Card action row mixes `btn-outline-dark` and `btn-success`. | Quick View button sits inside `.card-body` instead of cleanly overlaid or integrated; `bg-white`/`text-dark` break dark mode. **Preserve:** `/shop/results`, `/shop/filter`, `/shop/search`, `/shop/product-modal/{slug}`, Quote Bag JS. |
| **Services (`/services`)**<br>`routes.py → services_page()` | "How it works" 4-step grid, 6-division `services_grid`, multi-category `service_inquiry_form` (`POST /services/inquiry` with Nigerian phone validation), wholesale CTA. | Large vertical gap pushes steps & cards down. `services_grid` cards cram 5 bulleted inclusions into a gray box (`bg-light`) with a bright green button. `service_inquiry_form` hardcodes `bg-light`/`bg-white`/`text-dark`. | In `service_page.png` (older capture), checkboxes lacked spacing; current `components.py` wraps them in `.form-check` with `p-3`, which conflicts with `.service-inquiry-form .form-check { padding: 0.5rem 0; }` in `custom.css`. **Preserve:** All 6 divisions, form fields, validation, HTMX target `#service-form-result`. |
| **About (`/about`)**<br>`routes.py → about_page()` | Story card, `about_image_url`, 3 `value_points` cards, conditional before/after & testimonials, `wholesale_benefits`, wholesale CTA. | `about_image_url` is `""` in Supabase, leaving an empty right column (`lg=5`). `wholesale_benefits` appears twice in a row (once in the soft section, immediately again in `wholesale_cta_section`). | `about_page()` calls `before_after_section()` and `testimonials_section()` without passing `transformations`/`testimonials` arguments, so they always render empty! **Preserve:** Story, value points, wholesale benefits, CTA. |
| **Contact (`/contact`)**<br>`routes.py → contact_page()` | WhatsApp-first card, phone/address card, Instagram/TikTok cards, support checklist + `contact_image_url`, HTMX `contact_form` (`POST /contact/submit`). | `contact_image_url` is `""` in Supabase, leaving an empty column. `contact_form` sits in `lg=6` next to an empty placeholder `Col` (`if False`)—wasting half the row! | Card-heavy layout (5 separate cards). **Preserve:** WhatsApp link, phones, address, socials, `contact_form` validation & `#contact-form-result`. |
| **Order Lookup (`/order-lookup`)**<br>`routes.py → order_lookup_page()` | Order number + phone lookup (`GET /order-lookup/result`, rate-limited 10/15min per IP), 3-step visual status timeline (`processing → shipped → delivered`). | Not linked in `site_nav()` (only in footer). `order_status_result_card` uses `bg-light` and inline styles. | **Preserve:** Rate limiting, phone + order number verification, timeline states, WhatsApp fallback. |
| **Feedback (`/feedback`)**<br>`routes.py → feedback_portal()` | Two-tab portal ("Write a Review" / "Report a Complaint") submitting to `POST /feedback/submit` (`client_feedback` table). | **Architectural Bug:** `feedback_portal()` does **not** use `page_shell()`! It returns raw `(Title, page_intro_banner, Style, Script, Container)` with **no navbar, no footer, no Quote Bag**, and injects ~120 lines of inline `<style>` and `<script>`! Also not linked in nav or footer. | Placeholder text references `"Sister Mercy and Christianah"` (hardcoded internal names). **Preserve:** Both tabs, all form fields, HTMX `#feedback-result`, WhatsApp follow-up. |

---

## 6. Current Visual Assessment

1. **Typography & Hierarchy:** `app.py` loads `"Trebuchet MS", "Segoe UI", "Aptos", sans-serif`. Headings use `font-weight: 800` with `-0.04em` tracking, which looks heavy and compressed rather than editorial or refined.
2. **Color & Surface Saturation:** `custom.css` applies a radial + linear lavender gradient to `body`, `2rem`/`1.5rem` border-radius on every container, and `0 24px 70px rgba(48, 26, 92, 0.12)` purple shadows everywhere. Buttons mix vibrant purple (`#6E45C9`), bright WhatsApp green (`#20bb5c`–`#159347`), `btn-outline-dark`, and `btn-warning` badges—creating visual noise.
3. **Repetitive Card Grids:** Home Categories, Home Products, Shop Products, Services, About Value Points, and Contact all use the same white rounded-24px elevated card pattern. There is no editorial rhythm (e.g., asymmetric splits, full-bleed lookbook bands, hairline rules, or quiet typographic contrast).
4. **Navbar & Floating Clutter:** `site_nav()` is clean on desktop (`Home`, `Shop`, `Services`, `About`, `Contact`, `Shop Now`, theme toggle), but `Order Lookup` and `Feedback` are missing from discoverable navigation. At the bottom-right, two stacked floating buttons (`floating_quote_bag_button` at `bottom: 5.5rem` and `floating_whatsapp_button` at `bottom: 1.2rem`) overlap page content on mobile.
5. **Broken Dark Mode:** `theme_toggle` toggles `data-bs-theme="dark"`, but hardcoded `bg-white`, `bg-light`, and `text-dark` classes in `components.py` create jarring white boxes with unreadable contrast in dark mode.

---

## 7. Asset & Imagery Assessment

### 7.1 Current Inventory & Gaps
| Surface | Current Source | Observed Reality / Gap |
| :--- | :--- | :--- |
| **Hero Slides (4)** | Supabase Storage (`admin-media/storefront/hero-01.jpg`–`04.jpg`) | `[VERIFIED]` `hero-01.jpg` is a tufted bedroom; `hero-02.jpg` is a modern white kitchen; `hero-03.jpg` is a staircase/living room; `hero-04.jpg` is a gallery wall. Using a kitchen as a drapery/bedding hero inset undermines brand clarity. |
| **Categories (6)** | Unsplash URLs | `[VERIFIED]` `curtains` uses a kitchen photo (`photo-1484154218962-a197022b5858`); `duvets` uses a staircase photo (`photo-1464890100898-a385f744067f`); `blinds` uses a dining table (`photo-1519643381401-22c77e60520e`). |
| **Products (12)** | Unsplash URLs | `[VERIFIED]` Only 6 unique URLs shared across 12 products (every pair in a category has the exact same photo). |
| **Services (6)** | Unsplash URLs | `[VERIFIED]` Reuses the same 4–5 Unsplash URLs plus kitchen/cleaning stock photos. |
| **About & Contact** | `about_image_url`, `contact_image_url` | `[VERIFIED]` Both are **empty (`""`)** in live Supabase `brand_config`. |
| **Lookbook & Before/After** | `lookbook_items`, `transformations` | `[VERIFIED]` Both are **empty (`[]`)** in live `brand_config`. |
| **Local SVGs** | `assets/placeholders/*.svg` (12 files) | `[VERIFIED]` Present in repo, not referenced by live Supabase rows. |

> **Honesty & Licensing Policy:** No stock or AI-generated image may ever be presented as a completed SJ Interiors client project. Real completed-project/showroom photos must be supplied by the owner; until then, curated studio/editorial imagery must be clearly framed as collection/styling visuals.

### 7.2 Exact Image & Video Generation Prompts (Owner Production Brief)
Per your request, here are production-ready prompts to generate intentional, cohesive, art-directed visuals for SJ Interiors (recommended aspect ratios: `16:9` for Hero/Video, `4:5` for Product/Category/Lookbook portraits, `4:3` for Service/About editorial frames). Save generated assets under `assets/media/` (or upload to Supabase Storage `admin-media/storefront/`):

1. **Hero Slide 1 — Master Bedroom Sanctuary (`16:9`):**  
   `Editorial architectural interior photograph of a serene luxury master bedroom in warm natural morning light, floor-to-ceiling sheer linen and pleated plum-taupe blackout curtains softly framing tall windows, a plush king bed dressed in crisp hotel-white 400TC cotton bedsheets, a lofty tailored duvet, and velvet accent pillows in muted amethyst and champagne gold, warm oak bedside table, ceramic lamp, calm negative space on the left for typography, shot on 35mm medium format film, Kinfolk and Architectural Digest aesthetic, photorealistic, no text, no watermark.`
2. **Hero Slide 2 — Living Room Drapery & Soft Furnishing (`16:9`):**  
   `Editorial interior photograph of an elegant contemporary living room with double-height windows dressed in tailored French-pleat ivory sheer curtains and deep aubergine-charcoal drapery on a brushed brass rod, structured linen sofa styled with textured bouclé and velvet throw pillows, warm travertine coffee table, soft afternoon sunlight casting gentle shadows across plaster walls, Architectural Digest style, photorealistic, no text.`
3. **Hero Slide 3 — Bespoke Bedding & Textile Craft (`16:9`):**  
   `Close-up editorial lifestyle photograph of a boutique hotel-style bedscape, crisp layered cotton-sateen sheets with delicate double-stitch piping, folded waffle-weave throw blanket in warm oatmeal, plump down-alternative pillows and a champagne silk lumbar cushion, soft directional daylight, tactile fabric grain, luxury homeware campaign photography, photorealistic, no text.`
4. **Hero Motion / Ambient Loop Video (`16:9`, 6–8s seamless loop, optional):**  
   `Slow cinematic 4K interior video of sheer ivory linen curtains gently swaying in a soft morning breeze beside a sunlit tall window in a calm luxury bedroom, subtle dust motes in warm golden light, crisp white bedding visible in soft focus, tripod locked-off gentle camera drift, serene editorial mood, no people, no text.`
5. **Category — Bedsheets (`4:5`):**  
   `Studio-lit editorial photograph of neatly folded luxury 400-thread-count cotton bedsheet sets in crisp white, warm ivory, and soft dove grey stacked on a travertine bench beside a sunlit bed, subtle satin sheen, clean warm neutral backdrop, luxury bedding brand lookbook, no text.`
6. **Category — Duvets (`4:5`):**  
   `Editorial photograph of a cloud-like plush white and champagne-piped luxury duvet draped over a minimalist upholstered bed, rich quilted loft and soft organic folds, warm morning light, serene boutique hotel aesthetic, no text.`
7. **Category — Curtains (`4:5`):**  
   `Architectural interior photograph focusing on custom floor-to-ceiling tailored curtains—layered sheer voile behind heavy textured linen-blend blackout drapes hanging from a matte brushed-gold pole with finial, soft daylight filtering through fabric weave, no text.`
8. **Category — Throw Pillows (`4:5`):**  
   `Curated editorial composition of four luxury throw pillows—deep plum velvet, woven oatmeal bouclé, champagne silk, and subtle geometric jacquard—arranged on a tailored linen sofa, tactile close-up, warm studio daylight, no text.`
9. **Category — Window Blinds (`4:5`):**  
   `Clean architectural photograph of modern day-and-night zebra roller blinds and warm walnut venetian blinds fitted neatly into a bright contemporary window recess, crisp horizontal light bands, minimalist styling, no text.`
10. **Category — Decor & Accessories (`4:5`):**  
    `Editorial vignette of luxury soft-decor accessories on a console table: brushed-gold arched wall mirror, matte ceramic ribbed vase with dried botanicals, travertine decorative tray, warm plaster wall backdrop, soft natural shadows, no text.`
11. **About Page — Brand Story / Atelier Craft (`4:3`):**  
    `Editorial behind-the-scenes photograph of an interior furnishing atelier table: neatly arranged fabric swatch books in ivory, warm taupe, muted plum, and champagne gold, brass curtain rings, tailored pleat tape, and folded crisp cotton linen in natural daylight, warm artisanal luxury mood, no text.`
12. **Contact Page — Showroom Consultation (`4:3`):**  
    `Warm, inviting interior design consultation corner with curated curtain fabric drapes hanging on display, stacked bedding samples, a brass lamp, and a sleek wooden table, soft afternoon light, welcoming luxury hospitality feel, no text.`

*(Distinct per-product variations can be generated from prompts 5–10 by varying fabric color/weave—e.g., striped sateen vs. hotel white, sheer voile vs. pleated blackout, daylight roller vs. wooden venetian—so no two products share an identical photo.)*

---

## 8. Customer Journey Assessment

1. **Discovery (`/` → `/shop`):** Clear hero CTAs work, but lack of distinct category photography and below-the-fold push on `/shop` slow product discovery.
2. **Evaluation (`/shop` → Quick View Modal):** Quick View (`#quickViewModal`) is a strong conversion asset, showing stock status, gallery thumbnails, price, and both "Add to WhatsApp Bag" and "Direct 1-Click Order". However, `product_card()` lacks clear visual hierarchy between "Quick View", "Add", and "Order".
3. **Multi-Item Ordering (`quote_bag_drawer`):** `sj_quote_bag` in `localStorage` is genuinely useful for retail/wholesale buyers. It needs cleaner drawer styling, accessible labels (`Input` `name` + `label`), and non-colliding trigger placement.
4. **Service & Project Inquiry (`/services`):** The 6 divisions and multi-select project planner are comprehensive, but visually dense. Clearer step progression and calmer form grouping will increase completion.
5. **Post-Order & Trust (`/order-lookup`, `/feedback`, `/contact`):** Currently fragmented—`/order-lookup` is buried in the footer, `/feedback` is orphaned without a navbar/footer shell, and `/contact` has an empty half-row next to the form.

---

## 9. Two Proposed Creative Directions

### Direction A: **"Editorial Warmth" — Atelier Linen & Brass** *(Recommended)*
- **Design Philosophy:** Combines Faststrap's **Editorial Light** (restrained typography, thin hairline rules, generous negative space, asymmetric splits) with **Warm Commerce** (clear prices, immediate WhatsApp/Quote Bag CTAs, tactile product confidence).
- **Brand Personality:** Calm, discerning, architectural, tactile—like stepping into a sunlit bespoke drapery & linen atelier.
- **Colour Palette:** Warm alabaster/ivory canvas (`#FAF8F5`), crisp paper surface (`#FFFFFF`), deep espresso-plum ink (`#1E162B`), muted warm slate (`#655C73`), refined royal aubergine primary (`#5B3A9E`—elevating SJ Interiors' existing purple heritage into a deeper, more mature editorial tone), and brushed champagne-brass accent (`#C5A467`). Hairline borders (`#E8E2D9`) replace heavy drop shadows.
- **Typography:** Editorial serif display (`Cormorant Garamond` or `Playfair Display`, weights 500/600) paired with clean geometric sans (`Plus Jakarta Sans` or `Inter`, weights 400/500/600) for UI, prices (`tabular-nums`), and body copy.
- **Image Treatment:** Crisp `0.25rem`–`0.5rem` corners (no `2rem` bubbles), `4:5` portrait product/category frames, subtle `1.03x` image zoom on hover inside `overflow-hidden` frames, zero tilted Polaroids.
- **Layout & Navigation:** Full-bleed dark-scrimmed cinematic hero (no floating kitchen inset), single-row sticky ivory header with `Shop`, `Services`, `About`, `Contact`, plus a clean utility link for `Track Order` and a header **Quote Bag** trigger (removing the colliding floating bag button!).
- **Motion Philosophy:** Slow, weighted curtain-like entrances (`0.55s–0.75s`, `power3.out`), subtle hero crossfade, and scroll-triggered editorial reveals via Faststrap `Gsap`.
- **Strengths / Trade-offs:** Directly honors SJ Interiors' purple + gold heritage while eliminating the generic template look; requires replacing mismatched stock photos to shine.

### Direction B: **"Nocturnal Atelier" — Moody Luxury Dark**
- **Design Philosophy:** Inspired by Faststrap's **Technical Dark / Dark Glass** with warm gold accents—deep charcoal-aubergine surfaces (`#110D18`), warm ivory text (`#F5F1EB`), champagne gold (`#D8BC73`) primary actions.
- **Brand Personality:** Dramatic, nocturnal, high-fashion hospitality suite.
- **Trade-offs:** High contrast risk on product photography (white bedsheets on dark cards can look harsh); dark mode defaults contradict SJ Interiors' light, airy daylight positioning ("calm, stylish, and beautifully put together") and `Warm Commerce` best practices.

---

## 10. Recommended Creative Direction & Rationale

**Recommendation: Direction A — "Editorial Warmth" (Atelier Linen & Brass).**

1. **Fits the Business & Copy:** SJ Interiors' tagline and intro emphasize *"simplicity, comfort, and style"* and rooms that feel *"calm, stylish, and beautifully put together."* Warm alabaster surfaces, serif editorial headlines, and generous whitespace embody calm luxury far better than dark glass or saturated purple gradients.
2. **Respects Existing Brand Equity:** Deepening `#6E45C9` → `#5B3A9E` (with `#D8BC73` / `#C5A467` champagne brass) keeps brand continuity with SJ Interiors' existing identity while elevating it from "bright startup purple" to "bespoke interior house."
3. **Aligns with Faststrap `0.11.1`:** Uses `mode="light"` natively (eliminating the broken dark-mode toggle debt unless the owner explicitly wants dark mode), leverages `Row`/`Col`, `Card`, `Modal`, `Drawer`, `Navbar`, and `assets/css/` partials cleanly.

---

## 11. Proposed Design System

### 11.1 Color Tokens (`theme.py` + `assets/css/_brand.css`)
- `primary`: `#5B3A9E` (Deep Aubergine — primary CTAs, active states)
- `secondary`: `#C5A467` (Champagne Brass — subtle accents, eyebrows, highlights)
- `success`: `#1F6F50` (Deep Sage-Emerald — WhatsApp & order confirmation)
- `danger`: `#B4435C` (Muted Berry — validation & complaints)
- `warning`: `#B8862D`, `info`: `#5A526B`
- `--sj-bg`: `#FAF8F5` (Warm Alabaster page canvas)
- `--sj-surface`: `#FFFFFF` (Elevated card/panel surface)
- `--sj-surface-soft`: `#F3EFE8` (Warm Linen alternating band)
- `--sj-ink`: `#1E162B` (Primary text, >12:1 contrast on `#FAF8F5`)
- `--sj-ink-muted`: `#5F566D` (Secondary text, >5.8:1 contrast on `#FAF8F5`)
- `--sj-border`: `#E6DFD5` (1px architectural hairline border)

### 11.2 Typography Scale (`_typography.css`)
- **Display Serif:** `'Cormorant Garamond', Georgia, serif` (weights `500`, `600`, `700`) for `.sj-hero-title` (`clamp(2.5rem, 5.5vw, 4.75rem)`, `line-height: 1.04`, `letter-spacing: -0.02em`), `.sj-section-title` (`clamp(1.85rem, 3.2vw, 2.85rem)`), and `.sj-interior-title`.
- **UI & Body Sans:** `'Plus Jakarta Sans', 'Segoe UI', sans-serif` (weights `400`, `500`, `600`, `700`) via `add_bootstrap(..., font_family="Plus Jakarta Sans", font_weights=[400, 500, 600, 700])` + Google Fonts link for `Cormorant Garamond`.
- **Eyebrows:** `0.75rem`, `font-weight: 600`, `letter-spacing: 0.14em`, `text-transform: uppercase`, no pill background—plain typographic label with a `1.5rem` brass rule.
- **Prices:** `font-variant-numeric: tabular-nums`, `font-weight: 700`.

### 11.3 Spacing, Grid, Radii & Surfaces (`_layout.css`, `_surfaces.css`)
- **Content Max Width:** Bootstrap `Container` (`1320px` xl); prose measure `62ch`.
- **Section Rhythm:** `.sj-section { padding-block: clamp(3.5rem, 6vw, 5.5rem); }`; compact interior hero `.sj-interior-hero { padding-block: 2.5rem 1.75rem; }` (so Shop & Services content starts **above the fold**).
- **Radii:** `--fs-radius: 0.375rem` (controls), `--fs-radius-lg: 0.625rem` (cards/panels), `999px` reserved **only** for filter pills and status badges.
- **Elevation:** Flat 1px hairline border (`1px solid var(--sj-border)`) by default; subtle `0 12px 32px rgba(30, 22, 43, 0.06)` only on hover or modal/drawer overlays.
- **Image Ratios:** Hero `16:9` / `min-height: clamp(34rem, 78vh, 48rem)`; Category & Product cards `aspect-ratio: 4 / 3` or `4 / 5` with `object-fit: cover` and `width`/`height` attributes to prevent CLS.
- **Breakpoints:** Mobile base (`<768px`), Tablet `md` (`≥768px`, 2-col), Desktop `lg` (`≥992px`, 3-col). Touch targets `≥ 44×44px`.

### 11.4 Navigation & Persistent Actions
- **Navbar:** Sticky ivory bar (`Home`, `Shop`, `Services`, `About`, `Contact`, `Track Order`), right-aligned **Quote Bag** icon button with live badge count (`#cart-item-count`) + `Explore Shop` primary button. (Removes the colliding floating Quote Bag button!)
- **Footer:** Deep espresso-plum (`#1E162B`) with 4 balanced columns: Brand & Socials, Shop Categories, Client Care (including **Track Order** & **Client Feedback**), and Showroom & WhatsApp.
- **Floating WhatsApp:** Single clean bottom-right pill (`z-index: 1035`), hidden or compact icon-only when Quote Bag drawer is open.

---

## 12. Cinematic Motion Strategy

Using Faststrap `0.11.1` (`add_gsap(app, plugins=("ScrollTrigger",))` + CSS `Fx` / native CSS transitions). **Every animated element remains 100% visible and usable if JS/GSAP fails or `prefers-reduced-motion: reduce` is active.**

| Target | Layer / API | Trigger | Behaviour, Timing & Easing | Scroll-Linked / Repeat | Mobile & Reduced Motion | HTMX Cleanup |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Hero Eyebrow, Title, Tagline, CTAs** | `Gsap.attrs("fade-up", ...)` | Initial page load | Staggered entrance (`duration=0.65`, `delay=0.08` steps, `ease="power3.out"`). | Not scroll-linked; runs once. | `mobile="simple"`; skipped & revealed immediately under `prefers-reduced-motion`. | N/A (full page load). |
| **Hero Slide Images** | Native CSS (`transform`) + Bootstrap `Carousel(fade=True)` | Active `.carousel-item.active` | Subtle Ken Burns drift (`scale(1.0) → scale(1.04)` over `6s ease-out`). | Continuous per active slide. | Disabled under `prefers-reduced-motion: reduce`. | N/A. |
| **Section Intros & Editorial Splits** | `Gsap.on_scroll("fade-up", start="top 85%", once=True)` | Scroll into viewport | Gentle `24px` upward reveal (`duration=0.55`, `ease="power2.out"`). | Scroll-triggered, runs once. | `mobile="simple"`; static under reduced motion. | `FaststrapGsap` handles HTMX swap lifecycle. |
| **Category, Product & Service Grids** | `Gsap.scroll_batch("> *", preset="fade-up", stagger=0.07, once=True)` | Scroll into viewport | Coordinated 3-column card batch reveal (`duration=0.45`, `power2.out`). | Scroll-triggered, runs once. | `mobile="simple"` (faster, minimal travel). | **Critical:** Re-init via `FaststrapGsap.init(target)` after `/shop/results` HTMX swap; call `FaststrapGsap.destroy()` before swap. |
| **Product / Category Card Hover** | Native CSS (`_interactions.css`) | `:hover` / `:focus-visible` | Image `scale(1.03)` (`0.45s cubic-bezier(0.22, 1, 0.36, 1)`), border darkens to `#C5A467`. | Instant reversible CSS. | Disabled on touch (`@media (hover: hover)`) & reduced motion. | Pure CSS; zero cleanup needed. |
| **Quick View & Quote Bag Drawer** | Bootstrap `Modal` / Faststrap `Drawer` | User click | Native slide/fade (`200ms–300ms`). | On demand. | Full-width sheet on mobile. | `quickViewModalBody` swapped via HTMX; focus managed by Bootstrap Modal. |

---

## 13. Functionality Preservation Matrix

| Existing Capability | Verified Source Evidence | Current Behaviour | Proposed Visual / Technical Change | Functional Risk | Verification Method |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Top Navigation & Active State** | `components.py → site_nav()` | 5 links + CTA + theme toggle. | Add `Track Order`, move Quote Bag trigger to navbar, refine styling. | Low | `test_app.py` + Playwright nav click-through. |
| **Hero Carousel (`#sjHero`)** | `components.py → hero_section()` | 4-slide Bootstrap `Carousel` with overlay & side panel. | Full-bleed editorial layout; remove mismatched kitchen inset; keep `#sjHero`. | Low (must keep `id="sjHero"` & `Shop the Collection` / `WhatsApp Us` / copy). | `test_home_page_includes_hero_carousel_and_cta`. |
| **Product Listing & Grid** | `routes.py → shop_page()`, `components.py → product_grid()` | 3-col grid of `product_card`s from Supabase `products`. | Editorial 4:5 cards, hairline borders, clear price & actions. | Low | `test_main_pages_render`, `test_shop_category_filter_changes_collection`. |
| **Live Search, Category Filter & Sort** | `routes.py → shop_results()`, `shop_filter()`, `shop_search()` | HTMX `GET /shop/results` targeting `#product-results-container`. | Compact filter bar above fold; `ActiveSearch` or refined form. | Medium (must preserve `name="q"`, `name="category"`, `name="sort"` & `#product-results-container`). | `test_shop_htmx_filter_returns_fragment`, `test_shop_htmx_search_returns_results`, `test_shop_results_sort_and_search`. |
| **Product Quick View Modal** | `routes.py → shop_product_modal()`, `components.py → quick_view_modal_fragment()` | HTMX `GET /shop/product-modal/{slug}` into `#quickViewModalBody`. | Editorial 2-col modal layout, gallery thumbs, stock badge. | Medium (preserve `"Add to WhatsApp Bag"` & `"Direct 1-Click Order"`). | `test_shop_product_modal_endpoint`. |
| **WhatsApp Quote Bag (`sj_quote_bag`)** | `components.py → quote_bag_drawer()`, `page_shell()` JS | `localStorage` cart, qty +/-, subtotal, WhatsApp message builder. | Move trigger to navbar (and/or non-overlapping mobile bar); style drawer. | Medium (preserve `#quoteBagOffcanvas`, `#cart-item-count`, `window.*` API). | `test_home_page_renders_data_driven_storefront_shell` + Playwright bag test. |
| **WhatsApp Deep Links & Tracking** | `components.py → whatsapp_url()`, `routes.py → track_whatsapp_click()` | Opens `wa.me/<number>?text=...` in new tab. | Restyle buttons; optionally wire `hx_get="/track/whatsapp-click"`. | Low | `test_contact_page_shows_contact_paths` + `smoke_render.py`. |
| **Contact Form** | `routes.py → contact_submit()`, `components.py → contact_form()` | HTMX `POST /contact/submit` with Nigerian phone/email validation → Supabase `inquiries`. | Fix `Input`/`Label` Faststrap signatures; use `LoadingButton` or `hx_indicator`; pair with showroom info. | Medium (preserve field names & `#contact-form-result`). | `test_contact_form_validation`. |
| **Services Catalog & Project Planner** | `routes.py → services_page()`, `service_inquiry_submit()` | 4 steps + 6 service divisions + multi-checkbox planner → `inquiries`. | Editorial division cards; clean multi-step form styling; fix signatures. | Medium (preserve `selected_services`, validation, `#service-form-result`). | `test_services_page_renders` + Playwright form test. |
| **Order Lookup** | `routes.py → order_lookup_page()`, `order_lookup_result()` | Rate-limited `GET /order-lookup/result` → 3-step timeline. | Add to navbar; refine timeline styling with semantic tokens. | Low | `test_order_lookup_page_renders`, `test_order_lookup_empty_state`. |
| **Feedback & Complaints Portal** | `routes.py → feedback_portal()`, `feedback_submit()` | 2-tab form → `client_feedback` table. Currently missing `page_shell`! | Wrap in `page_shell()`, move inline CSS/JS to partials/Bootstrap tabs, link in footer. | Medium (preserve `kind`, `rating`, `order_ref`, `#feedback-result`). | `smoke_render.py` + Playwright tab/submit test. |
| **Live Content Polling** | `routes.py → public_content_version()`, `components.py → page_shell()` | Polls `/content/version` every 20s; reloads if changed & no unsaved input. | Keep intact inside `page_shell()`. | Low | `smoke_render.py` (`/content/version` → 200). |
| **Testimonials, Lookbook, Transformations** | `services.py → get_testimonials()`, `get_lookbook_items()`, `get_transformations()` | Conditionally rendered when Supabase has rows. | Design editorial sections ready for when owner populates rows; fix `about_page()` passing empty args. | Low | Visual check with populated & empty states. |
| **Vercel Static & Python Routing** | `vercel.json`, `app.py` | `@vercel/static` for `assets/**`, `@vercel/python` for `app.py`. | Build single bundled `assets/css/app.css` via `build_css.py` for production speed. | Low | `check_deploy.py` + local `app.py` run. |

---

## 14. File-by-File Implementation Plan

1. **`theme.py`:** Update `BRAND_COLORS` and `SJ_INTERIORS_THEME` to the *Atelier Linen & Brass* palette (`#5B3A9E` primary, `#C5A467` secondary, `#1F6F50` success, `#B4435C` danger, `#FAF8F5` light, `#1E162B` dark). Update `set_component_defaults` (`Badge`, `Button`, `Navbar`).
2. **`app.py`:** Configure `add_bootstrap(..., mode="light", font_family="Plus Jakarta Sans", font_weights=[400, 500, 600, 700])`, add `add_gsap(app, plugins=("ScrollTrigger",))`, include Google Fonts link for `Cormorant Garamond`, and link the compiled `/assets/css/app.css` (with cache-busting query string). Keep `SECRET_KEY` env handling and Vercel asset logic intact.
3. **`assets/css/` (New Partial Architecture, replacing monolithic `assets/custom.css`):**
   - `assets/css/_brand.css`: Semantic `--sj-*` tokens and Bootstrap `--bs-*` mappings.
   - `assets/css/_typography.css`: `Cormorant Garamond` display classes, `Plus Jakarta Sans` UI/body, tabular-numeral prices, eyebrow rules.
   - `assets/css/_layout.css`: `.sj-section`, compact `.sj-interior-hero`, editorial split grids, mobile spacing.
   - `assets/css/_surfaces.css`: Hairline cards, `4:5` / `4:3` image frames, hero dark scrim, modal/drawer surfaces, footer.
   - `assets/css/_interactions.css`: Image zoom on hover, button states, focus rings, `@media (prefers-reduced-motion: reduce)`.
   - `assets/css/custom.css` → imports partials for dev; `assets/css/app.css` → bundled via `scripts/build_css.py` for production.
4. **`components.py`:**
   - Fix all `fasthtml.common` vs `faststrap` `Input`/`Label` collisions (explicit imports + `Input(name, input_type=..., label=...)` or `FormGroup`).
   - Redesign `site_nav()` (add `Track Order`, move Quote Bag button into navbar, remove broken `theme_toggle` unless owner requests dark mode).
   - Redesign `hero_section()` (clean full-bleed editorial hero, remove mismatched `_hero_visual` kitchen inset, add `Gsap.attrs` staggered entrance).
   - Redesign `category_card()`, `product_card()`, `quick_view_modal_fragment()`, `services_grid()`, `service_inquiry_form()`, `how_it_works_section()`, `lookbook_section()`, `before_after_section()`, `testimonials_section()`, `wholesale_cta_section()`, `site_footer()`, and `order_status_result_card()` to use semantic `--sj-*` / Bootstrap adaptive classes (zero `bg-white`/`text-dark` hardcodes) and `Gsap.scroll_batch` / `Gsap.on_scroll`.
   - Remove `floating_quote_bag_button()` from bottom-right stack (now in navbar) so `floating_whatsapp_button()` never collides on mobile.
5. **`routes.py`:**
   - Wrap `feedback_portal()` in `page_shell("Client Feedback", "/feedback", ...)`, remove inline `<style>`/`<script>`, use Faststrap/Bootstrap tabs.
   - Fix `about_page()` to pass `transformations=get_transformations()` and `testimonials=get_testimonials()`, and eliminate duplicate wholesale benefit blocks.
   - Fix `contact_page()` to remove the empty placeholder column (`if False`) and pair `contact_form()` with showroom hours/location info.
   - Fix `Input`/`Label` signature warnings in `routes.py`.
6. **`test_app.py`:** Keep all 14 existing tests passing; add assertions for `/feedback` inside `page_shell`, navbar Quote Bag trigger, and `check_signatures.py` cleanliness.

---

## 15. Implementation Phases

- **Phase 1 — Foundation, Tokens & CSS Architecture:** Update `theme.py`, `app.py` (`add_bootstrap` + `add_gsap` + fonts), create `assets/css/` partials and build `assets/css/app.css`. *Verify:* App boots, CSS loads, 0 console errors.
- **Phase 2 — Shared Shell, Navigation & Footer:** Refactor `site_nav()`, `site_footer()`, `page_shell()`, `quote_bag_drawer()`, `product_quick_view_modal()`, and `floating_whatsapp_button()` in `components.py`. *Verify:* 375px/768px/1280px nav & drawer usability, no floating button overlap.
- **Phase 3 — Home & Shop Editorial Transformation:** Refactor `hero_section()`, `featured_categories_section()`, `product_card()`, `product_grid()`, `shop_search_and_sort_bar()`, `quick_view_modal_fragment()`, `lookbook_section()`, `before_after_section()`, `testimonials_section()`, and `wholesale_cta_section()`. *Verify:* Shop products visible above the fold, HTMX search/filter/sort + GSAP re-init works cleanly.
- **Phase 4 — Services, About, Contact, Order Lookup & Feedback:** Refactor `services_grid()`, `service_inquiry_form()`, `how_it_works_section()`, `contact_form()`, `order_status_result_card()`, and `routes.py` (`about_page`, `contact_page`, `feedback_portal`). Fix all `check_signatures.py` issues. *Verify:* `check_signatures.py` exits 0; all forms submit and show feedback.
- **Phase 5 — Imagery Integration, Motion Polish & Full Verification:** Swap in owner-generated/uploaded images, run `pytest`, `check_signatures.py`, `smoke_render.py`, `check_deploy.py`, and Playwright desktop/mobile + `prefers-reduced-motion` checks.

---

## 16. Risks & Mitigation

1. **Breaking Existing Tests or HTMX Contracts:** *Mitigation:* Preserve all existing element IDs (`#sjHero`, `#product-results-container`, `#quickViewModal`, `#quickViewModalBody`, `#quoteBagOffcanvas`, `#cart-item-count`, `#contact-form-result`, `#service-form-result`, `#order-result`, `#feedback-result`) and query parameter names.
2. **GSAP / CDN Failure or HTMX Swap Stale Elements:** *Mitigation:* Never hide elements in CSS with `opacity: 0` waiting for GSAP; rely on `FaststrapGsap`'s HTMX lifecycle hooks and verify with JS disabled and `prefers-reduced-motion: reduce`.
3. **Vercel Static Asset Pathing:** *Mitigation:* Keep all CSS/media under `assets/` (served by `@vercel/static` via `vercel.json`) and compile partials into `assets/css/app.css` so production makes one stylesheet request.
4. **Empty Optional Supabase Sections:** *Mitigation:* Keep conditional hiding when `lookbook_items`, `transformations`, `testimonials`, `about_image_url`, or `contact_image_url` are empty, and use clean editorial fallbacks so no blank grid columns ever appear.

---

## 17. Testing & Verification Strategy

After each implementation phase and before final sign-off:
1. `pytest test_app.py -v` (all 14+ tests passing).
2. `python scripts/check_signatures.py app.py components.py routes.py theme.py` (0 problems).
3. `python scripts/smoke_render.py app:app` (all page routes 200; verify HTMX fragment targets).
4. `python scripts/check_deploy.py app.py components.py routes.py services.py` (0 warnings).
5. `python scripts/build_css.py assets/css/custom.css assets/css/app.css` (single production bundle).
6. Playwright browser verification at `375×812`, `768×1024`, and `1280×800` across all 7 routes: 0 console errors, 0 horizontal overflow, 0 broken images, keyboard tab order, and `prefers-reduced-motion: reduce` check.

---

## 18. Acceptance Criteria

- All 14 existing tests in `test_app.py` pass without relaxing assertions.
- `check_signatures.py` and `check_deploy.py` report 0 errors.
- Zero horizontal overflow and zero overlapping floating buttons at 375px, 768px, and 1280px.
- `/shop` products and `/services` steps appear cleanly near/above the fold.
- `/feedback` renders inside `page_shell` with full navigation and footer.
- All images are domain-accurate (no kitchen photos for curtains, no empty image columns on `/about` or `/contact`).
- Reduced motion and keyboard navigation work across all interactive flows (Quick View, Quote Bag, Search/Filter, Forms).

---

## 19. Decisions Requiring Owner Approval

Before Phase 1 implementation begins, please confirm:

1. **Creative Direction:** Approve **Direction A — "Editorial Warmth" (Atelier Linen & Brass)** (`#FAF8F5` alabaster, `#5B3A9E` deep aubergine, `#C5A467` champagne brass, `Cormorant Garamond` + `Plus Jakarta Sans`).
2. **Dark Mode Toggle:** Remove the broken dark-mode toggle from the navbar and commit to a single curated light editorial experience (`mode="light"`), OR invest in full dark-mode parity across all cards/forms? *(Recommendation: commit to curated light mode for luxury interior photography.)*
3. **Imagery Production:** Confirm whether you would like me to generate the initial set of bespoke product/category/about/contact images directly using the prompts in Section 7.2 (saved to `assets/media/`) or if you will generate and upload them to Supabase Storage.
4. **Navbar & Footer Links:** Approve adding `Track Order` to the main navbar (and `Client Feedback` to the footer) and moving the Quote Bag trigger into the navbar to eliminate mobile floating-button collisions.
5. **WhatsApp Click Analytics:** Confirm whether to wire `hx_get="/track/whatsapp-click"` onto storefront WhatsApp buttons so clicks are logged in Supabase `inquiries`.
6. **Hardcoded Names in `/feedback`:** Confirm whether `"Sister Mercy and Christianah"` in `routes.py → feedback_portal()` should be replaced with generic brand copy (`"our client care team"`).
