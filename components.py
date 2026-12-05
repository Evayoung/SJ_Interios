"""Reusable page components for the SJ Interiors website."""

from __future__ import annotations

from typing import Any
from urllib.parse import quote

from fasthtml.common import *

from faststrap import Badge, Button, Card, Carousel, CarouselItem, Col, Container, Icon, Navbar, Row

try:
    from .services import get_brand_config, get_categories, get_public_content_version, get_services, get_whatsapp_number
except ImportError:
    from services import get_brand_config, get_categories, get_public_content_version, get_services, get_whatsapp_number


def whatsapp_url(message: str, phone: str = "") -> str:
    """Build a WhatsApp deep link for storefront actions."""
    if not phone:
        phone = get_whatsapp_number()
    phone = "".join(character for character in phone if character.isdigit())
    if not phone:
        return "/contact"
    clean_phone = str(phone).replace("+", "").replace(" ", "").replace("-", "")
    return f"https://wa.me/{clean_phone}?text={quote(message)}"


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
    """Shared intro block for major sections."""
    text_cls = "text-center" if align == "center" else "text-start"
    margin_cls = "mx-auto" if align == "center" else ""
    return Div(
        Badge(eyebrow, variant="light", cls="section-eyebrow"),
        H2(title, cls=f"section-title {text_cls}"),
        P(copy, cls=f"section-copy {text_cls} {margin_cls}"),
        cls="section-heading",
    )


def nav_link(label: str, href: str, current_path: str) -> A:
    """Create a styled navigation link with active state."""
    active = "nav-current" if current_path == href else ""
    return A(label, href=href, cls=f"nav-link {active}")


def site_nav(current_path: str, brand: dict[str, Any] | None = None) -> Nav:
    """Top navigation shared across pages."""
    brand = brand or get_brand_config()
    brand_lockup = Div(
        Span(brand.get("business_name") or "Store", cls="brand-name"),
        Span(brand.get("business_subtitle") or "", cls="brand-subtitle"),
        cls="brand-lockup d-flex flex-column",
    )
    nav_items = Div(
        nav_link("Home", "/", current_path),
        nav_link("Shop", "/shop", current_path),
        nav_link("Services", "/services", current_path),
        nav_link("About", "/about", current_path),
        nav_link("Contact", "/contact", current_path),
        cls="navbar-nav ms-lg-auto me-lg-3 align-items-lg-center gap-2",
    )
    nav_cta = Div(
        Button("Shop Now", href="/shop", cls="site-nav-cta px-4"),
        cls="d-flex align-items-center mt-3 mt-lg-0",
    )
    theme_toggle = Button(
        Icon("moon"),
        cls="theme-toggle ms-2",
        onclick="toggleTheme()",
        aria_label="Toggle dark mode",
    )
    return Navbar(
        nav_items,
        nav_cta,
        theme_toggle,
        brand=brand_lockup,
        brand_href="/",
        fixed="top",
        id="site-nav",
        cls="site-nav shadow-sm px-2",
    )


def footer_social_links(socials: list[dict[str, Any]] | None = None) -> Div:
    """Social icon set configured by the store owners."""
    return Div(*[
        A(Icon(item.get("icon") or "link"), href=item.get("href", "#"), target="_blank",
          rel="noreferrer", aria_label=item.get("label", "Social profile"), cls="social-icon")
        for item in (socials or []) if item.get("href")
    ], cls="d-flex gap-2 justify-content-start")


def site_footer(brand: dict[str, Any] | None = None) -> Div:
    """Shared footer populated from public brand configuration."""
    brand = brand or get_brand_config()
    phones = brand.get("phone_numbers") or []
    if isinstance(phones, str):
        phones = [number.strip() for number in phones.split(",") if number.strip()]
    socials = brand.get("socials") or []
    return Div(Container(Row(
        Col(H3(brand.get("business_name") or "Store", cls="footer-brand"),
            P(brand.get("short_intro") or "", cls="footer-copy"), footer_social_links(socials),
            lg=5, span=12, cls="mb-4 mb-lg-0"),
        Col(H4("Quick Links", cls="footer-title"),
            A("Home", href="/", cls="footer-link d-block"), A("Shop", href="/shop", cls="footer-link d-block"),
            A("Services", href="/services", cls="footer-link d-block"), A("About", href="/about", cls="footer-link d-block"),
            A("Contact", href="/contact", cls="footer-link d-block"), A("Order Lookup", href="/order-lookup", cls="footer-link d-block"),
            lg=3, md=6, span=12, cls="mb-4 mb-md-0"),
        Col(H4("Reach Us", cls="footer-title"),
            *[P(number, cls="footer-link") for number in phones],
            *[P(item.get("handle") or item.get("label") or "", cls="footer-link") for item in socials],
            P(brand.get("address") or "", cls="footer-link"), lg=4, md=6, span=12),
        cls="g-4", cols=1, cols_md=2, cols_lg=3),
        Div(P("", cls="footer-note mb-0"), cls="footer-base mt-4 pt-4")), cls="site-footer mt-5")


def floating_whatsapp_button() -> A:
    """Offer WhatsApp when configured, otherwise route to the contact page."""
    phone = get_whatsapp_number()
    if not phone:
        return A(Icon("chat-dots"), Span("Contact Us", cls="ms-2"), href="/contact", cls="floating-whatsapp")
    return A(Icon("whatsapp"), Span("WhatsApp Us", cls="ms-2"),
             href=whatsapp_url("Hello, I would like to place an order.", phone=phone),
             target="_blank", rel="noreferrer", aria_label="Chat with the store", cls="floating-whatsapp")


