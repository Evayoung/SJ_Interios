"""Reusable page components for the SJ Interiors website."""

from __future__ import annotations

from typing import Any
from urllib.parse import quote

from fasthtml.common import (
    A,
    Div,
    Form,
    H1,
    H2,
    H3,
    H4,
    H5,
    Hr,
    Img,
    Input as HtmlInput,
    Label as HtmlLabel,
    Main,
    Nav,
    Option,
    P,
    Script,
    Select as HtmlSelect,
    Small,
    Span,
    Textarea,
    Title,
)

from faststrap import (
    Badge,
    Button,
    Card,
    Carousel,
    CarouselItem,
    Col,
    Container,
    Gsap,
    Icon,
    Navbar,
    Row,
)

try:
    from .services import (
        get_brand_config,
        get_categories,
        get_public_content_version,
        get_services,
        get_whatsapp_number,
    )
except ImportError:
    from services import (
        get_brand_config,
        get_categories,
        get_public_content_version,
        get_services,
        get_whatsapp_number,
    )


_CATEGORY_MEDIA_MAP = {
    "bedsheets": "/assets/media/cat-bedsheets.jpg",
    "duvets": "/assets/media/cat-duvets.jpg",
    "curtains": "/assets/media/cat-curtains.jpg",
    "pillows": "/assets/media/cat-pillows.jpg",
    "blinds": "/assets/media/cat-blinds.jpg",
    "decor": "/assets/media/cat-decor.jpg",
}

_SERVICE_MEDIA_MAP = {
    "sitting_curtains": "/assets/media/cat-curtains.jpg",
    "bedroom_curtains": "/assets/media/cat-curtains.jpg",
    "interior_decor_blinds": "/assets/media/cat-blinds.jpg",
    "bedroom_bedding": "/assets/media/cat-duvets.jpg",
    "kitchenware_utensils": "/assets/media/cat-decor.jpg",
    "logistics_workmanship": "/assets/media/cat-curtains.jpg",
}


def resolve_media_url(
    url: str | None,
    *,
    category_slug: str = "",
    service_slug: str = "",
    fallback: str = "",
) -> str:
    """Use owner-uploaded media when present, replacing legacy Unsplash placeholders with local editorial assets."""
    raw = str(url or "").strip()
    if raw and "images.unsplash.com" not in raw:
        return raw
    if service_slug and service_slug in _SERVICE_MEDIA_MAP:
        return _SERVICE_MEDIA_MAP[service_slug]
    if category_slug and category_slug in _CATEGORY_MEDIA_MAP:
        return _CATEGORY_MEDIA_MAP[category_slug]
    return fallback or raw


def whatsapp_url(message: str, phone: str = "") -> str:
    """Build a WhatsApp deep link for storefront actions."""
    if not phone:
        phone = get_whatsapp_number()
    phone = "".join(character for character in phone if character.isdigit())
    if not phone:
        return "/contact"
    clean_phone = str(phone).replace("+", "").replace(" ", "").replace("-", "")
    return f"https://wa.me/{clean_phone}?text={quote(message)}"


def whatsapp_track_attrs(product_id: str | None = None) -> dict[str, Any]:
    """Optional HTMX fire-and-forget click tracking for WhatsApp CTAs."""
    endpoint = f"/track/whatsapp-click?product_id={quote(str(product_id))}" if product_id else "/track/whatsapp-click"
    return {
        "hx_get": endpoint,
        "hx_trigger": "click",
        "hx_swap": "none",
    }


def _value(item: Any, key: str, fallback: Any = None) -> Any:
    if isinstance(item, dict):
        return item.get(key, fallback)
    return getattr(item, key, fallback)


def _copy(brand: dict[str, Any] | None, key: str) -> str:
    """Return owner-managed storefront copy without a code fallback."""
    content = (brand or {}).get("storefront_copy") or {}
    return str(content.get(key) or "") if isinstance(content, dict) else ""


def _product_value(product: Any, key: str, fallback: Any = None) -> Any:
    if isinstance(product, dict):
        return product.get(key, fallback)
    return getattr(product, key, fallback)


def _category_label(category_slug: str, categories: list[Any] | None = None) -> str:
    for category in categories or []:
        if _product_value(category, "slug", "") == category_slug:
            return _product_value(category, "label", category_slug)
    return str(category_slug or "").replace("_", " ").replace("-", " ").title()


def section_intro(eyebrow: str, title: str, copy: str, align: str = "start") -> Div:
    """Shared editorial intro block for major sections."""
    text_cls = "text-center" if align == "center" else "text-start"
    margin_cls = "mx-auto" if align == "center" else ""
    justify_cls = "justify-content-center" if align == "center" else ""
    return Div(
        Div(Span(eyebrow, cls="sj-eyebrow"), cls=f"d-flex {justify_cls} mb-2") if eyebrow else Div(),
        H2(title, cls=f"sj-section-title mb-2 {text_cls}") if title else Div(),
        P(copy, cls=f"sj-section-copy mb-0 {text_cls} {margin_cls}") if copy else Div(),
        cls="sj-section-heading",
        **Gsap.on_scroll("fade-up", start="top 88%", duration=0.55, mobile="simple"),
    )


def nav_link(label: str, href: str, current_path: str) -> A:
    """Create a styled navigation link with active state."""
    active = "nav-current" if current_path == href else ""
    return A(label, href=href, cls=f"nav-link {active}")


def site_nav(current_path: str, brand: dict[str, Any] | None = None) -> Nav:
    """Top navigation shared across pages (dark-mode toggle removed per owner decision)."""
    brand = brand or get_brand_config()
    brand_lockup = Div(
        Span(brand.get("business_name") or "SJ Interiors", cls="brand-name"),
        Span(brand.get("business_subtitle") or "", cls="brand-subtitle"),
        cls="brand-lockup d-flex flex-column",
    )
    nav_items = Div(
        nav_link("Home", "/", current_path),
        nav_link("Shop", "/shop", current_path),
        nav_link("Services", "/services", current_path),
        nav_link("About", "/about", current_path),
        nav_link("Contact", "/contact", current_path),
        nav_link("Track Order", "/order-lookup", current_path),
        cls="navbar-nav ms-lg-auto me-lg-3 align-items-lg-center gap-1",
    )
    nav_actions = Div(
        Button(
            Icon("bag", cls="me-1"),
            Span("Bag", cls="d-none d-sm-inline"),
            Span("0", id="cart-item-count", cls="sj-bag-badge"),
            type="button",
            variant="light",
            cls="sj-nav-bag-btn",
            data_bs_toggle="offcanvas",
            data_bs_target="#quoteBagOffcanvas",
            aria_controls="quoteBagOffcanvas",
            aria_label="Open WhatsApp Quote Bag",
        ),
        Button("Explore Shop", href="/shop", cls="btn-sj-primary px-3"),
        cls="d-flex align-items-center gap-2 mt-3 mt-lg-0",
    )
    return Navbar(
        nav_items,
        nav_actions,
        brand=brand_lockup,
        brand_href="/",
        fixed="top",
        id="site-nav",
        cls="site-nav px-2",
    )


def footer_social_links(socials: list[dict[str, Any]] | None = None) -> Div:
    """Social icon set configured by the store owners."""
    return Div(
        *[
            A(
                Icon(item.get("icon") or "link"),
                href=item.get("href", "#"),
                target="_blank",
                rel="noreferrer",
                aria_label=item.get("label", "Social profile"),
                cls="social-icon",
            )
            for item in (socials or [])
            if item.get("href")
        ],
        cls="d-flex gap-2 justify-content-start mt-3",
    )


