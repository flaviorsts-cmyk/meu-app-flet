from __future__ import annotations

import flet as ft
from storage import LocalStorage
from views import build_home_view, build_notes_view, build_settings_view

ROUTES = ["/", "/notes", "/settings"]


def main(page: ft.Page) -> None:
    storage = LocalStorage()
    current_route = "/"

    page.title = "Esqueleto Mobile Flet"
    page.theme_mode = (
        ft.ThemeMode.DARK
        if storage.get_setting("dark_mode", "0") == "1"
        else ft.ThemeMode.LIGHT
    )

    def render_route(route: str) -> None:
        nonlocal current_route
        current_route = route if route in ROUTES else "/"
        selected_index = ROUTES.index(current_route)

        if current_route == "/notes":
            title = "Registros"
            body = build_notes_view(storage, on_changed=lambda: None)
        elif current_route == "/settings":
            title = "Ajustes"
            body = build_settings_view(storage, page)
        else:
            title = "Início"
            body = build_home_view(storage, go_to_notes=lambda: render_route("/notes"))

        def on_nav_change(e: ft.ControlEvent) -> None:
            idx = e.control.selected_index
            if idx is not None and 0 <= idx < len(ROUTES):
                render_route(ROUTES[idx])

        nav_bar = ft.NavigationBar(
            selected_index=selected_index,
            on_change=on_nav_change,
            destinations=[
                ft.NavigationBarDestination(
                    icon=ft.Icons.HOME_OUTLINED,
                    selected_icon=ft.Icons.HOME,
                    label="Início",
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.LIST_ALT_OUTLINED,
                    selected_icon=ft.Icons.LIST_ALT,
                    label="Registros",
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.SETTINGS_OUTLINED,
                    selected_icon=ft.Icons.SETTINGS,
                    label="Ajustes",
                ),
            ],
        )

        page.views.clear()
        page.views.append(
            ft.View(
                route=current_route,
                appbar=ft.AppBar(title=ft.Text(title)),
                navigation_bar=nav_bar,
                padding=16,
                controls=[ft.SafeArea(expand=True, content=body)],
            )
        )
        page.update()

    def view_pop(view: ft.ViewPopEvent) -> None:
        if len(page.views) > 1:
            page.views.pop()
            top_view = page.views[-1]
            render_route(top_view.route or "/")

    page.on_view_pop = view_pop
    render_route("/")


if __name__ == "__main__":
    if hasattr(ft, "run"):
        ft.run(main)
    else:
        ft.app(target=main)
