"""Data access helpers for the SJ Interiors website."""

from __future__ import annotations

import logging
import hashlib
import json
from dataclasses import dataclass
from functools import lru_cache
from typing import Any, Generic, TypeVar

try:
    from .supabase_client import get_public_client, get_service_client, has_service_key
except ImportError:
    from supabase_client import get_public_client, get_service_client, has_service_key

try:
    from cachetools import TTLCache, cached
    _brand_config_cache = TTLCache(maxsize=1, ttl=5)
except ImportError:
    def cached(cache):
        def decorator(fn):
            return fn
        return decorator
    _brand_config_cache = {}

logger = logging.getLogger(__name__)
T = TypeVar("T")


@dataclass(frozen=True)
class DataResult(Generic[T]):
    """Data plus an explicit status so errors never masquerade as empty content."""

    data: T
    ok: bool
    error: str = ""


def _value(item: Any, key: str, fallback: Any = None) -> Any:
    if isinstance(item, dict):
        return item.get(key, fallback)
    return getattr(item, key, fallback)


def _normalize_rows(rows: list[Any]) -> list[dict[str, Any]]:
    if rows is None:
        return []
    return [row if isinstance(row, dict) else dict(row) for row in rows]


def _value_list(value: Any) -> list[Any]:
    """Normalize editable JSON content into a list without inventing defaults."""
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        return [value]
    return []


def _fetch_table_result(table: str, transform: Any | None = None) -> DataResult[list[Any]]:
    public_client = get_public_client()
    if not public_client:
        return DataResult([], False, "Public database access is not configured.")

    try:
        result = public_client.table(table).select("*").execute()
    except Exception as exc:
        logger.warning("Supabase table fetch failed for %s: %s", table, exc)
        return DataResult([], False, f"Could not load {table}.")

    if getattr(result, "error", None):
        logger.warning("Supabase table fetch error for %s: %s", table, result.error)
        return DataResult([], False, f"Could not load {table}.")

    data = _normalize_rows(getattr(result, "data", []))
    if transform:
        data = [transform(item) for item in data]
    return DataResult(data, True)


def _fetch_table(table: str, transform: Any | None = None) -> list[Any]:
    return _fetch_table_result(table, transform).data


@cached(cache=_brand_config_cache)
def get_brand_config_result() -> DataResult[dict[str, Any]]:
    rows = _fetch_table_result("brand_config")
    if not rows.ok:
        return DataResult({}, False, rows.error)
    config = {row["key"]: row.get("value") for row in rows.data if row.get("key")}
    return DataResult(config, True)


def get_brand_config() -> dict[str, Any]:
    return get_brand_config_result().data


def get_categories_result() -> DataResult[list[dict[str, Any]]]:
    result = _fetch_table_result("categories")
    data = [row for row in result.data if row.get("is_active") is True]
    data.sort(key=lambda row: (row.get("sort_order") or 0, row.get("label") or ""))
    return DataResult(data, result.ok, result.error)


def get_products_result(
    category_slug: str | None = None,
    featured_only: bool = False,
) -> DataResult[list[dict[str, Any]]]:
    result = _fetch_table_result("products")
    data = [row for row in result.data if row.get("is_active") is True]
    if category_slug and category_slug != "all":
        data = [row for row in data if row.get("category_slug") == category_slug]
    if featured_only:
        data = [row for row in data if row.get("is_featured") is True]
    data.sort(key=lambda row: (row.get("sort_order") or 0, row.get("name") or ""))
    return DataResult(data, result.ok, result.error)


def get_services_result() -> DataResult[list[dict[str, Any]]]:
    result = _fetch_table_result("services")
    data = [row for row in result.data if row.get("is_active") is True]
    data.sort(key=lambda row: (row.get("sort_order") or 0, row.get("title") or ""))
    return DataResult(data, result.ok, result.error)


