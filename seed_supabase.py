"""Import the checked-in catalog into Supabase without overwriting owner edits.

Run from sj_interiors after applying admin migrations 001, 002, and 003:
    py seed_supabase.py                 # preview only
    py seed_supabase.py --apply         # insert missing records

The importer never deletes data. Existing rows are left unchanged. Fictional
sample testimonials and unverified project stories are deliberately excluded.
"""
from __future__ import annotations

import argparse
import base64
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import content


def _slug(value: str) -> str:
    value = value.lower().replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-")


def _price_amount(display_price: str) -> str:
    raw = re.sub(r"[^0-9.]", "", display_price)
    try:
        amount = Decimal(raw)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid catalog price: {display_price!r}") from exc
    if amount < 0 or amount > Decimal("9999999999.99"):
        raise ValueError(f"Catalog price is outside the supported range: {display_price!r}")
    return f"{amount:.2f}"


def _jwt_role(token: str) -> str | None:
    try:
        payload = token.split(".")[1]
        payload += "=" * (-len(payload) % 4)
        return json.loads(base64.urlsafe_b64decode(payload)).get("role")
    except (IndexError, ValueError, json.JSONDecodeError, UnicodeDecodeError):
        # Current-format Supabase secret keys are not JWTs; the API validates them.
        return None


def _rows() -> list[tuple[str, str, dict[str, Any]]]:
    rows: list[tuple[str, str, dict[str, Any]]] = []
    for position, category in enumerate(content.CATEGORIES, start=1):
        rows.append(("categories", "slug", {
            "slug": category.slug,
            "label": category.label,
            "description": category.description,
            "icon": category.icon,
            "image_url": category.image,
            "sort_order": position,
            "is_active": True,
        }))

    for position, product in enumerate(content.PRODUCTS, start=1):
        rows.append(("products", "slug", {
            "name": product.name,
            "slug": _slug(product.name),
            "category_slug": product.category,
            "description": product.description,
            "price": product.price,
            "price_amount": _price_amount(product.price),
            "currency": "NGN",
            "highlight": product.highlight,
            "image_url": product.image,
            "images": [],
            "stock_status": "in_stock",
            "is_featured": position <= 6,
            "is_active": True,
        }))

    for position, service in enumerate(content.SERVICE_CATEGORIES, start=1):
        rows.append(("services", "slug", {
            "title": service.title,
            "slug": service.id,
            "summary": service.summary,
            "description": service.summary,
            "icon": service.icon,
            "image_url": service.image,
            "items": service.items,
            "intake_config": {},
            "sort_order": position,
            "is_active": True,
        }))

    settings = [
        ("business_name", content.BUSINESS_NAME),
        ("business_subtitle", content.BUSINESS_SUBTITLE),
        ("tagline", content.TAGLINE),
        ("short_intro", content.SHORT_INTRO),
        ("whatsapp_number", content.WHATSAPP_NUMBER),
        ("phone_numbers", content.PHONE_NUMBERS),
        ("address", content.ADDRESS),
        ("location_short", content.LOCATION_SHORT),
        ("hero_slides", [{"image": item.image, "alt": item.alt} for item in content.HERO_SLIDES]),
        ("lookbook_items", [
            {"image": "https://images.unsplash.com/photo-1484154218962-a197022b5858?auto=format&fit=crop&w=1400&q=80", "alt": "Styled sitting room with curtains and decor accents"},
            {"image": "https://images.unsplash.com/photo-1513694203232-719a280e022f?auto=format&fit=crop&w=900&q=80", "alt": "Decorative throw pillows on a modern sofa"},
        ]),
        ("about_subtitle", "Handcrafted drapery, custom bedding sets, and curated soft furnishings designed for modern Nigerian homes and hospitality spaces."),
        ("about_copy", "SJ Interiors brings together curtains, window blinds, bedsheets, duvets, pillows, throw pillows, and accessories that help every room feel softer, cleaner, and more refined."),
        ("about_support", "Whether you are refreshing a single room or sourcing for a larger project, the focus stays on practical comfort, stylish presentation, and dependable service."),
        ("socials", content.SOCIALS),
        ("value_points", [{"title": title, "copy": copy} for title, copy in content.VALUE_POINTS]),
        ("wholesale_benefits", content.WHOLESALE_BENEFITS),
    ]
    rows.extend(("brand_config", "key", {"key": key, "value": value}) for key, value in settings)
    return rows


def _exists(client: Any, table: str, key: str, value: str) -> bool:
    response = client.table(table).select(key).eq(key, value).limit(1).execute()
    return bool(getattr(response, "data", []) or [])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="write missing rows to Supabase")
    parser.add_argument(
        "--env-file",
        default=".env",
        help="environment file relative to sj_interiors (default: .env)",
    )
    args = parser.parse_args()

    env_file = Path(args.env_file)
    if not env_file.is_absolute():
        env_file = ROOT / env_file
    if not env_file.is_file():
        print(f"Environment file not found: {env_file}", file=sys.stderr)
        return 1
    load_dotenv(env_file, override=True)

    from supabase_client import SUPABASE_SERVICE_KEY, SUPABASE_URL

    if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
        print("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set in sj_interiors/.env", file=sys.stderr)
        return 1
    role = _jwt_role(SUPABASE_SERVICE_KEY)
    if role == "anon":
        print("SUPABASE_SERVICE_KEY is an anon/publishable key; the importer requires a server secret.", file=sys.stderr)
        return 1
    if role and role != "service_role":
        print(f"SUPABASE_SERVICE_KEY has role {role!r}; the importer requires a service role.", file=sys.stderr)
        return 1
    try:
        from supabase import create_client
        client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
        # This gives a direct, clear signal that migration 003 has been applied.
        client.table("products").select("price_amount").limit(1).execute()
    except Exception as exc:
        print(f"Supabase connection/schema check failed: {exc}", file=sys.stderr)
        print("Confirm the service key and apply migration 003 before importing.", file=sys.stderr)
        return 1

    plan = _rows()
    counts: dict[str, int] = {}
    errors = 0
    for table, key, row in plan:
        counts[table] = counts.get(table, 0) + 1
        identity = str(row[key])
        try:
            if _exists(client, table, key, identity):
                print(f"SKIP {table}.{identity} (already exists; owner data preserved)")
                continue
            if not args.apply:
                print(f"ADD  {table}.{identity}")
                continue
            result = client.table(table).insert(row).execute()
            if not getattr(result, "data", []):
                raise RuntimeError("Supabase returned no inserted row")
            print(f"ADD  {table}.{identity}")
        except Exception as exc:
            # A unique conflict can occur if an owner inserts concurrently.
            try:
                if _exists(client, table, key, identity):
                    print(f"SKIP {table}.{identity} (created concurrently; owner data preserved)")
                    continue
            except Exception:
                pass
            errors += 1
            print(f"ERROR {table}.{identity}: {exc}", file=sys.stderr)

    action = "Import" if args.apply else "Dry run"
    print(f"{action}: {len(plan)} records across {', '.join(f'{t}={n}' for t, n in counts.items())}; errors={errors}")
    if not args.apply:
        print("No data was written. Rerun with --apply to insert missing catalog and brand rows.")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
