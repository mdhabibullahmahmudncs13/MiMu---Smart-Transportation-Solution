import asyncio
import flet as ft
from theme import (
    COLOR_BRAND_TEAL,
    COLOR_BRAND_TEAL_LIGHT,
    COLOR_BRAND_AMBER,
    COLOR_CANVAS,
    COLOR_INK,
    COLOR_SLATE,
    COLOR_SUCCESS_TEXT,
    COLOR_SUCCESS_BG,
    create_primary_button,
    create_secondary_button,
    create_input_field,
    create_status_badge,
)
from api_client import api


def create_rider_view(on_checkout_requested, on_logout) -> ft.Container:
    pickup_field = create_input_field(label="Pickup Location", hint_text="e.g. Mirpur 10", prefix_icon=ft.icons.MY_LOCATION)
    dest_field = create_input_field(label="Destination", hint_text="e.g. Dhanmondi 27", prefix_icon=ft.icons.LOCATION_ON_OUTLINED)

    vehicle_tabs = ft.Tabs(
        selected_index=0,
        tabs=[
            ft.Tab(text="Bike (Fastest)", icon=ft.icons.TWO_WHEELER),
            ft.Tab(text="Car (Comfort)", icon=ft.icons.DIRECTIONS_CAR),
        ],
    )

    status_card = ft.Container(visible=False)
    map_simulation_container = ft.Container(
        content=ft.Column(
            controls=[
                ft.Icon(ft.icons.MAP_ROUNDED, size=40, color=COLOR_BRAND_TEAL),
                ft.Text("Live Map (OSM Simulation)", size=13, weight=ft.FontWeight.W_600, color=COLOR_INK),
                ft.Text("Driver GPS Location: Polling...", size=12, color=COLOR_SLATE, key="loc_text"),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
        ),
        bgcolor=COLOR_BRAND_TEAL_LIGHT,
        border_radius=16,
        padding=ft.padding.all(16),
        height=140,
        width=320,
        visible=False,
    )

    action_button_container = ft.Container()
    progress_bar = ft.ProgressBar(visible=False, color=COLOR_BRAND_TEAL)
    message_text = ft.Text("", size=13, visible=False)

    active_ride_id = None
    polling_task = None

    async def poll_ride_updates(ride_id: int, page: ft.Page):
        """Poll backend every 4 seconds for driver updates and location breadcrumbs."""
        while active_ride_id == ride_id:
            try:
                ride = await api.get_ride(ride_id)
                status = ride["status"]

                # Update driver coordinates on map container
                loc = ride.get("last_location")
                driver = ride.get("driver")
                loc_label = f"Lat: {loc['lat']:.4f}, Lng: {loc['lng']:.4f}" if loc else "Waiting for GPS breadcrumb..."

                map_simulation_container.content.controls[2].value = (
                    f"Driver: {driver['name']} ({driver.get('vehicle_plate', '')})\nLocation: {loc_label}"
                    if driver
                    else "Searching for nearby drivers..."
                )

                if status == "accepted":
                    status_card.content = ft.Text("Driver Accepted! On the way to pickup.", color=COLOR_BRAND_TEAL, weight=ft.FontWeight.BOLD)
                elif status == "in_progress":
                    status_card.content = ft.Text("Ride in Progress... Heading to Destination.", color=COLOR_BRAND_AMBER, weight=ft.FontWeight.BOLD)
                elif status == "completed":
                    status_card.content = ft.Text(f"Ride Completed! Fare: ৳{ride['fare']}", color=COLOR_SUCCESS_TEXT, weight=ft.FontWeight.BOLD)
                    action_button_container.content = create_primary_button(
                        text=f"Pay Fare (৳{ride['fare']})",
                        width=320,
                        on_click=lambda _: on_checkout_requested(ride),
                    )
                    page.update()
                    break

                page.update()
            except Exception as e:
                print(f"Polling error: {e}")

            await asyncio.sleep(4)

    async def handle_request_ride(e):
        nonlocal active_ride_id, polling_task
        pickup = pickup_field.value.strip() if pickup_field.value else ""
        dest = dest_field.value.strip() if dest_field.value else ""

        if not pickup or not dest:
            message_text.value = "Please enter pickup and destination."
            message_text.color = ft.colors.RED_600
            message_text.visible = True
            e.page.update()
            return

        message_text.visible = False
        progress_bar.visible = True
        e.page.update()

        vehicle_type = "bike" if vehicle_tabs.selected_index == 0 else "car"

        try:
            ride = await api.request_ride({
                "vehicle_type": vehicle_type,
                "pickup_lat": 23.8103,
                "pickup_lng": 90.4125,
                "pickup_label": pickup,
                "dest_lat": 23.7461,
                "dest_lng": 90.3760,
                "dest_label": dest,
            })
            progress_bar.visible = False
            active_ride_id = ride["id"]

            status_card.visible = True
            status_card.content = ft.Text("Ride Requested! Matching driver...", color=COLOR_BRAND_TEAL, weight=ft.FontWeight.BOLD)
            map_simulation_container.visible = True

            action_button_container.content = create_secondary_button(
                text="Cancel Ride",
                width=320,
                on_click=lambda _: handle_cancel_ride(e.page),
            )
            e.page.update()

            # Start background tracking loop
            asyncio.create_task(poll_ride_updates(active_ride_id, e.page))

        except Exception as ex:
            progress_bar.visible = False
            message_text.value = str(ex)
            message_text.color = ft.colors.RED_600
            message_text.visible = True
            e.page.update()

    async def handle_cancel_ride(page: ft.Page):
        nonlocal active_ride_id
        if active_ride_id:
            try:
                await api.request("POST", f"/api/v1/rides/{active_ride_id}/cancel")
            except Exception:
                pass
            active_ride_id = None
            status_card.visible = False
            map_simulation_container.visible = False
            action_button_container.content = create_primary_button(text="Find a Ride", width=320, on_click=handle_request_ride)
            page.update()

    action_button_container.content = create_primary_button(text="Find a Ride", width=320, on_click=handle_request_ride)

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("MiMu Ride", size=20, weight=ft.FontWeight.BOLD, color=COLOR_INK),
                        ft.IconButton(ft.icons.LOGOUT, on_click=lambda _: on_logout()),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                vehicle_tabs,
                ft.Container(height=8),
                pickup_field,
                dest_field,
                progress_bar,
                message_text,
                status_card,
                map_simulation_container,
                ft.Container(height=12),
                action_button_container,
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