def site_footer(brand: dict[str, Any] | None = None) -> Div:
    """Shared footer populated from public brand configuration."""
    brand = brand or get_brand_config()
    phones = brand.get("phone_numbers") or []
    if isinstance(phones, str):
        phones = [number.strip() for number in phones.split(",") if number.strip()]
    socials = brand.get("socials") or []
    return Div(
        Container(
            Row(
                Col(
                    H3(brand.get("business_name") or "SJ Interiors", cls="footer-brand mb-2"),
                    P(brand.get("short_intro") or "", cls="footer-link mb-0"),
                    footer_social_links(socials),
                    lg=4,
                    span=12,
                    cls="mb-4 mb-lg-0",
                ),
                Col(
                    H4("Collections", cls="footer-title"),
                    A("All Products", href="/shop", cls="footer-link d-block"),
                    A("Bedsheets & Duvets", href="/shop?category=bedsheets", cls="footer-link d-block"),
                    A("Curtains & Drapery", href="/shop?category=curtains", cls="footer-link d-block"),
                    A("Window Blinds", href="/shop?category=blinds", cls="footer-link d-block"),
                    A("Throw Pillows & Decor", href="/shop?category=pillows", cls="footer-link d-block"),
                    lg=2,
                    md=4,
                    span=6,
                    cls="mb-4 mb-md-0",
                ),
                Col(
                    H4("Client Care", cls="footer-title"),
                    A("Services & Styling", href="/services", cls="footer-link d-block"),
                    A("Our Story", href="/about", cls="footer-link d-block"),
                    A("Track Order", href="/order-lookup", cls="footer-link d-block"),
                    A("Client Feedback", href="/feedback", cls="footer-link d-block"),
                    A("Contact Us", href="/contact", cls="footer-link d-block"),
                    lg=3,
                    md=4,
                    span=6,
                    cls="mb-4 mb-md-0",
                ),
                Col(
                    H4("Showroom & Direct", cls="footer-title"),
                    *[P(number, cls="footer-link mb-1") for number in phones],
                    *[P(item.get("handle") or item.get("label") or "", cls="footer-link mb-1") for item in socials],
                    P(brand.get("address") or "", cls="footer-link mt-2 mb-0"),
                    lg=3,
                    md=4,
                    span=12,
                ),
                cls="g-4",
            ),
            Div(
                P(brand.get("tagline") or "", cls="footer-link mb-0 small"),
                cls="footer-base mt-4 pt-3",
            ),
        ),
        cls="site-footer mt-4",
    )


def floating_whatsapp_button() -> A:
    """Offer WhatsApp when configured, otherwise route to the contact page."""
    phone = get_whatsapp_number()
    if not phone:
        return A(Icon("chat-dots"), Span("Contact Us"), href="/contact", cls="floating-whatsapp")
    return A(
        Icon("whatsapp"),
        Span("WhatsApp Us"),
        href=whatsapp_url("Hello, I would like to place an order.", phone=phone),
        target="_blank",
        rel="noreferrer",
        aria_label="Chat with the store on WhatsApp",
        cls="floating-whatsapp",
        **whatsapp_track_attrs(),
    )


def hero_section(brand: dict[str, Any] | None = None, hero_slides: list[Any] | None = None) -> Div:
    """Full-bleed cinematic home page hero with auto-scrolling carousel background."""
    brand = brand or get_brand_config()
    hero_slides = hero_slides if hero_slides is not None else (brand.get("hero_slides") or [])
    business_name = brand.get("business_name") or "SJ Interiors"
    tagline = brand.get("tagline") or ""
    slides = [
        CarouselItem(
            Img(
                src=slide.get("image_url") or slide.get("image", ""),
                alt=slide.get("alt") or slide.get("description", ""),
                cls="d-block w-100 hero-slide-image",
                loading="eager" if index == 0 else "lazy",
            ),
            active=index == 0,
        )
        for index, slide in enumerate(hero_slides)
    ]
    carousel_content = (
        Carousel(
            *slides,
            carousel_id="sjHero",
            controls=True,
            indicators=True,
            interval=5000,
            ride="carousel",
            pause=False,
            wrap=True,
            fade=True,
            cls="hero-carousel",
        )
        if slides
        else Div(role="img", aria_label="Hero photography is not configured", cls="hero-image-placeholder")
    )

    shop_btn_label = _copy(brand, "hero_shop_button") or "Shop the Collection"
    wa_btn_label = _copy(brand, "hero_whatsapp_button") or "Order on WhatsApp"
    eyebrow_text = brand.get("hero_eyebrow") or brand.get("business_subtitle") or "Atelier & Soft Furnishings"

    hero_note = brand.get("hero_note") or ""
    highlight_card = (
        Col(
            Card(
                Badge(brand.get("hero_badge") or "", cls="mb-2") if brand.get("hero_badge") else Div(),
                H3(brand.get("hero_title") or "", cls="h4 fw-semibold mb-2") if brand.get("hero_title") else Div(),
                P(hero_note, cls="small text-body-secondary mb-0") if hero_note else Div(),
                Div(
                    *[
                        Div(
                            Span(item.get("value", ""), cls="d-block h5 fw-bold mb-0 text-primary"),
                            Small(item.get("label", ""), cls="text-body-secondary"),
                            cls="pe-3",
                        )
                        for item in (brand.get("hero_stats") or [])
                        if isinstance(item, dict)
                    ],
                    cls="d-flex flex-wrap gap-3 mt-3 pt-3 border-top",
                )
                if brand.get("hero_stats")
                else Div(),
                cls="sj-editorial-panel border-0 shadow",
                body_cls="p-4",
            ),
            span=12,
            lg=4,
            cls="mt-4 mt-lg-0",
        )
        if any(brand.get(key) for key in ("hero_badge", "hero_title", "hero_note", "hero_stats"))
        else Div()
    )

    return Div(
        Div(carousel_content, cls="hero-carousel-layer"),
        Div(Div(cls="hero-overlay"), cls="hero-overlay-layer"),
        Div(
            Container(
                Row(
                    Col(
                        Div(
                            Span(
                                eyebrow_text,
                                cls="sj-eyebrow sj-eyebrow-light mb-3",
                                **Gsap.attrs("fade-up", duration=0.5, delay=0.05, ease="power3.out", mobile="simple"),
                            ),
                            H1(
                                business_name,
                                cls="sj-hero-title mb-3",
                                **Gsap.attrs("fade-up", duration=0.65, delay=0.14, ease="power3.out", mobile="simple"),
                            ),
                            P(
                                tagline,
                                cls="hero-copy mb-4",
                                **Gsap.attrs("fade-up", duration=0.6, delay=0.22, ease="power3.out", mobile="simple"),
                            ),
                            Div(
                                Button(
                                    shop_btn_label,
                                    href="/shop",
                                    cls="btn-sj-primary px-4",
                                ),
                                A(
                                    Icon("whatsapp", cls="me-2"),
                                    wa_btn_label,
                                    href=whatsapp_url(f"Hello, I want to shop at {business_name}."),
                                    target="_blank",
                                    rel="noreferrer",
                                    cls="btn btn-light px-4 fw-semibold d-inline-flex align-items-center justify-content-center",
                                    style="min-height: 44px;",
                                    **whatsapp_track_attrs(),
                                ),
                                cls="d-flex flex-column flex-sm-row gap-3",
                                **Gsap.attrs("fade-up", duration=0.55, delay=0.3, ease="power3.out", mobile="simple"),
                            ),
                            Div(
                                *[
                                    Span(item.get("label", ""), cls="badge bg-light text-dark border")
                                    for item in (brand.get("hero_chips") or [])
                                    if isinstance(item, dict) and item.get("label")
                                ],
                                cls="d-flex flex-wrap gap-2 mt-4",
                            )
                            if brand.get("hero_chips")
                            else Div(),
                            cls="hero-copy-wrap",
                        ),
                        span=12,
                        lg=8,
                    ),
                    highlight_card,
                    cls="align-items-center hero-content-row",
                ),
            ),
            cls="hero-content-layer",
        ),
        cls="hero-shell position-relative",
    )


