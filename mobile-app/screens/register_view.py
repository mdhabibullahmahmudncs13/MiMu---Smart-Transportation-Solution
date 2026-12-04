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


def create_register_view(on_register_success, on_navigate_login) -> ft.Container:
    name_field = create_input_field(label="Full Name", hint_text="e.g. Rahim Uddin", prefix_icon=ft.icons.PERSON_OUTLINE)
    phone_field = create_input_field(label="Phone Number", hint_text="e.g. 01711223344", keyboard_type=ft.KeyboardType.PHONE, prefix_icon=ft.icons.PHONE_OUTLINED)
    email_field = create_input_field(label="Email Address", hint_text="e.g. rahim@example.com", keyboard_type=ft.KeyboardType.EMAIL, prefix_icon=ft.icons.EMAIL_OUTLINED)
    password_field = create_input_field(label="Password", hint_text="Minimum 6 characters", password=True, can_reveal_password=True, prefix_icon=ft.icons.LOCK_OUTLINE)

    role_dropdown = ft.Dropdown(
        label="Account Role",
        options=[
            ft.dropdown.Option("rider", "Rider (Bike & Car Commuter)"),
            ft.dropdown.Option("driver", "Driver (Bike & Car Driver)"),
            ft.dropdown.Option("owner", "Vehicle Owner (Bus & Truck Fleet)"),
        ],
        value="rider",
        border_radius=8,
    )

    license_field = create_input_field(label="Driving License No", hint_text="Required for drivers", prefix_icon=ft.icons.BADGE_OUTLINED)
    license_container = ft.Container(content=license_field, visible=False)

    def on_role_change(e):
        license_container.visible = (role_dropdown.value == "driver")
        e.page.update()

    role_dropdown.on_change = on_role_change

    error_text = ft.Text("", color=COLOR_ERROR_TEXT, size=13, visible=False)
    progress_bar = ft.ProgressBar(visible=False, color=COLOR_BRAND_TEAL)

    async def handle_register(e):
        name = name_field.value.strip() if name_field.value else ""
        phone = phone_field.value.strip() if phone_field.value else ""
        email = email_field.value.strip() if email_field.value else ""
        password = password_field.value.strip() if password_field.value else ""
        role = role_dropdown.value

        if not name or not phone or not email or not password:
            error_text.value = "All fields are required."
            error_text.visible = True
            e.page.update()
            return

        payload = {
            "name": name,
            "phone": phone,
            "email": email,
            "password": password,
            "role": role,
        }
        if role == "driver":
            lic = license_field.value.strip() if license_field.value else ""
            if not lic:
                error_text.value = "Driving License Number is required for driver registration."
                error_text.visible = True
                e.page.update()
                return
            payload["license_no"] = lic

        error_text.visible = False
        progress_bar.visible = True
        e.page.update()

        try:
            await api.register(payload)
            # Automatic login on successful registration
            user = await api.login(email, password)
            progress_bar.visible = False
            e.page.update()
            on_register_success(user)
        except Exception as ex:
            progress_bar.visible = False
            error_text.value = str(ex)
            error_text.visible = True
            e.page.update()

    async def handle_google_register(e):
        """Launch Google OAuth sign-up across web, desktop, and Android."""
        page = e.page
        role = role_dropdown.value or "rider"

        error_text.visible = False
        progress_bar.visible = True
        page.update()

        def _on_success(user: dict):
            progress_bar.visible = False
            page.update()
            on_register_success(user)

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
            role=role,
            on_success=_on_success,
            on_error=_on_error,
            on_finish=_on_finish,
        )

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Icon(ft.icons.APP_REGISTRATION_ROUNDED, size=48, color=COLOR_BRAND_TEAL),
                ft.Text("Create Account", size=24, weight=ft.FontWeight.BOLD, color=COLOR_INK),
                ft.Text("Join MiMu Smart Transportation", size=14, color=COLOR_SLATE),
                ft.Container(height=12),
                # Google Sign-Up button
                ft.ElevatedButton(
                    content=ft.Row(
                        controls=[
                            ft.Image(
                                src="https://developers.google.com/identity/images/g-logo.png",
                                width=20,
                                height=20,
                            ),
                            ft.Text("Sign up with Google", size=14, weight=ft.FontWeight.W_500, color=COLOR_INK),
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
                    on_click=handle_google_register,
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
                name_field,
                phone_field,
                email_field,
                password_field,
                role_dropdown,
                license_container,
                progress_bar,
                error_text,
                ft.Container(height=8),
                create_primary_button(text="Register & Continue", width=300, on_click=handle_register),
                ft.TextButton(
                    content=ft.Text("Already registered? Sign In", color=COLOR_BRAND_TEAL),
                    on_click=lambda _: on_navigate_login(),
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
        ),
        bgcolor=COLOR_CANVAS,
        padding=ft.padding.all(28),
        border_radius=14,
        border=ft.border.all(1, COLOR_HAIRLINE),
        width=360,
        height=620,
    )