def get_testimonials() -> list[dict[str, Any]]:
    """Return curated testimonials plus customer reviews approved in the admin."""
    result = get_brand_config_result()
    curated = _value_list(result.data.get("testimonials")) if result.ok else []
    approved: list[dict[str, Any]] = []
    if has_service_key():
        client = get_service_client()
        if client:
            try:
                rows = client.table("client_feedback").select(
                    "customer_name,location_tag,project_category,message,rating"
                ).eq("kind", "review").eq("is_published", True).order(
                    "created_at", desc=True
                ).limit(20).execute()
                approved = [{
                    "name": row.get("customer_name") or "Valued Client",
                    "role": " · ".join(value for value in (
                        row.get("location_tag"), row.get("project_category")
                    ) if value),
                    "text": row.get("message", ""),
                    "rating": row.get("rating", 5),
                } for row in (getattr(rows, "data", []) or [])]
            except Exception as exc:
                logger.warning("Approved customer reviews could not be loaded: %s", exc)

    existing_text = {
        str(item.get("text") or item.get("message") or "").strip().casefold()
        for item in curated if isinstance(item, dict)
    }
    approved = [item for item in approved if item["text"].strip().casefold() not in existing_text]
    return approved + curated


def insert_client_feedback(data: dict[str, Any]) -> dict[str, Any]:
    """Record customer review or service complaint from public storefront."""
    import uuid, time
    fb_id = f"fb-{uuid.uuid4()}"
    now_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    kind = str(data.get("kind") or "review").lower()
    is_rev = kind == "review"

    entry = {
        "id": fb_id,
        "created_at": now_iso,
        "kind": kind,
        "customer_name": str(data.get("customer_name") or "Valued Client").strip(),
        "customer_phone": str(data.get("customer_phone") or "").strip(),
        "customer_email": str(data.get("customer_email") or "").strip(),
        "rating": int(data.get("rating") or 5) if is_rev else 0,
        "project_category": str(data.get("project_category") or "General Interior Furnishing").strip(),
        "location_tag": str(data.get("location_tag") or "Ilorin, Kwara State").strip(),
        "message": str(data.get("message") or "").strip(),
        "order_ref": str(data.get("order_ref") or "").strip(),
        "complaint_type": str(data.get("complaint_type") or ("Review" if is_rev else "General Inquiry")).strip(),
        "urgency": str(data.get("urgency") or "normal").strip(),
        "status": "pending" if is_rev else "open",
        "is_published": False,
        "assigned_to": "",
        "resolution_notes": "",
        "resolved_at": None,
    }

    if not has_service_key():
        raise RuntimeError("Feedback storage is not configured.")
    client = get_service_client()
    if not client:
        raise RuntimeError("Feedback storage is unavailable.")
    try:
        result = client.table("client_feedback").insert(entry).execute()
        rows = getattr(result, "data", [])
        if not rows:
            raise RuntimeError("Feedback was not saved.")
        return rows[0]
    except Exception as exc:
        logger.warning("Failed to save client feedback: %s", exc)
        raise RuntimeError("Feedback could not be saved. Please try again later.") from exc


def get_transformations() -> list[dict[str, Any]]:
    result = get_brand_config_result()
    return _value_list(result.data.get("transformations")) if result.ok else []


def get_lookbook_items() -> list[dict[str, Any]]:
    result = get_brand_config_result()
    return _value_list(result.data.get("lookbook_items")) if result.ok else []


def get_whatsapp_number() -> str:
    value = str(get_brand_config().get("whatsapp_number") or "")
    return "".join(character for character in value if character.isdigit())


def get_categories() -> list[dict[str, Any]]:
    return get_categories_result().data


def get_products(category_slug: str | None = None, featured_only: bool = False) -> list[dict[str, Any]]:
    return get_products_result(category_slug, featured_only).data


def get_featured_products(limit: int = 6) -> list[dict[str, Any]]:
    return get_products_result(featured_only=True).data[:limit]


def get_services() -> list[dict[str, Any]]:
    return get_services_result().data


def get_category_label(category_slug: str, categories: list[Any] | None = None) -> str:
    categories = categories if categories is not None else get_categories()
    for category in categories:
        label = _value(category, "label")
        slug = _value(category, "slug")
        if slug == category_slug:
            return label
    return "All Collections"