def category_card(category: Any) -> A:
    """Editorial category card linking directly to the filtered shop."""
    slug = _product_value(category, "slug", "")
    label = _product_value(category, "label", "")
    description = _product_value(category, "description", "")
    image = resolve_media_url(_product_value(category, "image_url", ""), category_slug=slug)
    return A(
        Div(
            Div(
                Img(src=image, alt=label, loading="lazy", width="480", height="360") if image else Div(),
                cls="sj-media-frame",
            ),
            Div(
                H3(label, cls="h5 fw-semibold mb-1 text-body"),
                P(description, cls="small text-body-secondary mb-2 line-clamp-2"),
                Span("Explore collection", Icon("arrow-right", cls="ms-1"), cls="small fw-semibold text-primary"),
                cls="p-3 p-md-4",
            ),
            cls="sj-card h-100",
        ),
        href=f"/shop?category={slug}" if slug else "/shop",
        cls="text-decoration-none d-block h-100",
    )


def featured_categories_section(categories: list[Any] | None = None) -> Div:
    """Home page category highlights."""
    categories = categories or []
    featured = categories[:6]
    brand = get_brand_config()
    eyebrow = brand.get("categories_eyebrow") or "Curated Categories"
    title = brand.get("categories_title") or "Dressing Every Room with Intention"
    copy = brand.get("categories_copy") or "Explore signature drapery, bedding, blinds, and soft finishing accents."
    return Div(
        Container(
            section_intro(eyebrow, title, copy),
            Row(
                *[Col(category_card(category), lg=4, md=6, span=12) for category in featured],
                cls="g-4",
                cols=1,
                cols_md=2,
                cols_lg=3,
                **Gsap.scroll_batch("> *", preset="fade-up", start="top 86%", stagger=0.06, duration=0.45, mobile="simple"),
            ),
        ),
        cls="sj-section",
    )


def product_card(product: Any) -> Div:
    """Editorial product card with Quick View, Quote Bag add, and WhatsApp Order."""
    name = _product_value(product, "name", "Product")
    slug = _product_value(product, "slug", name.lower().replace(" ", "-").replace("&", "and"))
    price = _product_value(product, "price", "")
    highlight = _product_value(product, "highlight", "")
    description = _product_value(product, "description", "")
    category_slug = _product_value(product, "category_slug", _product_value(product, "category", ""))
    image = resolve_media_url(
        _product_value(product, "image_url", _product_value(product, "image", "")),
        category_slug=category_slug,
    )
    category_title = _product_value(product, "_category_label", "") or _category_label(category_slug)
    product_id = _product_value(product, "id", None)
    message = f"Hello SJ Interiors, I want to order the {name} ({category_title}) priced at {price}."
    clean_price_val = str(price).replace("NGN", "").replace(",", "").strip()
    safe_name = str(name).replace("'", "")

    return Div(
        Div(
            Img(src=image, alt=name, loading="lazy", width="480", height="600") if image else Div(),
            Span(highlight, cls="sj-card-highlight") if highlight else None,
            Button(
                Icon("eye", cls="me-1"),
                "Quick View",
                type="button",
                variant="light",
                cls="sj-quickview-trigger",
                hx_get=f"/shop/product-modal/{slug}",
                hx_target="#quickViewModalBody",
                hx_swap="innerHTML",
                data_bs_toggle="modal",
                data_bs_target="#quickViewModal",
            ),
            cls="sj-media-frame sj-media-frame-portrait",
        ),
        Div(
            Div(
                Span(category_title, cls="small text-uppercase fw-semibold text-body-secondary", style="letter-spacing: 0.08em;"),
                H3(name, cls="h5 fw-semibold mt-1 mb-1 text-body"),
                P(description, cls="small text-body-secondary line-clamp-2 mb-3"),
                cls="flex-grow-1",
            ),
            Div(
                Div(Span(price, cls="sj-price fs-5"), cls="mb-2"),
                Div(
                    Button(
                        Icon("bag-plus", cls="me-1"),
                        "Add to Bag",
                        type="button",
                        variant="light",
                        cls="btn-sj-outline btn-sm flex-fill",
                        title="Add to WhatsApp Quote Bag",
                        onclick=(
                            f"window.addToQuoteBag({{id: '{slug}', name: '{safe_name}', "
                            f"price: '{price}', priceNum: {clean_price_val or 0}, "
                            f"image: '{image}', category: '{category_slug}'}});"
                        ),
                    ),
                    A(
                        Icon("whatsapp", cls="me-1"),
                        "Order",
                        href=whatsapp_url(message),
                        target="_blank",
                        rel="noreferrer",
                        cls="btn btn-sm btn-sj-whatsapp flex-fill",
                        title="Direct WhatsApp Order",
                        **whatsapp_track_attrs(product_id),
                    ),
                    cls="d-flex gap-2 w-100",
                ),
                cls="pt-3 border-top",
            ),
            cls="p-3 p-md-4 d-flex flex-column flex-grow-1",
        ),
        cls="sj-card h-100 d-flex flex-column",
    )


def product_grid(products: list[Any], categories: list[Any] | None = None, unavailable: bool = False) -> Div:
    """Responsive product grid."""
    if unavailable:
        return Div(
            Card(
                Div(
                    Icon("cloud-slash", style="font-size: 2.25rem;", cls="text-warning mb-3"),
                    H4("Catalog temporarily unavailable", cls="mb-2"),
                    P("We could not load the current catalog. Please try again shortly or contact the store.", cls="text-body-secondary"),
                    A("Contact the Store", href="/contact", cls="btn btn-sj-primary btn-sm mt-2"),
                    cls="p-5 text-center",
                ),
                cls="sj-editorial-panel border-0",
            ),
            cls="my-4",
        )
    if not products:
        return Div(
            Card(
                Div(
                    Icon("search", style="font-size: 2.25rem;", cls="text-body-secondary mb-3"),
                    H4("No products found", cls="mb-2"),
                    P("Try adjusting your search terms or category filter.", cls="text-body-secondary"),
                    A("View All Products", href="/shop", cls="btn btn-sj-primary btn-sm mt-2"),
                    cls="p-5 text-center",
                ),
                cls="sj-editorial-panel border-0",
            ),
            cls="my-4",
        )

    categories = categories if categories is not None else get_categories()
    by_slug = {_product_value(category, "slug", ""): _product_value(category, "label", "") for category in categories}
    prepared = []
    for product in products:
        if isinstance(product, dict):
            row = dict(product)
            row["_category_label"] = by_slug.get(row.get("category_slug", ""), _category_label(row.get("category_slug", "")))
            prepared.append(row)
        else:
            prepared.append(product)
    return Div(
        Row(
            *[Col(product_card(product), lg=4, md=6, span=12) for product in prepared],
            cls="g-4",
            cols=1,
            cols_md=2,
            cols_lg=3,
            **Gsap.scroll_batch("> *", preset="fade-up", start="top 90%", stagger=0.05, duration=0.4, mobile="simple"),
        ),
        cls="product-grid",
    )


