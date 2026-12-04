import asyncio
import random
from decimal import Decimal
import flet as ft
from theme import (
    COLOR_BRAND_TEAL,
    COLOR_BRAND_COBALT,
    COLOR_BRAND_COBALT_LIGHT,
    COLOR_BRAND_CORAL,
    COLOR_CANVAS,
    COLOR_INK,
    COLOR_SLATE,
    COLOR_SUCCESS_BG,
    COLOR_SUCCESS_TEXT,
    COLOR_WARNING_BG,
    COLOR_WARNING_TEXT,
    create_primary_button,
    create_secondary_button,
    create_status_badge,
)
from api_client import api


def create_driver_view(on_rate_rider, on_logout) -> ft.Container:
    online_switch = ft.Switch(label="Offline", value=False, active_color=COLOR_BRAND_TEAL)
    verification_badge_container = ft.Container()
    status_card = ft.Container(visible=False)
    progress_bar = ft.ProgressBar(visible=False, color=COLOR_BRAND_COBALT)
    message_text = ft.Text("", size=13, visible=False)

    active_ride_card = ft.Container(visible=False)
    location_loop_task = None
    current_active_ride = None

    # Base coordinates for demo GPS simulation (Dhaka Mirpur)
    current_lat = 23.8105
    current_lng = 90.4120

    async def check_initial_driver_status():
        try:
            status = await api.request("GET", "/api/v1/me/driver/status")
            is_approved = (status.get("status") == "approved")
            is_online = status.get("is_online", False)

            online_switch.value = is_online
            online_switch.label = "Online (Receiving Rides)" if is_online else "Offline"

            if is_approved:
                verification_badge_container.content = create_status_badge("DOCUMENTS VERIFIED", COLOR_SUCCESS_BG, COLOR_SUCCESS_TEXT)
            else:
                verification_badge_container.content = create_status_badge("PENDING VERIFICATION", COLOR_WARNING_BG, COLOR_WARNING_TEXT)
                online_switch.disabled = True

            online_switch.page.update()
        except Exception as ex:
            print(f"Driver status check failed: {ex}")

    async def run_gps_breadcrumb_loop(ride_id: int, page: ft.Page):
        """Simulate physical driver movement by posting new GPS breadcrumbs every 4s."""
        nonlocal current_lat, current_lng
        while current_active_ride and current_active_ride.get("id") == ride_id:
            # Add small random drift simulating travel
            current_lat -= random.uniform(0.001, 0.003)
            current_lng -= random.uniform(0.001, 0.002)

            try:
                await api.post_ride_location(ride_id, current_lat, current_lng)
                active_ride_card.content.controls[3].value = f"GPS Broadcasting: {current_lat:.4f}, {current_lng:.4f}"
                page.update()
            except Exception as e:
                print(f"Location post error: {e}")

            await asyncio.sleep(4)

    async def on_toggle_online(e):
        progress_bar.visible = True
        message_text.visible = False
        e.page.update()

        try:
            res = await api.request("POST", "/api/v1/me/driver/toggle-online")
            is_online = res["is_online"]
            online_switch.value = is_online
            online_switch.label = "Online (Receiving Rides)" if is_online else "Offline"
            message_text.value = "You are now online!" if is_online else "You are now offline."
            message_text.color = ft.colors.GREEN_700 if is_online else COLOR_SLATE
            message_text.visible = True
        except Exception as ex:
            # Revert switch if rejected (e.g. pending documents)
            online_switch.value = not online_switch.value
            message_text.value = str(ex)
            message_text.color = ft.colors.RED_600
            message_text.visible = True
        finally:
            progress_bar.visible = False
            e.page.update()

    online_switch.on_change = on_toggle_online

    async def handle_accept_assigned_ride(ride_id: int, page: ft.Page):
        nonlocal current_active_ride
        progress_bar.visible = True
        page.update()

        try:
            ride = await api.accept_ride(ride_id)
            current_active_ride = ride
            progress_bar.visible = False
            render_active_ride(page)
        except Exception as ex:
            progress_bar.visible = False
            message_text.value = str(ex)
            message_text.visible = True
            page.update()

    async def handle_start_ride(ride_id: int, page: ft.Page):
        try:
            ride = await api.start_ride(ride_id)
            current_active_ride["status"] = "in_progress"
            render_active_ride(page)
            # Start location loop
            asyncio.create_task(run_gps_breadcrumb_loop(ride_id, page))
        except Exception as ex:
            message_text.value = str(ex)
            message_text.visible = True
            page.update()

    async def handle_complete_ride(ride_id: int, page: ft.Page):
        nonlocal current_active_ride
        try:
            completed_ride = await api.complete_ride(ride_id)
            finished_id = current_active_ride
            current_active_ride = None
            active_ride_card.visible = False
            message_text.value = f"Ride Completed! Total Fare: ৳{completed_ride['fare']}"
            message_text.color = ft.colors.GREEN_700
            message_text.visible = True
            page.update()
            on_rate_rider(completed_ride)
        except Exception as ex:
            message_text.value = str(ex)
            message_text.visible = True
            page.update()

    def render_active_ride(page: ft.Page):
        if not current_active_ride:
            active_ride_card.visible = False
            return

        ride_id = current_active_ride["id"]
        status = current_active_ride["status"]

        if status == "accepted":
            btn = create_primary_button(text="Start Ride (Picked Up)", width=300, on_click=lambda _: handle_start_ride(ride_id, page))
        else:
            btn = create_primary_button(text="Complete Trip & Collect Fare", width=300, on_click=lambda _: handle_complete_ride(ride_id, page))

        active_ride_card.content = ft.Column(
            controls=[
                ft.Text(f"Active Trip #{ride_id}", weight=ft.FontWeight.BOLD, size=16, color=COLOR_INK),
                ft.Text(f"Pickup: {current_active_ride.get('pickup_label', 'Mirpur 10')}", size=13, color=COLOR_SLATE),
                ft.Text(f"Destination: {current_active_ride.get('dest_label', 'Dhanmondi 27')}", size=13, color=COLOR_SLATE),
                ft.Text("GPS Broadcasting: Ready", size=12, color=COLOR_BRAND_COBALT),
                ft.Container(height=8),
                btn,
            ],
        )
        active_ride_card.visible = True
        page.update()

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Driver Portal", size=20, weight=ft.FontWeight.BOLD, color=COLOR_INK),
                        ft.IconButton(ft.icons.LOGOUT, on_click=lambda _: on_logout()),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                verification_badge_container,
                ft.Container(height=8),
                ft.Container(
                    content=online_switch,
                    bgcolor=COLOR_BRAND_COBALT_LIGHT,
                    padding=ft.padding.symmetric(horizontal=16, vertical=8),
                    border_radius=12,
                ),
                progress_bar,
                message_text,
                active_ride_card,
                ft.Container(height=16),
                ft.Text("Demo Quick-Test: Find Targeted Ride", size=12, color=COLOR_SLATE),
                create_secondary_button(
                    text="Check Assigned Ride",
                    width=320,
                    on_click=lambda e: handle_accept_assigned_ride(1, e.page),
                ),
            ],
            scroll=ft.ScrollMode.AUTO,
        ),
        bgcolor=COLOR_CANVAS,
        padding=ft.padding.all(20),
        border_radius=14,
        border=ft.border.all(1, "#DDDDDD"),
        width=360,
        height=620,
    )
