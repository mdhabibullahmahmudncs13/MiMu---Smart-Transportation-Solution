import flet as ft
from theme import (
    COLOR_BRAND_TEAL,
    COLOR_BORDER_STRONG,
    COLOR_CANVAS,
    COLOR_ERROR_TEXT,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_SLATE,
    create_primary_button,
    create_input_field,
)
from api_client import api


def create_rating_dialog(ride_or_booking: dict, is_ride: bool, on_finish) -> ft.Container:
    selected_score = 5
    score_row = ft.Row(
        controls=[],
        alignment=ft.MainAxisAlignment.CENTER,
    )

    comment_field = create_input_field(
        label="Feedback (Optional)",
        hint_text="Tell us how your experience was...",
    )
    error_text = ft.Text("", color=COLOR_ERROR_TEXT, size=12, visible=False)

    def render_stars(score: int):
        nonlocal selected_score
        selected_score = score
        score_row.controls.clear()
        for i in range(1, 6):
            is_active = (i <= selected_score)
            score_row.controls.append(
                ft.IconButton(
                    icon=ft.icons.STAR_ROUNDED if is_active else ft.icons.STAR_BORDER_ROUNDED,
                    icon_color=COLOR_INK if is_active else COLOR_BORDER_STRONG,
                    icon_size=36,
                    on_click=lambda _, star=i: [render_stars(star), score_row.page.update()],
                )
            )

    render_stars(5)

    async def submit_rating(e):
        try:
            payload = {
                "score": selected_score,
                "comment": comment_field.value.strip() if comment_field.value else None,
            }
            if is_ride:
                payload["ride_id"] = ride_or_booking["id"]
            else:
                payload["booking_id"] = ride_or_booking["id"]

            await api.request("POST", "/api/v1/ratings", json=payload)
            on_finish()
        except Exception as ex:
            error_text.value = str(ex)
            error_text.visible = True
            e.page.update()

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Icon(ft.icons.RATE_REVIEW_ROUNDED, size=48, color=COLOR_BRAND_TEAL),
                ft.Text("Rate Your Experience", size=20, weight=ft.FontWeight.BOLD, color=COLOR_INK),
                ft.Text("Your feedback helps maintain a trusted community", size=13, color=COLOR_SLATE),
                ft.Container(height=8),
                score_row,
                comment_field,
                error_text,
                ft.Container(height=12),
                create_primary_button(text="Submit Rating", width=300, on_click=submit_rating),
                ft.TextButton(
                    content=ft.Text("Skip for Now", color=COLOR_SLATE),
                    on_click=lambda _: on_finish(),
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
        ),
        bgcolor=COLOR_CANVAS,
        padding=ft.padding.all(24),
        border_radius=14,
        border=ft.border.all(1, COLOR_HAIRLINE),
        width=340,
    )