def shop_search_and_sort_bar(
    active_category: str = "all",
    active_sort: str = "featured",
    query: str = "",
    categories: list[Any] | None = None,
) -> Div:
    """Integrated Category Tabs, Live Search debounced bar, and Sort selector."""
    categories = categories or []
    filter_items = [("all", "All")]
    filter_items.extend((_product_value(category, "slug", ""), _product_value(category, "label", "")) for category in categories)

    category_pills = Div(
        *[
            A(
                label,
                href=f"/shop?category={slug}&sort={active_sort}&q={query}" if slug != "all" else f"/shop?sort={active_sort}&q={query}",
                cls=f"filter-pill {'is-active' if active_category == slug else ''}",
            )
            for slug, label in filter_items
        ],
        cls="filter-bar d-flex flex-wrap gap-2 mb-3",
    )

    search_and_sort = Form(
        Row(
            Col(
                Div(
                    Span(Icon("search"), cls="input-group-text bg-transparent border-end-0 text-body-secondary"),
                    HtmlInput(
                        type="search",
                        name="q",
                        value=query,
                        aria_label="Search products",
                        placeholder="Search bedsheets, blackout curtains, velvet pillows, blinds...",
                        cls="form-control border-start-0 ps-0",
                        hx_get="/shop/results",
                        hx_trigger="keyup changed delay:350ms, search",
                        hx_target="#product-results-container",
                        hx_include="closest form",
                    ),
                    cls="input-group",
                ),
                lg=7,
                span=12,
                cls="mb-2 mb-lg-0",
            ),
            Col(
                Div(
                    HtmlInput(type="hidden", name="category", value=active_category),
                    HtmlSelect(
                        Option("Featured Collection", value="featured", selected=active_sort == "featured"),
                        Option("Price: Low to High", value="price_asc", selected=active_sort == "price_asc"),
                        Option("Price: High to Low", value="price_desc", selected=active_sort == "price_desc"),
                        Option("Name: A to Z", value="name_asc", selected=active_sort == "name_asc"),
                        name="sort",
                        aria_label="Sort products",
                        cls="form-select",
                        hx_get="/shop/results",
                        hx_target="#product-results-container",
                        hx_include="closest form",
                    ),
                    cls="d-flex align-items-center gap-2",
                ),
                lg=5,
                span=12,
            ),
            cls="g-2 align-items-center",
        ),
        method="get",
        action="/shop",
        cls="shop-controls-form mb-4 p-3",
    )

    return Div(category_pills, search_and_sort)


def shop_filter_bar(active_category: str, categories: list[Any] | None = None) -> Div:
    """Link-based category filter pills."""
    return shop_search_and_sort_bar(active_category=active_category, categories=categories)


def home_preview_section(products: list[Any]) -> Div:
    """Curated preview of products on the home page."""
    preview_products = products[:6]
    return Div(
        Container(
            section_intro(
                "Featured Pieces",
                "Curated for comfort, tailored for everyday elegance.",
                "Explore signature curtains, luxury bedding, and statement interior essentials.",
                align="start",
            ),
            product_grid(preview_products),
            Div(
                Button("Browse Full Shop", href="/shop", cls="btn-sj-primary px-4"),
                cls="text-center mt-4",
            ),
        ),
        cls="sj-section sj-section-soft",
    )


def lookbook_section(brand: dict[str, Any] | None = None, items: list[dict[str, Any]] | None = None) -> Div:
    """Editorial lookbook sourced from the public brand configuration."""
    brand = brand or get_brand_config()
    items = items if items is not None else (brand.get("lookbook_items") or [])
    values = brand.get("value_points") or []
    if not items and not values and not brand.get("short_intro"):
        return Div()
    value_cards = []
    for item in values:
        title = item.get("title", "") if isinstance(item, dict) else item[0]
        copy = item.get("copy", "") if isinstance(item, dict) else item[1]
        value_cards.append(
            Div(
                H3(title, cls="h6 fw-semibold mb-1 text-body"),
                P(copy, cls="small text-body-secondary mb-0"),
                cls="sj-editorial-panel p-3 mb-2",
            )
        )
    photos = []
    for index, item in enumerate(items[:2]):
        image = item.get("image_url") or item.get("image") or ""
        if image:
            photos.append(
                Img(
                    src=image,
                    alt=item.get("alt", ""),
                    cls="lookbook-main" if index == 0 else "lookbook-float",
                    loading="lazy",
                )
            )
    if not photos:
        photos.append(
            Img(
                src="/assets/media/cat-curtains.jpg",
                alt="SJ Interiors tailored drapery and soft furnishings",
                cls="lookbook-main",
                loading="lazy",
            )
        )
    return Div(
        Container(
            Row(
                Col(
                    section_intro(
                        _copy(brand, "home_values_eyebrow") or "Our Philosophy",
                        brand.get("about_subtitle") or "Quiet luxury in every room",
                        brand.get("short_intro") or "",
                        align="start",
                    ),
                    Div(*value_cards, cls="mt-3"),
                    lg=5,
                    span=12,
                ),
                Col(
                    Div(*photos, cls="lookbook-stack"),
                    lg=7,
                    span=12,
                    cls="mt-4 mt-lg-0",
                ),
                cls="align-items-center g-4",
            )
        ),
        cls="sj-section",
    )


def wholesale_cta_section(brand: dict[str, Any] | None = None) -> Div:
    """Contact CTA using configured public benefits."""
    brand = brand or get_brand_config()
    benefits = brand.get("wholesale_benefits") or []
    phone = get_whatsapp_number()
    if not benefits and not phone:
        return Div()
    return Div(
        Container(
            Row(
                Col(
                    Span(_copy(brand, "wholesale_eyebrow") or "Retail & Wholesale", cls="sj-eyebrow sj-eyebrow-light mb-2"),
                    H2(_copy(brand, "wholesale_title") or "Furnishing a home or hospitality project?", cls="sj-cta-title mb-3"),
                    P(_copy(brand, "wholesale_copy"), cls="text-white-50 mb-4"),
                    A(
                        Icon("whatsapp", cls="me-2"),
                        _copy(brand, "wholesale_button") or "Start on WhatsApp",
                        href=whatsapp_url("Hello, I would like to ask about an order.") if phone else "/contact",
                        target="_blank" if phone else None,
                        rel="noreferrer" if phone else None,
                        cls="btn btn-light fw-semibold px-4",
                        style="min-height: 44px; display: inline-flex; align-items: center;",
                        **whatsapp_track_attrs(),
                    ),
                    lg=6,
                    span=12,
                ),
                Col(
                    Div(
                        *[
                            Div(
                                Icon("check2-circle", cls="me-2 text-warning flex-shrink-0"),
                                Span(item, cls="text-white"),
                                cls="d-flex align-items-start gap-2 mb-3",
                            )
                            for item in benefits
                        ],
                        cls="p-4 rounded border border-secondary border-opacity-25",
                        style="background: rgba(255,255,255,0.04);",
                    ),
                    lg=6,
                    span=12,
                ),
                cls="align-items-center g-4",
            )
        ),
        cls="sj-section sj-section-cta",
    )


def testimonials_section(testimonials: list[dict] | None = None, brand: dict[str, Any] | None = None) -> Div:
    """Render only owner-managed review content; hide the section when empty."""
    testimonials = testimonials or []
    if not testimonials:
        return Div()
    cards = []
    for item in testimonials:
        rating = int(item.get("rating") or 5)
        text = item.get("review") or item.get("text") or ""
        role = item.get("role") or item.get("location") or "Client"
        cards.append(
            Col(
                Div(
                    Div(*[Icon("star-fill", cls="text-warning me-1") for _ in range(max(0, min(rating, 5)))], cls="d-flex mb-2"),
                    P(f'"{text}"', cls="fst-italic text-body-secondary mb-3 flex-grow-1"),
                    Div(
                        P(item.get("name") or "Client", cls="fw-semibold mb-0 text-body"),
                        Small(role, cls="text-body-secondary"),
                        cls="pt-3 border-top mt-auto",
                    ),
                    cls="sj-editorial-panel p-4 h-100 d-flex flex-column",
                ),
                lg=4,
                span=12,
            )
        )
    brand = brand or get_brand_config()
    return Div(
        Container(
            section_intro(
                _copy(brand, "home_testimonials_eyebrow") or "Client Words",
                _copy(brand, "home_testimonials_title") or "Trusted Across Homes & Shortlets",
                _copy(brand, "home_testimonials_copy"),
                align="center",
            ),
            Row(*cards, cls="g-4"),
        ),
        cls="sj-section sj-section-soft",
    )