def hero_section(brand: dict[str, Any] | None = None, hero_slides: list[Any] | None = None) -> Div:
    """Home page hero with auto-scrolling carousel background."""
    brand = brand or get_brand_config()
    hero_slides = hero_slides if hero_slides is not None else (brand.get("hero_slides") or [])
    business_name = brand.get("business_name") or "Store"
    tagline = brand.get("tagline") or ""
    services = get_services()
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
    hero_note = brand.get("hero_note") or ""
    highlight_card = Card(
        Badge(brand.get("hero_badge") or "", cls="hero-side-badge mb-3") if brand.get("hero_badge") else Div(),
        H3(brand.get("hero_title") or "", cls="hero-side-title") if brand.get("hero_title") else Div(),
        P(hero_note, cls="hero-side-copy") if hero_note else Div(),
        Div(*[Div(Span(item.get("value", "")), Small(item.get("label", "")), cls="hero-stat") for item in (brand.get("hero_stats") or []) if isinstance(item, dict)], cls="d-flex flex-wrap gap-3 mt-4") if brand.get("hero_stats") else Div(),
        cls="hero-side-card border-0",
        body_cls="p-4 p-lg-5 d-none d-lg-block",
    ) if any(brand.get(key) for key in ("hero_badge", "hero_title", "hero_note", "hero_stats")) else _hero_visual(hero_slides)
    carousel_content = Carousel(
        *slides,
        carousel_id="sjHero",
        controls=True,
        indicators=True,
        interval=4200,
        ride="carousel",
        pause=False,
        wrap=True,
        fade=True,
        cls="hero-carousel",
    ) if slides else Div(role="img", aria_label="Hero photography is not configured", cls="hero-image-placeholder")
    return Div(
        Div(
            carousel_content,
            cls="hero-carousel-layer",
        ),
        Div(Div(cls="hero-overlay"), cls="hero-overlay-layer"),
        Div(
            Container(
                Row(
                    Col(
                        Div(
                            Badge(brand.get("hero_eyebrow") or "", variant="light", cls="hero-badge") if brand.get("hero_eyebrow") else Div(),
                            H1(business_name, cls="hero-title"),
                            P(tagline, cls="hero-copy"),
                            Div(
                                Button(
                                    _copy(brand, "hero_shop_button"),
                                    href="/shop", 
                                    cls="px-3 py-2",
                                    style="max-width: 80%;"
                                    ),
                                Button(
                                    _copy(brand, "hero_whatsapp_button"),
                                    href=whatsapp_url(
                                    f"Hello, I want to shop at {business_name}."
                                    ),
                                    target="_blank",
                                    rel="noreferrer",
                                    variant="light",
                                    cls="hero-outline-btn px-3 py-2",
                                    style="max-width: 80%;"
                                ),
                                cls="d-flex flex-column flex-md-row gap-3 mt-4 w-100 justify-content-center justify-content-lg-start",
                            ),
                            Div(*[Span(item.get("label", "")) for item in (brand.get("hero_chips") or []) if isinstance(item, dict) and item.get("label")], cls="hero-chip-row mt-4") if brand.get("hero_chips") else Div(),
                            cls="hero-copy-wrap justify-content-center justify-content-lg-start w-100 px-3",
                        ),
                        span=12,
                        lg=7,
                    ),
                    Col(highlight_card, span=12, lg=5, cls="mt-4 mt-lg-0 d-none d-lg-block"),
                    cls="align-items-center hero-content-row"
                ),
                cls="hero-content position-relative",
            ),
            cls="hero-content-layer",
        ),
        cls="hero-shell position-relative overflow-hidden",
    )


def _hero_visual(slides: list[Any]) -> Div:
    """Build the decorative hero-side composition from configured storefront imagery."""
    slide_images = [
        (slide.get("image_url") or slide.get("image", ""), slide.get("alt") or slide.get("description", ""))
        for slide in slides if isinstance(slide, dict) and (slide.get("image_url") or slide.get("image"))
    ]
    category_images = [
        (_product_value(category, "image_url", ""), _product_value(category, "label", "Interior styling"))
        for category in get_categories()
        if _product_value(category, "image_url", "")
    ]
    images = slide_images or category_images
    main = Img(src=images[0][0], alt=images[0][1], loading="lazy", cls="hero-visual-main-image") if images else Div()
    secondary = Img(src=images[1][0], alt=images[1][1], loading="lazy", cls="hero-visual-secondary-image") if len(images) > 1 else Div()
    return Div(
        Div(main, cls="hero-visual-main"),
        Div(secondary, cls="hero-visual-secondary") if len(images) > 1 else Div(),
        Div(Icon("stars", cls="me-2"), Span(images[0][1] if images else ""), cls="hero-visual-caption"),
        cls="hero-visual-panel",
        aria_label="Interior styling highlights",
    )


def category_card(category: Any) -> Card:
    """Featured category card used on the home page."""
    label = _product_value(category, "label", "")
    description = _product_value(category, "description", "")
    icon = _product_value(category, "icon", "grid")
    image = _product_value(category, "image_url", "")
    return Card(
        Badge(label, variant="light", cls="category-badge"),
        H3(label, cls="category-title"),
        P(description, cls="category-copy"),
        Div(Icon(icon), cls="category-icon"),
        img_top=image,
        cls="category-card border-0 h-100",
        body_cls="position-relative p-4",
    )


