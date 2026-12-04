import flet as ft
from theme import (
    COLOR_BRAND_AMBER,
    COLOR_BRAND_AMBER_LIGHT,
    COLOR_BRAND_TEAL,
    COLOR_CANVAS,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_SLATE,
    COLOR_SUCCESS_BG,
    COLOR_SUCCESS_TEXT,
    COLOR_WARNING_BG,
    COLOR_WARNING_TEXT,
    create_primary_button,
    create_secondary_button,
    create_input_field,
    create_status_badge,
)
from api_client import api


def create_owner_view(on_rate_business, on_logout) -> ft.Container:
    tabs = ft.Tabs(
        selected_index=0,
        tabs=[
            ft.Tab(text="Open Jobs", icon=ft.icons.WORK_OUTLINE),
            ft.Tab(text="My Bookings", icon=ft.icons.ASSIGNMENT_TURNED_IN_OUTLINED),
        ],
    )

    jobs_column = ft.Column(scroll=ft.ScrollMode.AUTO, spacing=12)
    bookings_column = ft.Column(scroll=ft.ScrollMode.AUTO, spacing=12)
    content_area = ft.Container(content=jobs_column)

    progress_bar = ft.ProgressBar(visible=False, color=COLOR_BRAND_AMBER)
    message_text = ft.Text("", size=13, visible=False)

    # Modal for quote submission
    quote_sheet = ft.BottomSheet(
        content=ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text("Submit Rental Quote", size=18, weight=ft.FontWeight.BOLD, color=COLOR_INK),
                    ft.Text("Offer your competitive price for this job.", size=13, color=COLOR_SLATE),
                    ft.Container(height=8),
                    create_input_field(label="Offered Price (BDT)", hint_text="e.g. 25000", keyboard_type=ft.KeyboardType.NUMBER, prefix_icon=ft.icons.ATTACH_MONEY),
                    create_primary_button(text="Send Quote", width=300),
                ],
                tight=True,
            ),
            padding=ft.padding.all(20),
            bgcolor=COLOR_CANVAS,
        ),
        dismissible=True,
    )

    async def load_open_jobs(page: ft.Page):
        progress_bar.visible = True
        jobs_column.controls.clear()
        page.update()
        try:
            jobs = await api.list_open_jobs()
            progress_bar.visible = False
            if not jobs:
                jobs_column.controls.append(ft.Text("No open jobs available right now.", color=COLOR_SLATE, size=14))
            for j in jobs:
                card = ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(f"Job #{j['id']} - {j['vehicle_type'].upper()}", weight=ft.FontWeight.BOLD, color=COLOR_INK),
                                    create_status_badge(j["status"].upper(), COLOR_BRAND_AMBER_LIGHT, COLOR_BRAND_AMBER),
                                ],
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            ),
                            ft.Text(f"Route: {j['route_or_site']}", size=13, color=COLOR_SLATE),
                            ft.Text(f"Start Date: {j['start_date']}", size=13, color=COLOR_SLATE),
                            ft.Text(f"Details: {j.get('details') or 'N/A'}", size=12, color=COLOR_INK),
                            ft.Container(height=6),
                            create_primary_button(
                                text="Bid / Send Quote",
                                width=300,
                                on_click=lambda _, job_id=j["id"]: handle_open_quote_modal(job_id, page),
                            ),
                        ],
                    ),
                    bgcolor=COLOR_CANVAS,
                    padding=ft.padding.all(16),
                    border_radius=14,
                    border=ft.border.all(1, COLOR_HAIRLINE),
                )
                jobs_column.controls.append(card)
        except Exception as ex:
            progress_bar.visible = False
            message_text.value = f"Failed to load jobs: {ex}"
            message_text.visible = True
        page.update()

    async def load_bookings(page: ft.Page):
        progress_bar.visible = True
        bookings_column.controls.clear()
        page.update()
        try:
            bookings = await api.list_bookings()
            progress_bar.visible = False
            if not bookings:
                bookings_column.controls.append(ft.Text("No confirmed bookings yet.", color=COLOR_SLATE, size=14))
            for b in bookings:
                b_id = b["id"]
                b_status = b["status"]

                if b_status == "confirmed":
                    action_btn = create_primary_button(
                        text="Start Job (Dispatched)",
                        width=300,
                        on_click=lambda _, bid=b_id: handle_start_booking(bid, page),
                    )
                elif b_status == "in_progress":
                    action_btn = create_primary_button(
                        text="Upload Delivery Proof",
                        width=300,
                        on_click=lambda _, bid=b_id: handle_deliver_proof(bid, page),
                    )
                else:
                    action_btn = ft.Container()

                card = ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(f"Booking #{b_id}", weight=ft.FontWeight.BOLD, color=COLOR_INK),
                                    create_status_badge(b_status.upper(), COLOR_SUCCESS_BG, COLOR_SUCCESS_TEXT),
                                ],
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            ),
                            ft.Text(f"Contract Price: ৳{b.get('price', 'N/A')}", size=14, weight=ft.FontWeight.W_600, color=COLOR_BRAND_TEAL),
                            ft.Text(f"Proof: {b.get('delivery_proof') or 'Awaiting Delivery'}", size=12, color=COLOR_SLATE),
                            ft.Container(height=6),
                            action_btn,
                        ],
                    ),
                    bgcolor=COLOR_CANVAS,
                    padding=ft.padding.all(16),
                    border_radius=14,
                    border=ft.border.all(1, COLOR_HAIRLINE),
                )
                bookings_column.controls.append(card)
        except Exception as ex:
            progress_bar.visible = False
            message_text.value = str(ex)
            message_text.visible = True
        page.update()

    def handle_open_quote_modal(job_id: int, page: ft.Page):
        quote_sheet.content.controls[3].on_click = lambda _: handle_submit_quote(job_id, page)
        page.overlay.append(quote_sheet)
        quote_sheet.open = True
        page.update()

    async def handle_submit_quote(job_id: int, page: ft.Page):
        price_val = quote_sheet.content.controls[2].value
        try:
            price = float(price_val)
            # Default to vehicle_id=1 for demo or query first approved vehicle
            await api.submit_quote(job_id=job_id, vehicle_id=1, price=price)
            quote_sheet.open = False
            message_text.value = f"Quote of ৳{price:.2f} submitted successfully!"
            message_text.color = ft.colors.GREEN_700
            message_text.visible = True
            await load_open_jobs(page)
        except Exception as ex:
            message_text.value = str(ex)
            message_text.color = ft.colors.RED_600
            message_text.visible = True
            quote_sheet.open = False
        page.update()

    async def handle_start_booking(booking_id: int, page: ft.Page):
        try:
            await api.start_booking(booking_id)
            message_text.value = "Job marked as Started! Advance payment released to your balance."
            message_text.color = ft.colors.GREEN_700
            message_text.visible = True
            await load_bookings(page)
        except Exception as ex:
            message_text.value = str(ex)
            message_text.color = ft.colors.RED_600
            message_text.visible = True
            page.update()

    async def handle_deliver_proof(booking_id: int, page: ft.Page):
        try:
            sample_receipt = f"https://mimu.storage/proofs/receipt_b{booking_id}.jpg"
            await api.submit_delivery_proof(booking_id, proof=sample_receipt)
            message_text.value = "Delivery proof submitted! Waiting for business confirmation."
            message_text.color = ft.colors.GREEN_700
            message_text.visible = True
            await load_bookings(page)
        except Exception as ex:
            message_text.value = str(ex)
            message_text.color = ft.colors.RED_600
            message_text.visible = True
            page.update()

    def on_tab_switch(e):
        if tabs.selected_index == 0:
            content_area.content = jobs_column
            asyncio.create_task(load_open_jobs(e.page))
        else:
            content_area.content = bookings_column
            asyncio.create_task(load_bookings(e.page))
        e.page.update()

    tabs.on_change = on_tab_switch

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Owner Dashboard", size=20, weight=ft.FontWeight.BOLD, color=COLOR_INK),
                        ft.IconButton(ft.icons.LOGOUT, on_click=lambda _: on_logout()),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                tabs,
                progress_bar,
                message_text,
                content_area,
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
