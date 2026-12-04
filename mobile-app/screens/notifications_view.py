import flet as ft
from theme import (
    COLOR_BRAND_TEAL,
    COLOR_CANVAS,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_SLATE,
    COLOR_STONE,
    COLOR_BRAND_TEAL_LIGHT,
)
from api_client import api


def create_notifications_view(on_back) -> ft.Container:
    notif_list_column = ft.Column(scroll=ft.ScrollMode.AUTO, spacing=10)
    progress_bar = ft.ProgressBar(visible=False, color=COLOR_BRAND_TEAL)
    message_text = ft.Text("", size=13, visible=False)

    async def load_notifications(page: ft.Page):
        progress_bar.visible = True
        notif_list_column.controls.clear()
        page.update()
        try:
            notifs = await api.request("GET", "/api/v1/notifications")
            progress_bar.visible = False
            if not notifs:
                notif_list_column.controls.append(
                    ft.Text("You have no notifications yet.", color=COLOR_SLATE, size=14)
                )
            for n in notifs:
                is_read = n["is_read"]
                n_id = n["id"]

                tile = ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Icon(
                                ft.icons.NOTIFICATIONS_ACTIVE_ROUNDED if not is_read else ft.icons.NOTIFICATIONS_NONE_ROUNDED,
                                color=COLOR_BRAND_TEAL if not is_read else COLOR_STONE,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(n["title"], weight=ft.FontWeight.BOLD if not is_read else ft.FontWeight.NORMAL, color=COLOR_INK, size=14),
                                    ft.Text(n["body"], size=12, color=COLOR_SLATE),
                                    ft.Text(n["created_at"][:19].replace("T", " "), size=11, color=COLOR_STONE),
                                ],
                                expand=True,
                            ),
                            ft.IconButton(
                                icon=ft.icons.CHECK_CIRCLE_OUTLINE if not is_read else ft.icons.CHECK_CIRCLE,
                                icon_color=COLOR_BRAND_TEAL if not is_read else COLOR_STONE,
                                tooltip="Mark as read",
                                on_click=lambda _, nid=n_id: handle_mark_read(nid, page),
                            ),
                        ],
                    ),
                    bgcolor=COLOR_BRAND_TEAL_LIGHT if not is_read else COLOR_CANVAS,
                    padding=ft.padding.all(12),
                    border_radius=14,
                    border=ft.border.all(1, COLOR_HAIRLINE),
                )
                notif_list_column.controls.append(tile)
        except Exception as ex:
            progress_bar.visible = False
            message_text.value = f"Failed to load notifications: {ex}"
            message_text.visible = True
        page.update()

    async def handle_mark_read(nid: int, page: ft.Page):
        try:
            await api.request("PUT", f"/api/v1/notifications/{nid}/read")
            await load_notifications(page)
        except Exception as e:
            print(f"Mark read error: {e}")

    view_container = ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.IconButton(ft.icons.ARROW_BACK, on_click=lambda _: on_back()),
                        ft.Text("Notifications Tray", size=20, weight=ft.FontWeight.BOLD, color=COLOR_INK),
                    ],
                ),
                progress_bar,
                message_text,
                notif_list_column,
            ],
            scroll=ft.ScrollMode.AUTO,
        ),
        bgcolor=COLOR_CANVAS,
        padding=ft.padding.all(20),
        border_radius=14,
        border=ft.border.all(1, COLOR_HAIRLINE),
        width=360,
        height=620,
    )

    return view_container