def featured_categories_section(categories: list[Any] | None = None) -> Div:
    """Home page category highlights."""
    categories = categories or []
    featured = categories[:5]
    brand = get_brand_config()
    return Div(
        Container(
            section_intro(brand.get("categories_eyebrow") or "", brand.get("categories_title") or "", brand.get("categories_copy") or "") if any(brand.get(key) for key in ("categories_eyebrow", "categories_title", "categories_copy")) else Div(),
            Row(
                *[
                    Col(category_card(category), lg=4, span=12, cls="mb-4")
                    for category in featured
                ],
                cls="g-4 mt-1", cols=1, cols_md=2, cols_lg=3
            ),
        ),
        cls="content-section",
    )


def product_card(product: Any) -> Card:
    """Product card for the shop grid with Quick View, high-contrast buttons, and mobile-friendly stacking."""
    name = _product_value(product, "name", "Product")
    slug = _product_value(product, "slug", name.lower().replace(" ", "-").replace("&", "and"))
    price = _product_value(product, "price", "")
    highlight = _product_value(product, "highlight", "")
    description = _product_value(product, "description", "")
    image = _product_value(product, "image_url", _product_value(product, "image", ""))
    category_slug = _product_value(product, "category_slug", _product_value(product, "category", ""))
    category_title = _product_value(product, "_category_label", "") or _category_label(category_slug)
    message = (
        f"Hello SJ Interiors, I want to order the {name} "
        f"({category_title}) priced at {price}."
    )

    clean_price_val = price.replace("NGN", "").replace(",", "").strip()

    return Card(
        Div(
            Badge(highlight, variant="light", cls="product-badge text-dark border") if highlight else None,
            Button(
                Icon("eye", cls="me-1"), "Quick View",
                type="button",
                cls="btn btn-sm btn-white border text-dark product-quickview-btn shadow-sm",
                hx_get=f"/shop/product-modal/{slug}",
                hx_target="#quickViewModalBody",
                hx_swap="innerHTML",
                data_bs_toggle="modal",
                data_bs_target="#quickViewModal",
            ),
            cls="d-flex justify-content-between align-items-start position-relative w-100",
        ),
        H3(name, cls="product-title fs-5 fw-bold text-dark mb-1"),
        P(category_title, cls="product-category small text-muted mb-2"),
        P(description, cls="product-copy small text-secondary line-clamp-2 mb-3"),
        Div(
            Div(Span(price, cls="product-price fs-5 fw-bold text-dark"), cls="mb-2 mb-sm-0"),
            Div(
                Button(
                    Icon("bag-plus", cls="me-1"), "Add",
                    type="button",
                    cls="btn btn-outline-dark btn-sm flex-fill d-flex align-items-center justify-content-center",
                    title="Add to WhatsApp Quote Bag",
                    onclick=f"""
                        window.addToQuoteBag({{
                            id: '{slug}',
                            name: '{name.replace("'", "")}',
                            price: '{price}',
                            priceNum: {clean_price_val or 0},
                            image: '{image}',
                            category: '{category_slug}'
                        }});
                    """,
                ),
                A(
                    Icon("whatsapp", cls="me-1"), "Order",
                    href=whatsapp_url(message),
                    target="_blank",
                    rel="noreferrer",
                    cls="btn btn-success btn-sm flex-fill d-flex align-items-center justify-content-center fw-semibold text-white",
                    title="Direct WhatsApp Order",
                ),
                cls="d-flex gap-2 w-100 w-sm-auto",
            ),
            cls="d-flex flex-column flex-sm-row align-items-sm-center justify-content-between gap-2 mt-auto pt-3 border-top",
        ),
        img_top=image,
        cls="product-card border-0 shadow-sm h-100 bg-white",
        body_cls="p-3 p-md-4 d-flex flex-column",
    )


def product_grid(products: list[Any], categories: list[Any] | None = None, unavailable: bool = False) -> Div:
    """Responsive product grid."""
    if unavailable:
        return Div(Card(Div(Icon("cloud-slash", style="font-size: 2.5rem;", cls="text-warning mb-3"),
                            H4("Catalog temporarily unavailable", cls="mb-2"),
                            P("We could not load the current catalog. Please try again shortly or contact the store.", cls="text-muted"),
                            A("Contact the Store", href="/contact", cls="btn btn-primary btn-sm mt-2"),
                            cls="p-5 text-center"), cls="border-0 shadow-sm"), cls="my-4")
    if not products:
        return Div(
            Card(
                Div(
                    Icon("search", style="font-size: 2.5rem;", cls="text-muted mb-3"),
                    H4("No products found", cls="mb-2"),
                    P("Try adjusting your search terms or category filter.", cls="text-muted"),
                    A("View All Products", href="/shop", cls="btn btn-primary btn-sm mt-2"),
                    cls="p-5 text-center",
                ),
                cls="border-0 shadow-sm",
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
            *[Col(product_card(product), lg=4, span=12, cls="mb-4") for product in prepared],
            cls="g-4", cols=1, cols_md=2, cols_lg=3
        ),
        cls="product-grid px-3",
    )