def before_after_section(transformations: list[dict] | None = None, brand: dict[str, Any] | None = None) -> Div:
    """Show only owner-provided portfolio stories."""
    items = transformations or []
    if not items:
        return Div()
    cards = []
    for item in items:
        image = item.get("image_url") or item.get("image") or ""
        cards.append(
            Col(
                Div(
                    Div(Img(src=image, alt=item.get("title", ""), loading="lazy"), cls="sj-media-frame") if image else Div(),
                    Div(
                        Badge(item.get("tag") or item.get("category") or "Project", variant="secondary", cls="mb-2"),
                        H3(item.get("title", ""), cls="h4 fw-semibold mb-2"),
                        P(item.get("before") or item.get("before_desc") or "", cls="small text-body-secondary mb-2"),
                        P(item.get("after") or item.get("after_desc") or "", cls="small text-body fw-medium mb-0"),
                        cls="p-4",
                    ),
                    cls="sj-card h-100",
                ),
                lg=6,
                span=12,
            )
        )
    brand = brand or get_brand_config()
    return Div(
        Container(
            section_intro(
                _copy(brand, "home_portfolio_eyebrow") or "Transformations",
                _copy(brand, "home_portfolio_title") or "Space Elevations",
                _copy(brand, "home_portfolio_copy"),
                align="center",
            ),
            Row(*cards, cls="g-4"),
        ),
        cls="sj-section",
    )


def quote_bag_drawer() -> Div:
    """Offcanvas / Drawer displaying items in the multi-item WhatsApp quote bag."""
    return Div(
        Div(
            Div(
                H5("Your WhatsApp Quote Bag", cls="offcanvas-title fw-bold mb-0", id="quoteBagOffcanvasLabel"),
                Button(type="button", cls="btn-close", data_bs_dismiss="offcanvas", aria_label="Close"),
                cls="offcanvas-header border-bottom",
            ),
            Div(
                Div(
                    P("Your bag is currently empty.", cls="text-body-secondary text-center py-5"),
                    id="quote-bag-items-list",
                    cls="quote-bag-body flex-grow-1 overflow-auto p-3",
                ),
                Div(
                    Div(
                        Span("Estimated Total:", cls="fw-semibold"),
                        Span("NGN 0", id="quote-bag-subtotal", cls="sj-price h5 mb-0 text-primary"),
                        cls="d-flex justify-content-between align-items-center mb-3 pb-2 border-bottom",
                    ),
                    Div(
                        HtmlInput(
                            type="text",
                            name="bag_customer_name",
                            id="bag-customer-name",
                            aria_label="Your Full Name",
                            placeholder="Your Full Name (optional)",
                            cls="form-control form-control-sm mb-2",
                        ),
                        HtmlInput(
                            type="tel",
                            name="bag_customer_phone",
                            id="bag-customer-phone",
                            aria_label="Your Phone or Delivery City",
                            placeholder="Your Phone / Delivery City",
                            cls="form-control form-control-sm mb-3",
                        ),
                        Button(
                            Icon("whatsapp", cls="me-2"),
                            "Send Order to WhatsApp",
                            type="button",
                            cls="btn-sj-whatsapp w-100 py-2",
                            onclick="window.dispatchQuoteBagToWhatsApp();",
                        ),
                        Button(
                            "Clear Bag",
                            type="button",
                            variant="link",
                            cls="btn-sm text-body-secondary w-100 mt-1",
                            onclick="window.clearQuoteBag();",
                        ),
                        cls="quote-bag-checkout-box",
                    ),
                    cls="p-3 bg-body-tertiary border-top mt-auto",
                ),
                cls="offcanvas-body d-flex flex-column p-0 h-100",
            ),
            cls="offcanvas-content h-100",
        ),
        cls="offcanvas offcanvas-end shadow-lg",
        tabindex="-1",
        id="quoteBagOffcanvas",
        aria_labelledby="quoteBagOffcanvasLabel",
        style="width: 24rem; max-width: 90vw;",
    )


def product_quick_view_modal() -> Div:
    """Bootstrap modal shell for product quick-view details."""
    return Div(
        Div(
            Div(
                Div(
                    Span("Product Overview", cls="modal-title h5 fw-semibold"),
                    Button(type="button", cls="btn-close", data_bs_dismiss="modal", aria_label="Close"),
                    cls="modal-header border-bottom",
                ),
                Div(
                    Div("Loading product details...", cls="text-center py-5 text-body-secondary"),
                    cls="modal-body p-4",
                    id="quickViewModalBody",
                ),
                cls="modal-content border-0 shadow",
            ),
            cls="modal-dialog modal-lg modal-dialog-centered",
        ),
        cls="modal fade",
        id="quickViewModal",
        tabindex="-1",
        aria_hidden="true",
    )


def quick_view_modal_fragment(product: Any) -> Div:
    """Render rich quick-view modal inner content."""
    if not product:
        return Div("Product not found.", cls="text-body-secondary p-4 text-center")

    name = _product_value(product, "name", "Product")
    slug = _product_value(product, "slug", name.lower().replace(" ", "-"))
    price = _product_value(product, "price", "")
    description = _product_value(product, "description", "")
    category_slug = _product_value(product, "category_slug", _product_value(product, "category", ""))
    image = resolve_media_url(
        _product_value(product, "image_url", _product_value(product, "image", "")),
        category_slug=category_slug,
    )
    images = _product_value(product, "images", []) or []
    highlight = _product_value(product, "highlight", "")
    stock_status = _product_value(product, "stock_status", "in_stock")
    product_id = _product_value(product, "id", None)

    clean_price_val = str(price).replace("NGN", "").replace(",", "").strip()
    direct_msg = f"Hello SJ Interiors, I want to order {name} ({price})."
    safe_name = str(name).replace("'", "")

    extra_thumbs = []
    if images and isinstance(images, list):
        for img_url in images[:4]:
            extra_thumbs.append(
                Img(
                    src=img_url,
                    alt=name,
                    cls="rounded border me-2",
                    style="width: 4rem; height: 4rem; object-fit: cover; cursor: pointer;",
                    onclick=f"document.getElementById('quickViewMainImg').src = '{img_url}';",
                )
            )

    return Row(
        Col(
            Div(
                Img(
                    src=image,
                    id="quickViewMainImg",
                    alt=name,
                    cls="w-100 rounded object-fit-cover border",
                    style="max-height: 22rem;",
                ),
                Div(*extra_thumbs, cls="d-flex mt-2 overflow-auto") if extra_thumbs else None,
                cls="mb-3 mb-md-0",
            ),
            md=6,
            span=12,
        ),
        Col(
            Div(
                Div(
                    Badge(_category_label(category_slug, get_categories()), variant="light", cls="me-2 border text-body"),
                    Badge(highlight, variant="secondary") if highlight else None,
                    Badge(
                        stock_status.replace("_", " ").title(),
                        variant="success" if stock_status == "in_stock" else "secondary",
                        cls="ms-auto",
                    ),
                    cls="d-flex align-items-center mb-2",
                ),
                H2(name, cls="sj-display h3 mb-2"),
                P(price, cls="sj-price h4 text-primary mb-3"),
                P(description, cls="text-body-secondary mb-4"),
                Div(
                    Button(
                        Icon("bag-plus", cls="me-2"),
                        "Add to WhatsApp Bag",
                        type="button",
                        variant="light",
                        cls="btn-sj-outline w-100 mb-2 py-2",
                        onclick=(
                            f"window.addToQuoteBag({{id: '{slug}', name: '{safe_name}', "
                            f"price: '{price}', priceNum: {clean_price_val or 0}, "
                            f"image: '{image}', category: '{category_slug}'}});"
                            "const modal = bootstrap.Modal.getInstance(document.getElementById('quickViewModal'));"
                            "if (modal) modal.hide();"
                        ),
                    ),
                    A(
                        Icon("whatsapp", cls="me-2"),
                        "Direct 1-Click Order",
                        href=whatsapp_url(direct_msg),
                        target="_blank",
                        rel="noreferrer",
                        cls="btn btn-sj-whatsapp w-100 py-2",
                        **whatsapp_track_attrs(product_id),
                    ),
                    cls="pt-3 border-top",
                ),
                cls="d-flex flex-column h-100 justify-content-between",
            ),
            md=6,
            span=12,
        ),
        cls="g-4 align-items-center",
    )


