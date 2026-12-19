"""Brand theme and component defaults for the SJ Interiors website."""

from faststrap import create_theme, set_component_defaults

BRAND_COLORS = {
    "primary": "#5B3A9E",
    "secondary": "#C5A467",
    "accent": "#F3EFE8",
    "white": "#FFFFFF",
    "text": "#1E162B",
    "muted": "#5F566D",
    "deep": "#1E162B",
    "whatsapp": "#1F6F50",
}

SJ_INTERIORS_THEME = create_theme(
    primary=BRAND_COLORS["primary"],
    secondary=BRAND_COLORS["secondary"],
    success=BRAND_COLORS["whatsapp"],
    info="#5A526B",
    warning="#B8862D",
    danger="#B4435C",
    light="#FAF8F5",
    dark=BRAND_COLORS["deep"],
)


def setup_sj_interiors_defaults() -> None:
    """Apply shared Faststrap defaults for the website."""
    set_component_defaults("Button", variant="primary", size="md")
    set_component_defaults("Badge", pill=True)
    set_component_defaults("Navbar", variant="light", expand="lg", container=True)
