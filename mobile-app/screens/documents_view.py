import flet as ft
from theme import (
    COLOR_BRAND_TEAL,
    COLOR_CANVAS,
    COLOR_HAIRLINE,
    COLOR_INK,
    COLOR_SLATE,
    COLOR_SUCCESS_BG,
    COLOR_SUCCESS_TEXT,
    COLOR_WARNING_BG,
    COLOR_WARNING_TEXT,
    COLOR_ERROR_BG,
    COLOR_ERROR_TEXT,
    create_primary_button,
    create_status_badge,
)
from api_client import api


def create_documents_view(user: dict, on_back) -> ft.Container:
    doc_type_dropdown = ft.Dropdown(
        label="Document Type",
        options=[
            ft.dropdown.Option("nid", "National Identity Card (NID)"),
            ft.dropdown.Option("driving_license", "Driving License"),
            ft.dropdown.Option("vehicle_reg", "Vehicle Registration Certificate"),
        ],
        value="driving_license" if user.get("role") == "driver" else "nid",
        border_radius=8,
    )

    doc_list_column = ft.Column(scroll=ft.ScrollMode.AUTO, spacing=12)
    message_text = ft.Text("", size=13, visible=False)
    progress_bar = ft.ProgressBar(visible=False, color=COLOR_BRAND_TEAL)

    async def load_documents():
        progress_bar.visible = True
        doc_list_column.controls.clear()
        try:
            docs = await api.request("GET", "/api/v1/me/documents")
            progress_bar.visible = False
            if not docs:
                doc_list_column.controls.append(
                    ft.Text("No documents uploaded yet.", color=COLOR_SLATE, size=14)
                )
            for d in docs:
                status_str = d["status"]
                if status_str == "approved":
                    badge = create_status_badge("APPROVED", COLOR_SUCCESS_BG, COLOR_SUCCESS_TEXT)
                elif status_str == "rejected":
                    badge = create_status_badge("REJECTED", COLOR_ERROR_BG, COLOR_ERROR_TEXT)
                else:
                    badge = create_status_badge("PENDING REVIEW", COLOR_WARNING_BG, COLOR_WARNING_TEXT)

                tile = ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.icons.DESCRIPTION_OUTLINED, color=COLOR_BRAND_TEAL),
                            ft.Column(
                                controls=[
                                    ft.Text(d["doc_type"].replace("_", " ").title(), weight=ft.FontWeight.W_600, color=COLOR_INK),
                                    ft.Text(f"Uploaded: {d['created_at'][:10]}", size=12, color=COLOR_SLATE),
                                    ft.Text(f"Reason: {d['reject_reason']}", size=12, color=COLOR_ERROR_TEXT, visible=bool(d.get("reject_reason"))),
                                ],
                                expand=True,
                            ),
                            badge,
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    bgcolor=COLOR_CANVAS,
                    padding=ft.padding.all(12),
                    border_radius=14,
                    border=ft.border.all(1, COLOR_HAIRLINE),
                )
                doc_list_column.controls.append(tile)
        except Exception as ex:
            progress_bar.visible = False
            message_text.value = f"Failed to load documents: {ex}"
            message_text.visible = True

    # Note: On desktop preview, this triggers simulated upload or file picker
    async def handle_upload_sample(e):
        progress_bar.visible = True
        e.page.update()
        try:
            # Post dummy sample for verification demo
            files = {"file": ("document.pdf", b"%PDF-1.4 sample document bytes", "application/pdf")}
            await api.request(
                "POST",
                "/api/v1/me/documents",
                data={"doc_type": doc_type_dropdown.value},
                files=files,
            )
            message_text.value = "Document uploaded successfully!"
            message_text.color = ft.colors.GREEN_700
            message_text.visible = True
            await load_documents()
        except Exception as ex:
            message_text.value = str(ex)
            message_text.color = ft.colors.RED_600
            message_text.visible = True
        finally:
            progress_bar.visible = False
            e.page.update()

    # Initial load trigger
    ft.app_bar = None

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.IconButton(ft.icons.ARROW_BACK, on_click=lambda _: on_back()),
                        ft.Text("Document Verification", size=20, weight=ft.FontWeight.BOLD, color=COLOR_INK),
                    ],
                ),
                ft.Text(
                    "Upload government IDs and licenses to unlock full driver/owner capabilities.",
                    size=13,
                    color=COLOR_SLATE,
                ),
                ft.Container(height=8),
                doc_type_dropdown,
                create_primary_button(text="Upload Document (PDF/Photo)", on_click=handle_upload_sample, width=320),
                progress_bar,
                message_text,
                ft.Divider(),
                ft.Text("Verification History", size=16, weight=ft.FontWeight.W_600, color=COLOR_INK),
                doc_list_column,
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