def page_intro_banner(eyebrow: str, title: str, copy: str) -> Div:
    """Compact editorial header band for interior pages."""
    return Div(
        Container(
            Div(Span(eyebrow, cls="sj-eyebrow mb-2"), cls="mb-2") if eyebrow else Div(),
            H1(title, cls="sj-interior-title mb-2") if title else Div(),
            P(copy, cls="sj-interior-copy mb-0") if copy else Div(),
        ),
        cls="sj-interior-hero",
    )


def page_shell(page_title: str, current_path: str, *sections: Any) -> tuple[Any, ...]:
    """Compose a complete page with shared shell pieces."""
    try:
        initial_content_version = get_public_content_version()
    except Exception:
        initial_content_version = ""
    return (
        Title(f"{page_title} | {get_brand_config().get('business_name') or 'SJ Interiors'}"),
        skip_to_content_link(),
        Div(
            site_nav(current_path),
            Main(*sections, id="main-content", cls="site-main"),
            site_footer(),
            floating_whatsapp_button(),
            quote_bag_drawer(),
            product_quick_view_modal(),
            Script(f"""
                // Refresh public content after an admin edit while protecting unsaved form input.
                (function() {{
                    let contentVersion = '{initial_content_version}';
                    let refreshNoticeShown = false;
                    async function checkPublicContent() {{
                        if (document.hidden) return;
                        try {{
                            const response = await fetch('/content/version', {{ cache: 'no-store' }});
                            if (!response.ok) return;
                            const body = await response.json();
                            if (!contentVersion) {{ contentVersion = body.version; window.location.reload(); return; }}
                            if (body.version !== contentVersion) {{
                                const hasDraft = Array.from(document.querySelectorAll('input, textarea, select'))
                                    .some((field) => !field.disabled && field.value && field.value !== field.defaultValue);
                                if (!hasDraft) {{ window.location.reload(); return; }}
                                if (!refreshNoticeShown) {{
                                    refreshNoticeShown = true;
                                    const notice = document.createElement('div');
                                    notice.className = 'alert alert-info position-fixed bottom-0 start-50 translate-middle-x shadow';
                                    notice.style.zIndex = '2100';
                                    notice.innerHTML = 'Store content changed. <button type="button" class="btn btn-sm btn-primary ms-2">Refresh</button>';
                                    notice.querySelector('button').addEventListener('click', () => window.location.reload());
                                    document.body.appendChild(notice);
                                }}
                            }}
                        }} catch (_) {{ /* The next poll retries after network recovery. */ }}
                    }}
                    window.setInterval(checkPublicContent, 20000);
                    document.addEventListener('visibilitychange', checkPublicContent);
                }})();

                // Quote Bag Runtime
                const WA_NUM = '{get_whatsapp_number()}';
                window.getQuoteBag = function() {{
                    try {{
                        return JSON.parse(localStorage.getItem('sj_quote_bag') || '[]');
                    }} catch (e) {{
                        return [];
                    }}
                }};

                window.saveQuoteBag = function(bag) {{
                    localStorage.setItem('sj_quote_bag', JSON.stringify(bag));
                    window.renderQuoteBag();
                }};

                window.addToQuoteBag = function(item) {{
                    const bag = window.getQuoteBag();
                    const existing = bag.find(x => x.id === item.id);
                    if (existing) {{
                        existing.qty = (existing.qty || 1) + 1;
                    }} else {{
                        bag.push({{ ...item, qty: 1 }});
                    }}
                    window.saveQuoteBag(bag);
                    const toast = document.createElement('div');
                    toast.className = 'position-fixed bottom-0 start-50 translate-middle-x mb-4 px-4 py-2 bg-dark text-white rounded-pill shadow-lg small';
                    toast.style.zIndex = '2000';
                    toast.innerHTML = '<i class="bi bi-bag-check-fill text-warning me-2"></i>Added <strong>' + item.name + '</strong> to Quote Bag';
                    document.body.appendChild(toast);
                    setTimeout(() => toast.remove(), 2500);
                }};

                window.updateBagQty = function(id, delta) {{
                    let bag = window.getQuoteBag();
                    const item = bag.find(x => x.id === id);
                    if (item) {{
                        item.qty = (item.qty || 1) + delta;
                        if (item.qty <= 0) {{
                            bag = bag.filter(x => x.id !== id);
                        }}
                    }}
                    window.saveQuoteBag(bag);
                }};

                window.clearQuoteBag = function() {{
                    window.saveQuoteBag([]);
                }};

                window.renderQuoteBag = function() {{
                    const bag = window.getQuoteBag();
                    const badge = document.getElementById('cart-item-count');
                    const totalCount = bag.reduce((sum, x) => sum + (x.qty || 1), 0);
                    if (badge) badge.innerText = totalCount;

                    const list = document.getElementById('quote-bag-items-list');
                    const subtotalEl = document.getElementById('quote-bag-subtotal');
                    if (!list) return;

                    if (bag.length === 0) {{
                        list.innerHTML = '<div class="text-center py-5 text-muted"><p class="mb-1">Your quote bag is empty.</p><small>Browse products and click "Add to Bag" to build your order.</small></div>';
                        if (subtotalEl) subtotalEl.innerText = 'NGN 0';
                        return;
                    }}

                    let subtotal = 0;
                    let html = '';
                    bag.forEach(item => {{
                        const qty = item.qty || 1;
                        const itemPrice = parseFloat(item.priceNum) || 0;
                        const lineTotal = itemPrice * qty;
                        subtotal += lineTotal;

                        html += `
                            <div class="d-flex align-items-center justify-content-between p-2 mb-2 bg-white rounded border">
                                <img src="${{item.image || ''}}" class="rounded me-2" style="width: 3.5rem; height: 3.5rem; object-fit: cover;">
                                <div class="flex-grow-1 me-2 overflow-hidden">
                                    <p class="fw-semibold mb-0 text-truncate small">${{item.name}}</p>
                                    <span class="text-muted small">${{item.price}}</span>
                                </div>
                                <div class="d-flex align-items-center gap-1">
                                    <button type="button" class="btn btn-sm btn-outline-secondary px-2 py-0" onclick="window.updateBagQty('${{item.id}}', -1)">-</button>
                                    <span class="fw-bold px-1 small">${{qty}}</span>
                                    <button type="button" class="btn btn-sm btn-outline-secondary px-2 py-0" onclick="window.updateBagQty('${{item.id}}', 1)">+</button>
                                </div>
                            </div>
                        `;
                    }});
                    list.innerHTML = html;
                    if (subtotalEl) {{
                        subtotalEl.innerText = 'NGN ' + subtotal.toLocaleString();
                    }}
                }};

                window.dispatchQuoteBagToWhatsApp = function() {{
                    const bag = window.getQuoteBag();
                    if (bag.length === 0) {{
                        alert('Your quote bag is empty.');
                        return;
                    }}
                    const name = document.getElementById('bag-customer-name')?.value.trim() || 'Client';
                    const phone = document.getElementById('bag-customer-phone')?.value.trim() || '';

                    let msg = `Hello SJ Interiors, my name is ${{name}}.\\n`;
                    if (phone) msg += `Contact / City: ${{phone}}\\n`;
                    msg += `\\nI would like to place an order / quote for the following items:\\n\\n`;

                    let subtotal = 0;
                    bag.forEach((it, idx) => {{
                        const q = it.qty || 1;
                        const p = parseFloat(it.priceNum) || 0;
                        subtotal += (p * q);
                        msg += `${{idx + 1}}. ${{it.name}} (Qty: ${{q}}) — ${{it.price}}\\n`;
                    }});

                    msg += `\\nEstimated Total: NGN ${{subtotal.toLocaleString()}}\\n`;
                    msg += `\\nPlease confirm availability and delivery timeframe. Thank you!`;

                    const waUrl = 'https://wa.me/' + WA_NUM + '?text=' + encodeURIComponent(msg);
                    window.open(waUrl, '_blank');
                }};

                document.addEventListener('DOMContentLoaded', function() {{
                    window.renderQuoteBag();
                }});
            """),
            cls="site-app",
        ),
    )