def shop_search_and_sort_bar(active_category: str = "all", active_sort: str = "featured", query: str = "", categories: list[Any] | None = None) -> Div:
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
                    Span(Icon("search"), cls="input-group-text bg-white border-end-0 text-muted"),
                    Input(
                        type="search",
                        name="q",
                        value=query,
                        placeholder="Search bedsheets, blackout curtains, velvet pillows, blinds...",
                        cls="form-control border-start-0 ps-0",
                        hx_get="/shop/results",
                        hx_trigger="keyup changed delay:350ms, search",
                        hx_target="#product-results-container",
                        hx_include="closest form",
                    ),
                    cls="input-group",
                ),
                lg=7, span=12, cls="mb-2 mb-lg-0",
            ),
            Col(
                Div(
                    Input(type="hidden", name="category", value=active_category),
                    Select(
                        Option("Featured Collection", value="featured", selected=active_sort == "featured"),
                        Option("Price: Low to High", value="price_asc", selected=active_sort == "price_asc"),
                        Option("Price: High to Low", value="price_desc", selected=active_sort == "price_desc"),
                        Option("Name: A to Z", value="name_asc", selected=active_sort == "name_asc"),
                        name="sort",
                        cls="form-select",
                        hx_get="/shop/results",
                        hx_target="#product-results-container",
                        hx_include="closest form",
                    ),
                    cls="d-flex align-items-center gap-2",
                ),
                lg=5, span=12,
            ),
            cls="g-2 align-items-center",
        ),
        method="get",
        action="/shop",
        cls="shop-controls-form mb-4 p-3 bg-light rounded-3 border",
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
                "Featured Collections",
                "Crafted for comfort, styled for everyday elegance.",
                "Explore our curated selection of bespoke curtains, luxury bedding, and statement interior essentials.",
                align="start",
            ),
            product_grid(preview_products),
            Div(
                Button("Browse Full Shop", href="/shop", cls="px-4"),
                cls="text-center mt-3",
            ),
        ),
        cls="content-section content-section-soft",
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
        value_cards.append(Card(H3(title, cls="value-title"), P(copy, cls="value-copy"), cls="value-card border-0 mb-3", body_cls="p-4"))
    photos = []
    for index, item in enumerate(items[:2]):
        image = item.get("image_url") or item.get("image") or ""
        if image:
            photos.append(Img(src=image, alt=item.get("alt", ""), cls="lookbook-image lookbook-main" if index == 0 else "lookbook-image lookbook-float", loading="lazy"))
    return Div(Container(Row(
        Col(section_intro(_copy(brand, "home_values_eyebrow"), brand.get("about_subtitle") or "", brand.get("short_intro") or "", align="start"),
            Div(*value_cards, cls="mt-4"), lg=5, span=12),
        Col(Div(*photos, cls="lookbook-stack") if photos else Div(), span=12, cls="mt-4 mt-lg-0"),
        cls="align-items-center g-4", cols=1, cols_md=2)), cls="content-section")


def wholesale_cta_section(brand: dict[str, Any] | None = None) -> Div:
    """Contact CTA using configured public benefits."""
    brand = brand or get_brand_config()
    benefits = brand.get("wholesale_benefits") or []
    phone = get_whatsapp_number()
    if not benefits and not phone:
        return Div()
    return Div(Container(Row(
        Col(Badge(_copy(brand, "wholesale_eyebrow"), variant="light", cls="section-eyebrow mb-2"),
            H2(_copy(brand, "wholesale_title"), cls="cta-title"),
            P(_copy(brand, "wholesale_copy"), cls="cta-copy"),
            Button(_copy(brand, "wholesale_button"),
                   href=whatsapp_url("Hello, I would like to ask about an order.") if phone else "/contact",
                   target="_blank" if phone else None, rel="noreferrer" if phone else None, cls="px-4"),
            lg=6, span=12),
        Col(Div(*[Div(Icon("check2-circle", cls="me-2"), Span(item), cls="cta-list-item") for item in benefits], cls="cta-list"), lg=6, span=12),
        cls="align-items-center g-4", cols=1, cols_md=2)), cls="content-section content-section-cta")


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
        cards.append(Col(Card(Div(*[Icon("star-fill", cls="text-warning me-1") for _ in range(max(0, min(rating, 5)))], cls="d-flex mb-2"),
            P(f'"{text}"', cls="fst-italic text-secondary mb-3 flex-grow-1"),
            Div(P(item.get("name") or "Client", cls="fw-bold mb-0 text-dark"), Small(role, cls="text-muted"), cls="pt-3 border-top mt-auto"),
            cls="h-100 border-0 shadow-sm p-3", body_cls="d-flex flex-column h-100 p-2"), lg=4, span=12, cls="mb-3"))
    brand = brand or get_brand_config()
    return Div(Container(section_intro(_copy(brand, "home_testimonials_eyebrow"), _copy(brand, "home_testimonials_title"), _copy(brand, "home_testimonials_copy"), align="center"), Row(*cards, cls="g-4 mt-2")), cls="content-section bg-light py-5")


