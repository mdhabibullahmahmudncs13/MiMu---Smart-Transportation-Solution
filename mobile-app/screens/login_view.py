import flet as ft
from theme import (
    COLOR_BRAND_TEAL,
    COLOR_CANVAS,
    COLOR_ERROR_TEXT,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_SLATE,
    create_primary_button,
    create_input_field,
)
from api_client import api
from google_oauth import start_google_oauth


def create_login_view(on_login_success, on_navigate_register) -> ft.Container:
    email_field = create_input_field(
        label="Email Address",
        hint_text="e.g. rahim@example.com",
        keyboard_type=ft.KeyboardType.EMAIL,
        prefix_icon=ft.icons.EMAIL_OUTLINED,
    )
    password_field = create_input_field(
        label="Password",
        hint_text="Enter your password",
        password=True,
        can_reveal_password=True,
        prefix_icon=ft.icons.LOCK_OUTLINE,
    )
    error_text = ft.Text("", color=COLOR_ERROR_TEXT, size=13, visible=False)
    progress_bar = ft.ProgressBar(visible=False, color=COLOR_BRAND_TEAL)

    async def handle_login(e):
        email = email_field.value.strip() if email_field.value else ""
        password = password_field.value.strip() if password_field.value else ""

        if not email or not password:
            error_text.value = "Please enter both email and password."
            error_text.visible = True
            e.page.update()
            return

        error_text.visible = False
        progress_bar.visible = True
        e.page.update()

        try:
            user = await api.login(email, password)
            progress_bar.visible = False
            e.page.update()
            on_login_success(user)
        except Exception as ex:
            progress_bar.visible = False
            error_text.value = str(ex)
            error_text.visible = True
            e.page.update()

    async def handle_google_login(e):
        """Launch Google OAuth sign-in across web, desktop, and Android."""
        page = e.page
        error_text.visible = False
        progress_bar.visible = True
        page.update()

        def _on_success(user: dict):
            progress_bar.visible = False
            page.update()
            on_login_success(user)

        def _on_error(msg: str):
            progress_bar.visible = False
            error_text.value = msg
            error_text.visible = True
            page.update()

        def _on_finish():
            progress_bar.visible = False
            page.update()

        await start_google_oauth(
            page=page,
            role="rider",
            on_success=_on_success,
            on_error=_on_error,
            on_finish=_on_finish,
        )

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Icon(ft.icons.LOCK_PERSON_ROUNDED, size=48, color=COLOR_BRAND_TEAL),
                ft.Text("Welcome Back", size=24, weight=ft.FontWeight.BOLD, color=COLOR_INK),
                ft.Text("Log in to your MiMu account", size=14, color=COLOR_SLATE),
                ft.Container(height=16),
                # Google Sign-In button
                ft.ElevatedButton(
                    content=ft.Row(
                        controls=[
                            ft.Image(
                                src="https://developers.google.com/identity/images/g-logo.png",
                                width=20,
                                height=20,
                            ),
                            ft.Text("Continue with Google", size=14, weight=ft.FontWeight.W_500, color=COLOR_INK),
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=10,
                    ),
                    width=300,
                    height=44,
                    bgcolor=COLOR_CANVAS,
                    color=COLOR_INK,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=8),
                        side=ft.BorderSide(1, COLOR_HAIRLINE),
                        elevation=0,
                    ),
                    on_click=handle_google_login,
                ),
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Container(ft.Divider(color=COLOR_HAIRLINE), expand=True),
                            ft.Text("or", size=12, color=COLOR_SLATE),
                            ft.Container(ft.Divider(color=COLOR_HAIRLINE), expand=True),
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    width=300,
                    padding=ft.padding.symmetric(vertical=4),
                ),
                email_field,
                password_field,
                progress_bar,
                error_text,
                ft.Container(height=8),
                create_primary_button(text="Sign In", width=300, on_click=handle_login),
                ft.Container(height=8),
                ft.TextButton(
                    content=ft.Text("Don't have an account? Sign Up", color=COLOR_BRAND_TEAL),
                    on_click=lambda _: on_navigate_register(),
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor=COLOR_CANVAS,
        padding=ft.padding.all(28),
        border_radius=14,
        border=ft.border.all(1, COLOR_HAIRLINE),
        width=360,
    )