def services_grid(services: list[Any]) -> Div:
    """Render the service catalog from Supabase rows."""
    cards = []
    for index, service in enumerate(services, start=1):
        title = _product_value(service, "title", "")
        slug = _product_value(service, "slug", "")
        summary = _product_value(service, "summary", "")
        image = resolve_media_url(_product_value(service, "image_url", ""), service_slug=slug)
        items = _product_value(service, "items", []) or []
        inclusions = [
            Div(
                Icon("check2", cls="text-primary me-2 flex-shrink-0"),
                Div(
                    P(item.get("name", ""), cls="fw-semibold mb-0 small text-body"),
                    Small(item.get("desc", ""), cls="text-body-secondary"),
                ),
                cls="d-flex align-items-start py-1 border-bottom",
            )
            for item in items[:5]
            if isinstance(item, dict)
        ]
        cards.append(
            Col(
                Div(
                    Div(Img(src=image, alt=title, loading="lazy"), cls="sj-media-frame") if image else Div(),
                    Div(
                        Span(f"Division {index:02d}", cls="sj-eyebrow mb-2"),
                        H3(title, cls="h5 fw-semibold text-body mb-2"),
                        P(summary, cls="small text-body-secondary mb-3"),
                        Div(
                            P("Included", cls="fw-semibold small text-body mb-2"),
                            Div(*inclusions),
                            cls="sj-soft-panel p-3 mb-3",
                        )
                        if inclusions
                        else Div(),
                        A(
                            Icon("whatsapp", cls="me-2"),
                            "Request a Quote",
                            href=whatsapp_url(f"Hello, I would like a quotation for {title}."),
                            target="_blank",
                            rel="noreferrer",
                            cls="btn btn-sm btn-sj-whatsapp w-100 mt-auto",
                            **whatsapp_track_attrs(),
                        ),
                        cls="p-4 d-flex flex-column flex-grow-1",
                    ),
                    cls="sj-card h-100 d-flex flex-column",
                ),
                lg=4,
                md=6,
                span=12,
            )
        )
    return Div(
        Row(
            *cards,
            cls="g-4",
            cols=1,
            cols_md=2,
            cols_lg=3,
            **Gsap.scroll_batch("> *", preset="fade-up", start="top 88%", stagger=0.06, duration=0.45, mobile="simple"),
        ),
        cls="services-grid",
    )


def service_inquiry_form() -> Form:
    """Interactive multi-category service planner & quote builder form."""
    categories = get_services()

    category_boxes = []
    for cat in categories:
        slug = cat.get("slug", "")
        category_boxes.append(
            Col(
                Div(
                    HtmlInput(
                        type="checkbox",
                        name="selected_services",
                        value=slug,
                        cls="form-check-input me-2 mt-1",
                        id=f"cat-chk-{slug}",
                    ),
                    HtmlLabel(
                        Span(cat.get("title", ""), cls="d-block fw-semibold text-body small"),
                        Small(cat.get("summary", ""), cls="text-body-secondary"),
                        fr=f"cat-chk-{slug}",
                        cls="form-check-label w-100",
                    ),
                    cls="form-check d-flex align-items-start p-3 sj-editorial-panel h-100 mb-0",
                ),
                md=6,
                span=12,
            )
        )

    return Form(
        Div(
            H4("1. Select Service Categories Needed", cls="h5 fw-semibold text-primary mb-2"),
            P("Tick all the areas that apply to your apartment, home, or commercial project:", cls="small text-body-secondary mb-3"),
            Row(*category_boxes, cls="g-2 mb-3"),
            cls="mb-3",
        ),
        Hr(cls="my-4"),
        Div(
            H4("2. Project Scope & Room Details", cls="h5 fw-semibold text-primary mb-3"),
            Row(
                Col(
                    HtmlLabel("Apartment / Project Type", fr="inquiry-app-type", cls="form-label small fw-semibold"),
                    HtmlSelect(
                        Option("Full Duplex / Mansion", value="duplex"),
                        Option("3-4 Bedroom Flat", value="3_4_bed"),
                        Option("1-2 Bedroom Apartment", value="1_2_bed"),
                        Option("Shortlet / Airbnb Apartment", value="shortlet"),
                        Option("Hotel / Commercial Suite", value="hotel"),
                        Option("Single Room Refresh", value="single_room"),
                        name="property_type",
                        id="inquiry-app-type",
                        cls="form-select",
                    ),
                    md=6,
                    span=12,
                    cls="mb-3",
                ),
                Col(
                    HtmlLabel("Estimated Window Count", fr="inquiry-windows", cls="form-label small fw-semibold"),
                    HtmlInput(
                        type="number",
                        name="window_count",
                        id="inquiry-windows",
                        min="1",
                        max="50",
                        placeholder="e.g. 5 windows",
                        cls="form-control",
                    ),
                    md=6,
                    span=12,
                    cls="mb-3",
                ),
            ),
            Div(
                HtmlLabel("Project Description & Specific Requirements", fr="inquiry-message", cls="form-label small fw-semibold"),
                Textarea(
                    name="message",
                    id="inquiry-message",
                    rows="3",
                    cls="form-control",
                    placeholder="Provide details (e.g. Living room French pleat blackout curtains, 2 king beds, full kitchenware setup for shortlet, Ilorin delivery...)",
                ),
                cls="mb-3",
            ),
            cls="mb-3",
        ),
        Hr(cls="my-4"),
        Div(
            H4("3. Your Contact Details", cls="h5 fw-semibold text-primary mb-3"),
            Row(
                Col(
                    HtmlLabel("Full Name", fr="inquiry-name", cls="form-label small fw-semibold"),
                    HtmlInput(
                        type="text",
                        name="customer_name",
                        id="inquiry-name",
                        required=True,
                        cls="form-control",
                        placeholder="e.g. Adebayo Olamide",
                    ),
                    md=6,
                    span=12,
                    cls="mb-3",
                ),
                Col(
                    HtmlLabel("Phone Number (WhatsApp Active)", fr="inquiry-phone", cls="form-label small fw-semibold"),
                    HtmlInput(
                        type="tel",
                        name="phone",
                        id="inquiry-phone",
                        required=True,
                        cls="form-control",
                        placeholder="e.g. 08026022672",
                    ),
                    md=6,
                    span=12,
                    cls="mb-3",
                ),
            ),
            Row(
                Col(
                    HtmlLabel("Email Address (Optional)", fr="inquiry-email", cls="form-label small fw-semibold"),
                    HtmlInput(
                        type="email",
                        name="email",
                        id="inquiry-email",
                        cls="form-control",
                        placeholder="e.g. you@example.com",
                    ),
                    md=6,
                    span=12,
                    cls="mb-3",
                ),
                Col(
                    HtmlLabel("Delivery City / State", fr="inquiry-city", cls="form-label small fw-semibold"),
                    HtmlInput(
                        type="text",
                        name="city",
                        id="inquiry-city",
                        cls="form-control",
                        placeholder="e.g. Ilorin, Kwara State",
                    ),
                    md=6,
                    span=12,
                    cls="mb-3",
                ),
            ),
            cls="mb-3",
        ),
        Div(
            Button(
                Icon("send-check", cls="me-2"),
                "Submit Service Request",
                type="submit",
                cls="btn-sj-primary w-100 py-2",
                hx_post="/services/inquiry",
                hx_target="#service-form-result",
                hx_swap="innerHTML",
                hx_disabled_elt="this",
            ),
            Div(id="service-form-result", cls="mt-3"),
            cls="mt-4",
        ),
        action="/services/inquiry",
        method="post",
        cls="service-inquiry-form",
    )


def get_services_from_component() -> list[Any]:
    """Fetch services from the data layer (imported here to avoid circular imports)."""
    try:
        from .services import get_services as _get_services
    except ImportError:
        from services import get_services as _get_services
    return _get_services()


