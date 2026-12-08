from discord.ui import Container, LayoutView, TextDisplay

from secretsantabot.ui.components import Colors, InfoContainer


def build_error_view(err: Exception | str) -> LayoutView:
    view = LayoutView()
    error_container = Container(accent_color=Colors.ERROR)
    error_container.add_item(TextDisplay("## Command Failed"))
    error_container.add_item(TextDisplay(str(err)))
    view.add_item(error_container)
    return view

def build_info_view(title: str, info: str):
    view = LayoutView()
    view.add_item(InfoContainer(title, info))
    return view