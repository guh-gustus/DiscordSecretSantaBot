from discord.ui import Container, LayoutView, TextDisplay

from secretsantabot.ui.components import Colors, InfoContainer


def build_error_view(err: Exception | str) -> LayoutView:
    """Build a view displaying a command error message.

    :param err: Exception or message text to display.
    :type err: Exception | str
    :return: LayoutView styled with error accent color.
    :rtype: LayoutView
    """
    view = LayoutView()
    error_container = Container(accent_color=Colors.ERROR)
    error_container.add_item(TextDisplay("## Command Failed"))
    error_container.add_item(TextDisplay(str(err)))
    view.add_item(error_container)
    return view

def build_info_view(title: str, info: str):
    """Build a view containing a single informational container.

    :param title: Heading text for the container.
    :type title: str
    :param info: Body text for the container.
    :type info: str
    :return: LayoutView wrapping an :class:`InfoContainer`.
    :rtype: LayoutView
    """
    view = LayoutView()
    view.add_item(InfoContainer(title, info))
    return view