from __future__ import annotations

import flet as ft
from storage import LocalStorage


def build_home_view(storage: LocalStorage, go_to_notes) -> ft.Column:
    notes = storage.list_notes()
    owner_name = storage.get_setting("owner_name", "Operador")

    return ft.Column(
        controls=[
            ft.Text(f"Olá, {owner_name}", size=22, weight=ft.FontWeight.BOLD),
            ft.Text("Resumo local salvo no dispositivo:", color=ft.Colors.GREY_700),
            ft.Card(
                content=ft.Container(
                    padding=16,
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                spacing=2,
                                controls=[
                                    ft.Text("Itens salvos", size=13),
                                    ft.Text(str(len(notes)), size=28, weight=ft.FontWeight.BOLD),
                                ],
                            ),
                            ft.FilledButton("Abrir registros", on_click=lambda _: go_to_notes()),
                        ],
                    ),
                )
            ),
        ],
        spacing=12,
    )


def build_notes_view(storage: LocalStorage, on_changed) -> ft.Column:
    title_input = ft.TextField(
        label="Novo registro",
        hint_text="Ex.: Conferir estoque ou rota",
        expand=True,
    )
    list_column = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO, expand=True)

    def build_items() -> list[ft.Control]:
        items = storage.list_notes()
        if not items:
            return [ft.Text("Nenhum registro ainda.", color=ft.Colors.GREY_600)]

        controls: list[ft.Control] = []
        for item in items:
            note_id = item["id"]
            controls.append(
                ft.Card(
                    content=ft.ListTile(
                        title=ft.Text(item["title"]),
                        subtitle=ft.Text(item["created_at"], size=12),
                        trailing=ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE,
                            on_click=lambda _, nid=note_id: _remove(nid),
                        ),
                    )
                )
            )
        return controls

    def refresh_list() -> None:
        list_column.controls = build_items()
        if list_column.page is not None:
            list_column.update()

    def _add(_) -> None:
        if not title_input.value or not title_input.value.strip():
            return
        storage.add_note(title_input.value)
        title_input.value = ""
        if title_input.page is not None:
            title_input.update()
        refresh_list()
        on_changed()

    def _remove(note_id: int) -> None:
        storage.delete_note(note_id)
        refresh_list()
        on_changed()

    list_column.controls = build_items()

    return ft.Column(
        expand=True,
        spacing=12,
        controls=[
            ft.Row(
                controls=[
                    title_input,
                    ft.IconButton(icon=ft.Icons.ADD_CIRCLE, icon_size=36, on_click=_add),
                ]
            ),
            list_column,
        ],
    )


def build_settings_view(storage: LocalStorage, page: ft.Page) -> ft.Column:
    name_input = ft.TextField(
        label="Nome / identificação",
        value=storage.get_setting("owner_name", "Operador"),
    )
    dark_switch = ft.Switch(
        label="Tema escuro",
        value=storage.get_setting("dark_mode", "0") == "1",
    )

    def _save(_) -> None:
        storage.set_setting("owner_name", name_input.value or "Operador")
        storage.set_setting("dark_mode", "1" if dark_switch.value else "0")
        page.theme_mode = (
            ft.ThemeMode.DARK if dark_switch.value else ft.ThemeMode.LIGHT
        )
        snack = ft.SnackBar(ft.Text("Preferências salvas localmente."))
        if hasattr(page, "show_dialog"):
            page.show_dialog(snack)
        else:
            snack.open = True
            page.overlay.append(snack)
        page.update()

    return ft.Column(
        spacing=16,
        controls=[
            name_input,
            dark_switch,
            ft.FilledButton("Salvar preferências", on_click=_save),
            ft.Text(f"Banco SQLite: {storage.db_path}", size=11, color=ft.Colors.GREY_600),
        ],
    )
