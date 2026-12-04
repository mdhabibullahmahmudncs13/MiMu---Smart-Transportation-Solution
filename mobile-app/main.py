import flet as ft
from theme import (
    COLOR_BRAND_TEAL,
    COLOR_CANVAS,
    COLOR_SURFACE,
    COLOR_INK,
    COLOR_SLATE,
    create_primary_button,
    create_secondary_button,
)
from config import APP_TITLE, APP_SUBTITLE
from api_client import api
from screens.login_view import create_login_view
from screens.register_view import create_register_view
from screens.documents_view import create_documents_view
from screens.rider_view import create_rider_view
from screens.driver_view import create_driver_view
from screens.owner_view import create_owner_view
from screens.checkout_view import create_checkout_view
from screens.rating_dialog import create_rating_dialog
from screens.notifications_view import create_notifications_view


def main(page: ft.Page):
    page.title = APP_TITLE
    page.bgcolor = COLOR_CANVAS
    page.padding = 0
    page.window.icon = "assets/icon.png"
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER

    current_user = None

    def navigate_home():
        page.clean()
        page.add(build_welcome_card())
        page.update()

    def navigate_login():
        page.clean()
        page.add(create_login_view(on_login_success=on_authenticated, on_navigate_register=navigate_register))
        page.update()

    def navigate_register():
        page.clean()
        page.add(create_register_view(on_register_success=on_authenticated, on_navigate_login=navigate_login))
        page.update()

    def navigate_documents():
        page.clean()
        page.add(create_documents_view(user=api.current_user or {}, on_back=navigate_role_dashboard))
        page.update()

    def navigate_notifications():
        page.clean()
        view = create_notifications_view(on_back=navigate_role_dashboard)
        page.add(view)
        page.update()

    def on_authenticated(user: dict):
        nonlocal current_user
        current_user = user
        navigate_role_dashboard()

    def navigate_role_dashboard():
        role = api.current_user.get("role", "rider") if api.current_user else "rider"
        page.clean()

        if role == "rider":
            page.add(
                create_rider_view(
                    on_checkout_requested=handle_ride_checkout,
                    on_logout=handle_logout,
                )
            )
        elif role == "driver":
            page.add(
                create_driver_view(
                    on_rate_rider=lambda ride: handle_show_rating(ride, is_ride=True),
                    on_logout=handle_logout,
                )
            )
        elif role == "owner":
            page.add(
                create_owner_view(
                    on_rate_business=lambda booking: handle_show_rating(booking, is_ride=False),
                    on_logout=handle_logout,
                )
            )
        else:
            # Fallback for business/admin visiting mobile
            page.add(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Text(f"Welcome, {api.current_user.get('name')}", size=18, weight=ft.FontWeight.BOLD),
                            ft.Text("Business and Admin dashboards are optimized for the Web portal (Next.js).", size=13, color=COLOR_SLATE),
                            ft.Container(height=12),
                            create_primary_button("Logout", width=260, on_click=lambda _: handle_logout()),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    bgcolor=COLOR_CANVAS,
                    padding=ft.padding.all(24),
                    border_radius=20,
                    width=340,
                )
            )
        page.update()

    def handle_ride_checkout(ride: dict):
        page.clean()
        page.add(
            create_checkout_view(
                item_title=f"Ride #{ride['id']} Fare Settlement",
                amount=float(ride.get("fare") or 85.0),
                payment_type="ride_fare",
                ref_id=ride["id"],
                is_ride=True,
                on_payment_success=lambda _: handle_show_rating(ride, is_ride=True),
                on_payment_cancel=navigate_role_dashboard,
            )
        )
        page.update()

    def handle_show_rating(item: dict, is_ride: bool):
        page.clean()
        page.add(
            create_rating_dialog(
                ride_or_booking=item,
                is_ride=is_ride,
                on_finish=navigate_role_dashboard,
            )
        )
        page.update()

    def handle_logout():
        api.clear_auth()
        navigate_home()

    def build_welcome_card():
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Image(src="assets/hero_welcome.png", width=320, height=400, fit=ft.ImageFit.COVER),
                    ft.Container(height=24),
                    create_primary_button(text="Get Started (Login)", width=260, on_click=lambda _: navigate_login()),
                    ft.Container(height=8),
                    create_secondary_button(text="Create New Account", width=260, on_click=lambda _: navigate_register()),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            bgcolor=COLOR_CANVAS,
            padding=ft.padding.all(32),
            border_radius=14,
            border=ft.border.all(1, "#DDDDDD"),
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=8,
                offset=ft.Offset(0, 4),
                color=ft.colors.with_opacity(0.10, ft.colors.BLACK),
            ),
            width=360,
        )

    navigate_home()


if __name__ == "__main__":
    import os

    # Default to web browser view for local preview; always use native Flet app on mobile
    is_mobile = os.getenv("FLET_PLATFORM") in ["android", "ios"] or bool(os.getenv("FLET_SERVER_UDS_PATH"))
    view_env = os.getenv("FLET_VIEW", "web").lower()
    if is_mobile or view_env in ["desktop", "flet_app"]:
        ft.app(target=main)
    else:
        port = int(os.getenv("FLET_PORT", "8550"))
        print(f"🚀 Launching MiMu Mobile App preview at http://localhost:{port}")
        ft.app(target=main, view=ft.AppView.WEB_BROWSER, port=port)