def how_it_works_section(brand: dict[str, Any] | None = None) -> Div:
    """Process steps section showing how SJ Interiors works with customers."""
    brand = brand or get_brand_config()
    copy = brand.get("storefront_copy") or {}
    steps = copy.get("service_steps", []) if isinstance(copy, dict) else []
    if not steps:
        return Div()

    return Div(
        Container(
            section_intro(
                _copy(brand, "service_steps_eyebrow"),
                _copy(brand, "service_steps_title"),
                _copy(brand, "service_steps_copy"),
                align="center",
            ),
            Row(
                *[
                    Col(
                        Div(
                            Div(Span(step["number"]), cls="step-badge"),
                            H4(step["title"], cls="h6 fw-semibold text-body mb-2"),
                            P(step["description"], cls="small text-body-secondary mb-0"),
                            cls="sj-editorial-panel p-4 text-center h-100",
                        ),
                        lg=3,
                        md=6,
                        span=12,
                    )
                    for step in steps
                ],
                cls="g-4",
                cols=1,
                cols_md=2,
                cols_lg=4,
            ),
        ),
        cls="sj-section sj-section-soft",
    )


def empty_state(title: str, message: str, action_label: str = "", action_href: str = "") -> Div:
    """Reusable empty state component."""
    elements = [
        H3(title, cls="h4 fw-semibold text-body mb-2"),
        P(message, cls="text-body-secondary mx-auto", style="max-width: 28rem;"),
    ]
    if action_label and action_href:
        elements.append(Button(action_label, href=action_href, cls="btn-sj-primary mt-3"))
    return Div(*elements, cls="text-center py-5 empty-state")


def loading_spinner() -> Div:
    """HTMX loading indicator."""
    return Div(
        Div(cls="spinner-border text-primary", role="status"),
        Span("Loading...", cls="visually-hidden"),
        cls="d-flex justify-content-center py-4",
        id="loading-spinner",
    )


def skip_to_content_link() -> A:
    """Skip-to-content accessibility link."""
    return A(
        "Skip to main content",
        href="#main-content",
        cls="sr-only sr-only-focusable",
    )


def toast_message(message: str, msg_type: str = "success") -> Div:
    """Toast notification for HTMX responses."""
    return Div(
        message,
        cls=f"alert alert-{msg_type} alert-dismissible fade show",
        role="alert",
        hx_swap_oob="true",
        id="toast-container",
    )


def contact_form() -> Form:
    """HTMX-powered contact form."""
    return Form(
        Div(
            HtmlLabel("Your Name", fr="contact-name", cls="form-label small fw-semibold"),
            HtmlInput(
                type="text",
                name="name",
                id="contact-name",
                required=True,
                cls="form-control",
                placeholder="e.g. Adebayo Olamide",
            ),
            cls="mb-3",
        ),
        Div(
            HtmlLabel("Phone Number", fr="contact-phone", cls="form-label small fw-semibold"),
            HtmlInput(
                type="tel",
                name="phone",
                id="contact-phone",
                required=True,
                cls="form-control",
                placeholder="e.g. 08026022672",
            ),
            cls="mb-3",
        ),
        Div(
            HtmlLabel("Email", fr="contact-email", cls="form-label small fw-semibold"),
            HtmlInput(
                type="email",
                name="email",
                id="contact-email",
                required=True,
                cls="form-control",
                placeholder="e.g. you@example.com",
            ),
            cls="mb-3",
        ),
        Div(
            HtmlLabel("Message", fr="contact-message", cls="form-label small fw-semibold"),
            Textarea(
                name="message",
                id="contact-message",
                rows="4",
                required=True,
                cls="form-control",
                placeholder="How can we help you?",
            ),
            cls="mb-3",
        ),
        Button(
            "Send Message",
            type="submit",
            cls="btn-sj-primary px-4",
            hx_post="/contact/submit",
            hx_target="#contact-form-result",
            hx_swap="innerHTML",
            hx_disabled_elt="this",
        ),
        Div(id="contact-form-result", cls="mt-3"),
        action="/contact/submit",
        method="post",
        cls="contact-form",
    )


def order_lookup_form() -> Form:
    """Order lookup form for the order-lookup page."""
    return Form(
        Div(
            HtmlLabel("Order Number", fr="order-number", cls="form-label small fw-semibold"),
            HtmlInput(
                type="text",
                name="order_number",
                id="order-number",
                required=True,
                cls="form-control",
                placeholder="e.g. SJ-2026-12345678",
            ),
            Small("Format: SJ-YYYY-XXXXXXXX", cls="form-text text-body-secondary"),
            cls="mb-3",
        ),
        Div(
            HtmlLabel("Phone number used for the order", fr="order-phone", cls="form-label small fw-semibold"),
            HtmlInput(
                type="tel",
                name="phone",
                id="order-phone",
                required=True,
                cls="form-control",
                autocomplete="tel",
            ),
            cls="mb-3",
        ),
        Button(
            "Track My Order",
            type="submit",
            cls="btn-sj-primary px-4",
            hx_get="/order-lookup/result",
            hx_include="#order-number, #order-phone",
            hx_target="#order-result",
            hx_swap="innerHTML",
        ),
        Div(id="order-result", cls="mt-4"),
        method="get",
        cls="order-lookup-form",
    )


def order_status_result_card(order: dict | None, searched_num: str = "") -> Div:
    """Render customer-facing order status card with timeline."""
    if not order:
        return Div(
            Div(
                Icon("exclamation-circle", style="font-size: 2.25rem;", cls="text-warning mb-3"),
                H4("Order Not Found", cls="mb-2"),
                P(
                    f"We could not locate an order matching '{searched_num}'. Please check the order number or contact our WhatsApp support team.",
                    cls="text-body-secondary small",
                ),
                A(
                    Icon("whatsapp", cls="me-2"),
                    "Ask Support on WhatsApp",
                    href=whatsapp_url(f"Hello SJ Interiors, I'm checking on my order with reference '{searched_num}'."),
                    target="_blank",
                    rel="noreferrer",
                    cls="btn btn-sm btn-sj-whatsapp mt-2",
                    **whatsapp_track_attrs(),
                ),
                cls="sj-soft-panel p-4 text-center",
            )
        )

    order_num = order.get("order_number", searched_num)
    status = order.get("status", "processing").lower()

    status_steps = ["processing", "shipped", "delivered"]
    current_idx = status_steps.index(status) if status in status_steps else 0

    timeline_nodes = []
    for idx, step in enumerate(status_steps):
        is_done = idx <= current_idx
        is_current = idx == current_idx
        timeline_nodes.append(
            Div(
                Div(
                    Icon("check" if is_done else "circle", style="font-size: 0.9rem;"),
                    cls=f"rounded-circle d-flex align-items-center justify-content-center text-white {'bg-success' if is_done else 'bg-secondary'}",
                    style="width: 2rem; height: 2rem;",
                ),
                Span(step.title(), cls=f"small mt-1 {'fw-bold text-success' if is_current else 'text-body-secondary'}"),
                cls="d-flex flex-column align-items-center flex-grow-1",
            )
        )

    return Div(
        Div(
            Div(
                H3(f"Order {order_num}", cls="h5 fw-bold mb-0 text-primary"),
                Badge(
                    status.title(),
                    variant={"processing": "warning", "shipped": "info", "delivered": "success", "cancelled": "danger"}.get(status, "secondary"),
                ),
                cls="d-flex justify-content-between align-items-center mb-3",
            ),
            Div(
                *timeline_nodes,
                cls="d-flex justify-content-between align-items-center my-4 py-3 sj-soft-panel",
            ),
            Div(
                A(
                    Icon("whatsapp", cls="me-2"),
                    "Inquire on WhatsApp",
                    href=whatsapp_url(f"Hello SJ Interiors, I'm inquiring about the delivery timeline for Order {order_num}."),
                    target="_blank",
                    rel="noreferrer",
                    cls="btn btn-sm btn-sj-whatsapp w-100",
                    **whatsapp_track_attrs(),
                ),
                cls="mt-3",
            ),
            cls="sj-editorial-panel p-4",
        )
    )
