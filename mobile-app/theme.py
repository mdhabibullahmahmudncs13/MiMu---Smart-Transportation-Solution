import flet as ft

# -----------------------------------------------------------------------------
# Color Palette (per MiMu_DESIGN.md v2.0)
# -----------------------------------------------------------------------------
COLOR_PRIMARY = "#FF385C"            # Rausch — primary CTA, brand mark, active highlights
COLOR_PRIMARY_ACTIVE = "#E00B41"     # Pressed / hover state
COLOR_PRIMARY_DISABLED = "#FFD1DA"   # Disabled CTA fill
COLOR_LUXE = "#460479"               # Scoped specialty fleet accent
COLOR_PLUS = "#92174D"               # Scoped verified tier accent

COLOR_CANVAS = "#FFFFFF"             # Default page & card canvas
COLOR_SURFACE_SOFT = "#F7F7F7"       # Soft fill, sub-nav hover, inactive band
COLOR_SURFACE_STRONG = "#F2F2F2"     # Circular icon-button fill
COLOR_HAIRLINE = "#DDDDDD"           # Default 1px border tone
COLOR_HAIRLINE_SOFT = "#EBEBEB"      # Light divider
COLOR_BORDER_STRONG = "#C1C1C1"      # Stronger stroke for disabled / resting outlines

COLOR_INK = "#222222"                # Dominant text & star ratings
COLOR_BODY = "#3F3F3F"               # Running copy
COLOR_MUTED_TEXT = "#6A6A6A"         # Secondary labels & metadata
COLOR_MUTED_SOFT = "#929292"         # Disabled text
COLOR_STAR_RATING = "#222222"        # Stars always render in Ink
COLOR_ON_PRIMARY = "#FFFFFF"

COLOR_ERROR_TEXT = "#C13515"
COLOR_ERROR_BG = "#FEF2F2"
COLOR_SUCCESS_BG = "#F7F7F7"
COLOR_SUCCESS_TEXT = "#222222"
COLOR_WARNING_BG = "#F2F2F2"
COLOR_WARNING_TEXT = "#3F3F3F"

# Backward-compatible token aliases mapped to v2.0 palette
COLOR_BRAND_TEAL = COLOR_PRIMARY
COLOR_BRAND_TEAL_LIGHT = COLOR_SURFACE_SOFT
COLOR_BRAND_TEAL_DEEP = COLOR_PRIMARY_ACTIVE
COLOR_BRAND_AMBER = COLOR_INK
COLOR_BRAND_AMBER_LIGHT = COLOR_SURFACE_STRONG
COLOR_BRAND_COBALT = COLOR_INK
COLOR_BRAND_COBALT_LIGHT = COLOR_SURFACE_SOFT
COLOR_BRAND_INDIGO = COLOR_LUXE
COLOR_BRAND_CORAL = COLOR_ERROR_TEXT
COLOR_BRAND_CORAL_LIGHT = COLOR_ERROR_BG

COLOR_SURFACE = COLOR_SURFACE_SOFT
COLOR_INK_STRONG = COLOR_INK
COLOR_CHARCOAL = COLOR_BODY
COLOR_SLATE = COLOR_MUTED_TEXT
COLOR_STEEL = COLOR_MUTED_TEXT
COLOR_STONE = COLOR_MUTED_TEXT
COLOR_MUTED = COLOR_BORDER_STRONG


# -----------------------------------------------------------------------------
# Reusable UI Element Factories
# -----------------------------------------------------------------------------
def create_primary_button(text: str, on_click=None, icon: str = None, width: int = None) -> ft.ElevatedButton:
    """Rausch primary button (8px radius, min-height 48px)."""
    return ft.ElevatedButton(
        text=text,
        icon=icon,
        on_click=on_click,
        width=width,
        style=ft.ButtonStyle(
            color={
                ft.ControlState.DEFAULT: COLOR_ON_PRIMARY,
                ft.ControlState.DISABLED: COLOR_ON_PRIMARY,
            },
            bgcolor={
                ft.ControlState.DEFAULT: COLOR_PRIMARY,
                ft.ControlState.HOVERED: COLOR_PRIMARY_ACTIVE,
                ft.ControlState.PRESSED: COLOR_PRIMARY_ACTIVE,
                ft.ControlState.DISABLED: COLOR_PRIMARY_DISABLED,
            },
            shape=ft.RoundedRectangleBorder(radius=8),
            padding=ft.padding.symmetric(horizontal=24, vertical=14),
            elevation=0,
        ),
    )


def create_secondary_button(text: str, on_click=None, icon: str = None, width: int = None) -> ft.OutlinedButton:
    """Secondary white button with 1px ink outline (8px radius)."""
    return ft.OutlinedButton(
        text=text,
        icon=icon,
        on_click=on_click,
        width=width,
        style=ft.ButtonStyle(
            color=COLOR_INK,
            bgcolor={
                ft.ControlState.DEFAULT: COLOR_CANVAS,
                ft.ControlState.HOVERED: COLOR_SURFACE_SOFT,
                ft.ControlState.PRESSED: COLOR_SURFACE_STRONG,
            },
            side={
                ft.ControlState.DEFAULT: ft.BorderSide(1, COLOR_INK),
                ft.ControlState.DISABLED: ft.BorderSide(1, COLOR_BORDER_STRONG),
            },
            shape=ft.RoundedRectangleBorder(radius=8),
            padding=ft.padding.symmetric(horizontal=24, vertical=14),
        ),
    )


def create_input_field(
    label: str,
    hint_text: str = None,
    password: bool = False,
    can_reveal_password: bool = False,
    keyboard_type: ft.KeyboardType = ft.KeyboardType.TEXT,
    prefix_icon: str = None,
) -> ft.TextField:
    """Standardized text input field (8px radius, 1px hairline resting, 2px ink on focus)."""
    return ft.TextField(
        label=label,
        hint_text=hint_text,
        password=password,
        can_reveal_password=can_reveal_password,
        keyboard_type=keyboard_type,
        prefix_icon=prefix_icon,
        border_radius=8,
        border_color=COLOR_HAIRLINE,
        focused_border_color=COLOR_INK,
        focused_border_width=2,
        bgcolor=COLOR_CANVAS,
        color=COLOR_INK,
        label_style=ft.TextStyle(color=COLOR_MUTED_TEXT),
        hint_style=ft.TextStyle(color=COLOR_MUTED_TEXT),
    )


def create_status_badge(text: str, bg_color: str, text_color: str) -> ft.Container:
    """Rounded pill status chip."""
    return ft.Container(
        content=ft.Text(text, size=11, weight=ft.FontWeight.W_600, color=text_color),
        bgcolor=bg_color,
        border_radius=9999,
        border=ft.border.all(1, COLOR_HAIRLINE),
        padding=ft.padding.symmetric(horizontal=10, vertical=4),
    )
