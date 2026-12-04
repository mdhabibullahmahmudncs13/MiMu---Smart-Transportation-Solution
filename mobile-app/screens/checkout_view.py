import flet as ft
from theme import (
    COLOR_BRAND_TEAL,
    COLOR_BRAND_CORAL,
    COLOR_CANVAS,
    COLOR_INK,
    COLOR_SLATE,
    COLOR_STONE,
    COLOR_WARNING_BG,
    COLOR_WARNING_TEXT,
    create_primary_button,
    create_secondary_button,
    create_status_badge,
)
from api_client import api


def create_checkout_view(
    item_title: str,
    amount: float,
    payment_type: str,
    ref_id: int,  # ride_id or booking_id
    is_ride: bool,
    on_payment_success,
    on_payment_cancel,
) -> ft.Container:
    progress_bar = ft.ProgressBar(visible=False, color=COLOR_BRAND_TEAL)
    message_text = ft.Text("", size=13, visible=False)
    active_payment_id = None

    amount_display = ft.Text(f"৳{amount:.2f}", size=36, weight=ft.FontWeight.BOLD, color=COLOR_BRAND_TEAL)
    token_display = ft.Text("Session Token: Initializing...", size=11, color=COLOR_STONE)

    async def init_checkout():
        nonlocal active_payment_id
        progress_bar.visible = True
        try:
            payload = {
                "amount": amount,
                "type": payment_type,
            }
            if is_ride:
                payload["ride_id"] = ref_id
            else:
                payload["booking_id"] = ref_id

            res = await api.initiate_payment(payload)
            active_payment_id = res["id"]
            token_display.value = f"Session Token: {res.get('checkout_token', 'N/A')}"
            progress_bar.visible = False
            token_display.page.update()
        except Exception as ex:
            progress_bar.visible = False
            message_text.value = f"Failed to initiate checkout: {ex}"
            message_text.color = ft.colors.RED_600
            message_text.visible = True
            token_display.page.update()

    async def handle_confirm_pay(e):
        nonlocal active_payment_id
        if not active_payment_id:
            return
        progress_bar.visible = True
        message_text.visible = False
        e.page.update()
        try:
            res = await api.confirm_payment(active_payment_id)
            progress_bar.visible = False
            message_text.value = "Payment Successful!"
            message_text.color = ft.colors.GREEN_700
            message_text.visible = True
            e.page.update()
            on_payment_success(res)
        except Exception as ex:
            progress_bar.visible = False
            message_text.value = str(ex)
            message_text.color = ft.colors.RED_600
            message_text.visible = True
            e.page.update()

    async def handle_simulate_fail(e):
        nonlocal active_payment_id
        if not active_payment_id:
            return
        progress_bar.visible = True
        e.page.update()
        try:
            await api.fail_payment(active_payment_id)
            progress_bar.visible = False
            message_text.value = "Transaction Declined (Simulated Failure Test Path)"
            message_text.color = ft.colors.RED_600
            message_text.visible = True
            e.page.update()
        except Exception as ex:
            progress_bar.visible = False
            message_text.value = str(ex)
            message_text.visible = True
            e.page.update()

    view_container = ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.IconButton(ft.icons.CLOSE, on_click=lambda _: on_payment_cancel()),
                        ft.Text("Secure Checkout", size=18, weight=ft.FontWeight.BOLD, color=COLOR_INK),
                    ],
                ),
                ft.Container(
                    content=ft.Text(
                        "⚠️ SIMULATED PAYMENT — Not a real financial transaction.",
                        size=11,
                        color=COLOR_WARNING_TEXT,
                        weight=ft.FontWeight.W_600,
                    ),
                    bgcolor=COLOR_WARNING_BG,
                    padding=ft.padding.symmetric(horizontal=12, vertical=6),
                    border_radius=8,
                ),
                ft.Container(height=16),
                ft.Text(item_title, size=15, weight=ft.FontWeight.W_600, color=COLOR_INK),
                ft.Text(f"Payment Type: {payment_type.replace('_', ' ').title()}", size=12, color=COLOR_SLATE),
                ft.Container(height=8),
                amount_display,
                token_display,
                progress_bar,
                message_text,
                ft.Container(height=16),
                create_primary_button(
                    text="Pay Now (Simulate Success)",
                    width=320,
                    on_click=handle_confirm_pay,
                ),
                ft.Container(height=8),
                create_secondary_button(
                    text="Simulate Decline / Failure",
                    width=320,
                    on_click=handle_simulate_fail,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor=COLOR_CANVAS,
        padding=ft.padding.all(24),
        border_radius=14,
        border=ft.border.all(1, "#DDDDDD"),
        width=360,
    )

    # Initialize session on first attachment
    asyncio.create_task(init_checkout())
    return view_container