def get_category_slugs() -> list[str]:
    return [_value(category, "slug") for category in get_categories() if _value(category, "slug")]


def get_service_by_slug(slug: str) -> dict[str, Any] | None:
    """Return a single service by its slug."""
    services = get_services()
    for svc in services:
        if _value(svc, "slug") == slug:
            return svc
    return None


def get_product_by_slug(slug: str) -> Any | None:
    """Return a single product by its slug."""
    products = get_products()
    for prod in products:
        if _value(prod, "slug") == slug:
            return prod
    return None


def insert_inquiry(
    customer_name: str,
    phone: str,
    email: str,
    message: str,
    source: str = "contact_form",
    product_id: str | None = None,
    selected_services: list[str] | None = None,
    service_inquiry: bool = False,
) -> dict[str, Any] | None:
    """Insert a customer inquiry into Supabase. Returns the inserted row or None."""
    from supabase_client import get_service_client, has_service_key

    if not has_service_key():
        logger.warning("No service key configured — inquiry not persisted")
        return None

    client = get_service_client()
    if not client:
        return None

    data = {
        "customer_name": customer_name,
        "phone": phone,
        "email": email,
        "message": message,
        "source": source,
        "status": "new",
        "service_inquiry": service_inquiry,
    }
    if product_id:
        data["product_id"] = product_id
    if selected_services:
        data["selected_services"] = selected_services

    try:
        result = client.table("inquiries").insert(data).execute()
        rows = getattr(result, "data", [])
        return rows[0] if rows else None
    except Exception as exc:
        logger.warning("Failed to insert inquiry: %s", exc)
        return None


def insert_whatsapp_click(product_id: str | None = None) -> None:
    """Log a WhatsApp button click as an inquiry."""
    from supabase_client import get_service_client, has_service_key

    if not has_service_key():
        return

    client = get_service_client()
    if not client:
        return

    data = {
        "customer_name": "Anonymous",
        "phone": "",
        "email": "",
        "message": "WhatsApp button clicked",
        "source": "whatsapp",
        "status": "new",
    }
    if product_id:
        data["product_id"] = product_id

    try:
        client.table("inquiries").insert(data).execute()
    except Exception as exc:
        logger.warning("Failed to log WhatsApp click: %s", exc)


def get_order_by_number(order_number: str, phone: str) -> dict[str, Any] | None:
    """Look up minimal tracking data using order number and customer phone."""
    from supabase_client import get_service_client, has_service_key

    if not has_service_key() or not order_number.strip() or not phone.strip():
        return None

    client = get_service_client()
    if not client:
        return None

    try:
        result = client.table("orders").select("order_number,status").eq(
            "order_number", order_number.strip()
        ).eq("phone", phone.strip()).limit(1).execute()
        rows = getattr(result, "data", [])
        return rows[0] if rows else None
    except Exception as exc:
        logger.warning("Failed to fetch order %s: %s", order_number, exc)
        return None


def clear_brand_config_cache() -> None:
    """Invalidate the brand_config cache so fresh data is fetched next call."""
    _brand_config_cache.clear()


def get_public_content_version() -> str:
    """Hash public source row identities and timestamps for lightweight polling."""
    client = get_public_client()
    if not client:
        raise RuntimeError("Public database access is not configured.")
    snapshot: dict[str, list[tuple[str, str]]] = {}
    for table, columns, identity in (
        ("brand_config", "key,updated_at", "key"),
        ("categories", "id,slug,is_active,updated_at", "slug"),
        ("products", "id,slug,is_active,updated_at", "slug"),
        ("services", "id,slug,is_active,updated_at", "slug"),
    ):
        result = client.table(table).select(columns).execute()
        if getattr(result, "error", None):
            raise RuntimeError(f"Could not read {table} version.")
        rows = _normalize_rows(getattr(result, "data", []))
        snapshot[table] = sorted(
            (str(row.get(identity) or row.get("id") or ""), str(row.get("updated_at") or ""))
            for row in rows
        )
    payload = json.dumps(snapshot, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
