"""FastHTML app entrypoint for the SJ Interiors website."""

import os
from pathlib import Path

from fasthtml.common import FastHTML, Link, serve

from faststrap import add_bootstrap, add_gsap, mount_assets

try:
    from .routes import setup_site_routes
    from .theme import SJ_INTERIORS_THEME, setup_sj_interiors_defaults
except ImportError:
    from routes import setup_site_routes
    from theme import SJ_INTERIORS_THEME, setup_sj_interiors_defaults

app = FastHTML(
    secret_key=os.getenv("SECRET_KEY", "sj-interiors-secret"),
    session_cookie="sj_interiors_session",
)

add_bootstrap(
    app,
    theme=SJ_INTERIORS_THEME,
    mode="light",
    use_cdn=bool(os.getenv("VERCEL")),
    font_family="Plus Jakarta Sans",
    font_weights=[400, 500, 600, 700],
)

add_gsap(app, plugins=("ScrollTrigger",))

setup_sj_interiors_defaults()

# On Vercel, vercel.json ships the local assets/ directory as static files.
# Keep local asset mounting for local runs.
Environment = os.getenv("VERCEL", "").strip().lower() in {"1", "true", "yes", "on"}
try:
    if not Environment:
        BASE_DIR = Path(__file__).resolve().parent
        mount_assets(app, str(BASE_DIR / "assets"), url_path="/assets")
except Exception as e:
    print(f"Error mounting local assets: {e}")

app.hdrs = app.hdrs + [
    Link(
        rel="stylesheet",
        href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&display=swap",
    ),
    Link(rel="stylesheet", href="/assets/css/app.css?v=20261219-editorial"),
]

setup_site_routes(app)


if __name__ == "__main__":
    # FastHTML's reloader spawns a Windows subprocess that can lose values
    # loaded from the project .env before this module imports Supabase.
    # Run a single local process so it uses the configured storefront keys.
    serve(port=int(os.getenv("PORT", "5058")), reload=False)