def before_after_section(transformations: list[dict] | None = None, brand: dict[str, Any] | None = None) -> Div:
    """Show only owner-provided portfolio stories."""
    items = transformations or []
    if not items:
        return Div()
    cards = []
    for item in items:
        image = item.get("image_url") or item.get("image") or ""
        cards.append(Col(Card(Img(src=image, alt=item.get("title", ""), cls="card-img-top object-fit-cover", style="height: 18rem;") if image else Div(),
            Div(Badge(item.get("tag") or item.get("category") or "Project", variant="warning", cls="mb-2"), H3(item.get("title", ""), cls="h4 fw-bold mb-3"),
                P(item.get("before") or item.get("before_desc") or "", cls="small text-muted"), P(item.get("after") or item.get("after_desc") or "", cls="small text-dark fw-semibold"), cls="p-3"),
            cls="h-100 border-0 shadow-sm", body_cls="p-0"), lg=6, span=12, cls="mb-3"))
    brand = brand or get_brand_config()
    return Div(Container(section_intro(_copy(brand, "home_portfolio_eyebrow"), _copy(brand, "home_portfolio_title"), _copy(brand, "home_portfolio_copy"), align="center"), Row(*cards, cls="g-4 mt-2")), cls="content-section bg-light py-5")


def floating_quote_bag_button() -> Div:
    """Floating cart bag trigger with dynamic badge count."""
    return Div(
        Button(
            Icon("bag-check", style="font-size: 1.4rem;"),
            Span("0", id="cart-item-count", cls="position-absolute top-0 start-100 translate-middle badge rounded-pill bg-warning text-dark border"),
            type="button",
            cls="btn btn-dark shadow-lg rounded-circle position-relative p-3",
            style="width: 3.5rem; height: 3.5rem; display: flex; align-items: center; justify-content: center;",
            data_bs_toggle="offcanvas",
            data_bs_target="#quoteBagOffcanvas",
            aria_controls="quoteBagOffcanvas",
            aria_label="Open WhatsApp Quote Bag",
            title="View Quote Bag",
        ),
        cls="floating-quote-bag-wrap position-fixed",
        style="bottom: 5.5rem; right: 1.5rem; z-index: 1040;",
    )


def quote_bag_drawer() -> Div:
    """Offcanvas / Drawer displaying items in the multi-item WhatsApp quote bag."""
    return Div(
        Div(
            Div(
                H5("Your WhatsApp Quote Bag", cls="offcanvas-title fw-bold mb-0"),
                Button(type="button", cls="btn-close text-reset", data_bs_dismiss="offcanvas", aria_label="Close"),
                cls="offcanvas-header border-bottom bg-light",
            ),
            Div(
                Div(
                    P("Your bag is currently empty.", cls="text-muted text-center py-5"),
                    id="quote-bag-items-list",
                    cls="quote-bag-body flex-grow-1 overflow-auto p-3",
                ),
                Div(
                    Div(
                        Span("Estimated Total:", cls="fw-bold"),
                        Span("NGN 0", id="quote-bag-subtotal", cls="fw-bold h5 mb-0 text-primary"),
                        cls="d-flex justify-content-between align-items-center mb-3 pb-2 border-bottom",
                    ),
                    Div(
                        Input(type="text", id="bag-customer-name", placeholder="Your Full Name (optional)", cls="form-control form-control-sm mb-2"),
                        Input(type="tel", id="bag-customer-phone", placeholder="Your Phone / Delivery City", cls="form-control form-control-sm mb-3"),
                        Button(
                            Icon("whatsapp", cls="me-2"), "Send Order to WhatsApp",
                            type="button",
                            cls="btn btn-success w-100 py-2 fw-bold shadow-sm",
                            onclick="window.dispatchQuoteBagToWhatsApp();",
                        ),
                        Button(
                            "Clear Bag",
                            type="button",
                            cls="btn btn-link btn-sm text-muted w-100 mt-1",
                            onclick="window.clearQuoteBag();",
                        ),
                        cls="quote-bag-checkout-box",
                    ),
                    cls="p-3 bg-light border-top mt-auto",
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
                    Span("Product Overview", cls="modal-title h5 fw-bold"),
                    Button(type="button", cls="btn-close", data_bs_dismiss="modal", aria_label="Close"),
                    cls="modal-header border-bottom",
                ),
                Div(
                    Div("Loading product details...", cls="text-center py-5 text-muted"),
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
        return Div("Product not found.", cls="text-muted p-4 text-center")

    name = _product_value(product, "name", "Product")
    slug = _product_value(product, "slug", name.lower().replace(" ", "-"))
    price = _product_value(product, "price", "")
    description = _product_value(product, "description", "")
    image = _product_value(product, "image_url", _product_value(product, "image", ""))
    images = _product_value(product, "images", []) or []
    category_slug = _product_value(product, "category_slug", _product_value(product, "category", ""))
    highlight = _product_value(product, "highlight", "")
    stock_status = _product_value(product, "stock_status", "in_stock")

    clean_price_val = price.replace("NGN", "").replace(",", "").strip()
    direct_msg = f"Hello SJ Interiors, I want to order {name} ({price})."

    # Gallery thumbnails if extra images exist
    extra_thumbs = []
    if images and isinstance(images, list):
        for img_url in images[:4]:
            extra_thumbs.append(
                Img(src=img_url, cls="rounded border me-2", style="width: 4rem; height: 4rem; object-fit: cover; cursor: pointer;",
                    onclick=f"document.getElementById('quickViewMainImg').src = '{img_url}';")
            )

    return Row(
        Col(
            Div(
                Img(src=image, id="quickViewMainImg", alt=name, cls="w-100 rounded-3 object-fit-cover shadow-sm", style="max-height: 22rem;"),
                Div(*extra_thumbs, cls="d-flex mt-2 overflow-auto") if extra_thumbs else None,
                cls="mb-3 mb-md-0",
            ),
            md=6, span=12,
        ),
        Col(
            Div(
                Div(
                    Badge(_category_label(category_slug, get_categories()), variant="light", cls="me-2"),
                    Badge(highlight, variant="warning") if highlight else None,
                    Badge(stock_status.replace("_", " ").title(), variant="success" if stock_status == "in_stock" else "secondary", cls="ms-auto"),
                    cls="d-flex align-items-center mb-2",
                ),
                H2(name, cls="h3 fw-bold mb-2"),
                P(price, cls="h4 text-primary fw-bold mb-3"),
                P(description, cls="text-secondary mb-4"),
                Div(
                    Button(
                        Icon("bag-plus", cls="me-2"), "Add to WhatsApp Bag",
                        type="button",
                        cls="btn btn-outline-primary w-100 mb-2 py-2 fw-semibold",
                        onclick=f"""
                            window.addToQuoteBag({{
                                id: '{slug}',
                                name: '{name.replace("'", "")}',
                                price: '{price}',
                                priceNum: {clean_price_val or 0},
                                image: '{image}',
                                category: '{category_slug}'
                            }});
                            const modal = bootstrap.Modal.getInstance(document.getElementById('quickViewModal'));
                            if (modal) modal.hide();
                        """,
                    ),
                    A(
                        Icon("whatsapp", cls="me-2"), "Direct 1-Click Order",
                        href=whatsapp_url(direct_msg),
                        target="_blank", rel="noreferrer",
                        cls="btn btn-success w-100 py-2 fw-bold",
                    ),
                    cls="pt-3 border-top",
                ),
                cls="d-flex flex-column h-100 justify-content-between",
            ),
            md=6, span=12,
        ),
        cls="g-4 align-items-center",
    )


def page_intro_banner(eyebrow: str, title: str, copy: str) -> Div:
    """Header band for interior pages."""
    return Div(
        Container(
            Badge(eyebrow, variant="light", cls="section-eyebrow mb-2"),
            H1(title, cls="interior-title"),
            P(copy, cls="interior-copy"),
        ),
        cls="interior-hero",
    )


def page_shell(page_title: str, current_path: str, *sections: Any) -> tuple[Any, ...]:
    """Compose a complete page with shared shell pieces."""
    try:
        initial_content_version = get_public_content_version()
    except Exception:
        initial_content_version = ""
    return (
        Title(f"{page_title} | {get_brand_config().get('business_name') or 'Store'}"),
        skip_to_content_link(),
        Div(
            site_nav(current_path),
            Main(*sections, id="main-content", cls="site-main"),
            site_footer(),
            floating_whatsapp_button(),
            floating_quote_bag_button(),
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

                // Theme Toggle
                function toggleTheme() {{
                    const html = document.documentElement;
                    const current = html.getAttribute('data-bs-theme');
                    const next = current === 'dark' ? 'light' : 'dark';
                    html.setAttribute('data-bs-theme', next);
                    localStorage.setItem('sj-theme', next);
                }}
                (function() {{
                    const saved = localStorage.getItem('sj-theme');
                    if (saved) document.documentElement.setAttribute('data-bs-theme', saved);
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
                    toast.className = 'position-fixed bottom-0 start-50 translate-middle-x mb-4 p-3 bg-dark text-white rounded-pill shadow-lg';
                    toast.style.zIndex = '2000';
                    toast.innerHTML = '<i class="bi bi-bag-check-fill text-warning me-2"></i>Added <strong>' + item.name + '</strong> to WhatsApp Bag!';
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
                        list.innerHTML = '<div class="text-center py-5 text-muted"><p class="mb-0">Your quote bag is empty.</p><small>Browse products and click "Add" to build your order.</small></div>';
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
                                    <button class="btn btn-sm btn-outline-secondary px-2 py-0" onclick="window.updateBagQty('${{item.id}}', -1)">-</button>
                                    <span class="fw-bold px-1 small">${{qty}}</span>
                                    <button class="btn btn-sm btn-outline-secondary px-2 py-0" onclick="window.updateBagQty('${{item.id}}', 1)">+</button>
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

                    let msg = `Hello SJ Interiors, my name is ${{name}}.\n`;
                    if (phone) msg += `Contact / City: ${{phone}}\n`;
                    msg += `\nI would like to place an order / quote for the following items:\n\n`;

                    let subtotal = 0;
                    bag.forEach((it, idx) => {{
                        const q = it.qty || 1;
                        const p = parseFloat(it.priceNum) || 0;
                        subtotal += (p * q);
                        msg += `${{idx + 1}}. ${{it.name}} (Qty: ${{q}}) — ${{it.price}}\n`;
                    }});

                    msg += `\nEstimated Total: NGN ${{subtotal.toLocaleString()}}\n`;
                    msg += `\nPlease confirm availability and delivery timeframe. Thank you!`;

                    const waUrl = 'https://wa.me/' + WA_NUM + '?text=' + encodeURIComponent(msg);
                    window.open(waUrl, '_blank');
                }};

                // Initialize on DOM load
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
        summary = _product_value(service, "summary", "")
        image = _product_value(service, "image_url", "")
        items = _product_value(service, "items", []) or []
        inclusions = [Div(Icon("check-circle-fill", cls="text-primary me-2 flex-shrink-0 small"), Div(P(item.get("name", ""), cls="fw-semibold mb-0 small text-dark"), Small(item.get("desc", ""), cls="text-muted")), cls="d-flex align-items-start py-1 border-bottom border-light") for item in items[:5] if isinstance(item, dict)]
        cards.append(Col(Card(Img(src=image, alt=title, cls="card-img-top object-fit-cover", style="height: 14rem;") if image else Div(),
            Div(Badge(f"Service {index:02d}", variant="light", cls="text-dark border me-2"), H3(title, cls="h5 fw-bold text-dark mb-2"), P(summary, cls="small text-secondary mb-3"),
                Div(P("Included", cls="fw-bold small text-dark mb-2"), Div(*inclusions, cls="mb-3"), cls="bg-light p-3 rounded-3 mb-3") if inclusions else Div(),
                A(Icon("whatsapp", cls="me-1"), "Request a Quote", href=whatsapp_url(f"Hello, I would like a quotation for {title}."), target="_blank", rel="noreferrer", cls="btn btn-success btn-sm w-100 fw-semibold text-white py-2"), cls="p-4 d-flex flex-column h-100"),
            cls="border-0 shadow-sm h-100 bg-white", body_cls="p-0 d-flex flex-column h-100"), lg=4, md=6, span=12, cls="mb-4"))
    return Div(Row(*cards, cls="g-4", cols=1, cols_md=2, cols_lg=3), cls="services-grid")


def service_inquiry_form() -> Form:
    """Interactive multi-category service planner & quote builder form."""
    categories = get_services()

    category_boxes = []
    for cat in categories:
        category_boxes.append(
            Div(
                Div(
                    Input(
                        type="checkbox",
                        name="selected_services",
                        value=cat.get("slug", ""),
                        cls="form-check-input me-2",
                        id=f"cat-chk-{cat.get('slug', '')}",
                    ),
                    Label(
                        Div(
                            P(cat.get("title", ""), cls="fw-bold text-dark mb-0 small"),
                            Small(cat.get("summary", ""), cls="text-muted"),
                        ),
                        fr=f"cat-chk-{cat.get('slug', '')}",
                        cls="form-check-label w-100",
                    ),
                    cls="form-check d-flex align-items-start p-3 border rounded-3 bg-white mb-2 shadow-xs",
                ),
                cls="col-md-6 mb-2",
            )
        )

    return Form(
        Div(
            H4("1. Select Service Categories Needed", cls="h5 fw-bold text-primary mb-2"),
            P("Tick all the areas that apply to your apartment, home, or commercial project:", cls="small text-muted mb-3"),
            Row(*category_boxes, cls="g-2 mb-4"),
            cls="mb-3",
        ),
        Hr(cls="my-4"),
        Div(
            H4("2. Project Scope & Room Details", cls="h5 fw-bold text-primary mb-2"),
            Row(
                Div(
                    Label("Apartment / Project Type", fr="inquiry-app-type", cls="form-label small fw-semibold"),
                    Select(
                        Option("Full Duplex / Mansion", value="duplex"),
                        Option("3-4 Bedroom Flat", value="3_4_bed"),
                        Option("1-2 Bedroom Apartment", value="1_2_bed"),
                        Option("Shortlet / Airbnb Apartment", value="shortlet"),
                        Option("Hotel / Commercial Suite", value="hotel"),
                        Option("Single Room Refresh", value="single_room"),
                        name="property_type", id="inquiry-app-type", cls="form-select form-select-sm",
                    ),
                    cls="col-md-6 mb-3",
                ),
                Div(
                    Label("Estimated Window Count", fr="inquiry-windows", cls="form-label small fw-semibold"),
                    Input(type="number", name="window_count", id="inquiry-windows", min="1", max="50",
                          placeholder="e.g. 5 windows", cls="form-control form-control-sm"),
                    cls="col-md-6 mb-3",
                ),
            ),
            Div(
                Label("Project Description & Specific Requirements", fr="inquiry-message", cls="form-label small fw-semibold"),
                Textarea(
                    name="message", id="inquiry-message", rows="3", cls="form-control form-control-sm",
                    placeholder="Provide details (e.g. Living room French pleat blackout curtains, 2 king beds, full kitchenware setup for shortlet, Ilorin delivery...)"
                ),
                cls="mb-3",
            ),
            cls="mb-3",
        ),
        Hr(cls="my-4"),
        Div(
            H4("3. Your Contact Details", cls="h5 fw-bold text-primary mb-2"),
            Row(
                Div(
                    Label("Full Name", fr="inquiry-name", cls="form-label small fw-semibold"),
                    Input(type="text", name="customer_name", id="inquiry-name", required=True,
                          cls="form-control form-control-sm", placeholder="e.g. Adebayo Olamide"),
                    cls="col-md-6 mb-3",
                ),
                Div(
                    Label("Phone Number (WhatsApp Active)", fr="inquiry-phone", cls="form-label small fw-semibold"),
                    Input(type="tel", name="phone", id="inquiry-phone", required=True,
                          cls="form-control form-control-sm", placeholder="e.g. 08026022672"),
                    cls="col-md-6 mb-3",
                ),
            ),
            Row(
                Div(
                    Label("Email Address (Optional)", fr="inquiry-email", cls="form-label small fw-semibold"),
                    Input(type="email", name="email", id="inquiry-email",
                          cls="form-control form-control-sm", placeholder="e.g. you@example.com"),
                    cls="col-md-6 mb-3",
                ),
                Div(
                    Label("Delivery City / State", fr="inquiry-city", cls="form-label small fw-semibold"),
                    Input(type="text", name="city", id="inquiry-city",
                          cls="form-control form-control-sm", placeholder="e.g. Ilorin, Kwara State"),
                    cls="col-md-6 mb-3",
                ),
            ),
            cls="mb-3",
        ),
        Div(
            Button(
                Icon("send-check", cls="me-2"), "Submit Service Request & Generate Lead",
                type="submit",
                cls="btn btn-primary w-100 py-3 fw-bold shadow-sm",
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
        cls="service-inquiry-form p-4 bg-light rounded-4 border",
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
                        Card(
                            Div(Span(step["number"], cls="step-number"), cls="step-badge"),
                            H4(step["title"], cls="step-title"),
                            P(step["description"], cls="step-description"),
                            cls="step-card border-0 text-center h-100",
                            body_cls="p-4",
                        ),
                        lg=3,
                        md=6,
                        span=12,
                        cls="mb-4",
                    )
                    for step in steps
                ],
                cls="g-4",
                cols=1,
                cols_md=2,
                cols_lg=4,
            ),
        ),
        cls="content-section content-section-soft",
    )


def empty_state(title: str, message: str, action_label: str = "", action_href: str = "") -> Div:
    """Reusable empty state component."""
    elements = [
        H3(title, cls="empty-state-title"),
        P(message, cls="empty-state-message"),
    ]
    if action_label and action_href:
        elements.append(Button(action_label, href=action_href, cls="btn btn-primary mt-3"))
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


def contact_form() -> Div:
    """HTMX-powered contact form."""
    return Form(
        Div(
            Label("Your Name", fr="contact-name", cls="form-label"),
            Input(type="text", name="name", id="contact-name", required=True,
                  cls="form-control", placeholder="e.g. Adebayo Olamide"),
            cls="mb-3",
        ),
        Div(
            Label("Phone Number", fr="contact-phone", cls="form-label"),
            Input(type="tel", name="phone", id="contact-phone", required=True,
                  cls="form-control", placeholder="e.g. 08026022672"),
            cls="mb-3",
        ),
        Div(
            Label("Email", fr="contact-email", cls="form-label"),
            Input(type="email", name="email", id="contact-email", required=True,
                  cls="form-control", placeholder="e.g. you@example.com"),
            cls="mb-3",
        ),
        Div(
            Label("Message", fr="contact-message", cls="form-label"),
            Textarea(name="message", id="contact-message", rows="4", required=True,
                     cls="form-control", placeholder="How can we help you?"),
            cls="mb-3",
        ),
        Button(
            "Send Message",
            type="submit",
            cls="btn btn-primary px-4",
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


def order_lookup_form() -> Div:
    """Order lookup form for the order-lookup page."""
    return Form(
        Div(
            Label("Order Number", fr="order-number", cls="form-label"),
            Input(
                type="text",
                name="order_number",
                id="order-number",
                required=True,
                cls="form-control",
                placeholder="e.g. SJ-2026-12345678",
            ),
            Small("Format: SJ-YYYY-XXXXXXXX", cls="form-text text-muted"),
            cls="mb-3",
        ),
        Div(
            Label("Phone number used for the order", fr="order-phone", cls="form-label"),
            Input(type="tel", name="phone", id="order-phone", required=True, cls="form-control", autocomplete="tel"),
            cls="mb-3",
        ),
        Button(
            "Track My Order",
            type="submit",
            cls="btn btn-primary px-4",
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
            Card(
                Div(
                    Icon("exclamation-circle", style="font-size: 2.5rem;", cls="text-warning mb-3"),
                    H4("Order Not Found", cls="mb-2"),
                    P(f"We could not locate an order matching '{searched_num}'. Please check the order number or contact our WhatsApp support team.", cls="text-muted small"),
                    A(
                        Icon("whatsapp", cls="me-2"), "Ask Support on WhatsApp",
                        href=whatsapp_url(f"Hello SJ Interiors, I'm checking on my order with reference '{searched_num}'."),
                        target="_blank", rel="noreferrer",
                        cls="btn btn-outline-success btn-sm mt-2",
                    ),
                    cls="p-4 text-center",
                ),
                cls="border-0 shadow-sm bg-light",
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
                Span(step.title(), cls=f"small mt-1 {'fw-bold text-success' if is_current else 'text-muted'}"),
                cls="d-flex flex-column align-items-center flex-grow-1",
            )
        )

    return Div(
        Card(
            Div(
                Div(
                    H3(f"Order {order_num}", cls="h5 fw-bold mb-0 text-primary"),
                    Badge(status.title(), variant={"processing": "warning", "shipped": "info", "delivered": "success", "cancelled": "danger"}.get(status, "secondary")),
                    cls="d-flex justify-content-between align-items-center mb-3",
                ),
                # Timeline
                Div(
                    *timeline_nodes,
                    cls="d-flex justify-content-between align-items-center my-4 py-2 border-top border-bottom bg-light rounded",
                ),
                Div(
                    A(
                        Icon("whatsapp", cls="me-1"), "Inquire on WhatsApp",
                        href=whatsapp_url(f"Hello SJ Interiors, I'm inquiring about the delivery timeline for Order {order_num}."),
                        target="_blank", rel="noreferrer",
                        cls="btn btn-outline-success btn-sm w-100",
                    ),
                    cls="mt-3",
                ),
                cls="p-4",
            ),
            cls="border-0 shadow-sm",
        )
    )

