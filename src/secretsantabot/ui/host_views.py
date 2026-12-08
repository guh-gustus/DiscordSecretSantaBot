from discord.ui import LayoutView

from secretsantabot.core.models import Participant
from secretsantabot.services.event_data import get_mention
from secretsantabot.ui.components import Colors, InfoContainer
from secretsantabot.ui.utility_views import build_info_view


def build_assignment_list_view(assignments: list[tuple[Participant, Participant]]|None = None) -> LayoutView:
    """Build a view summarizing generated Secret Santa assignments.

    :param assignments: Optional list of ``(santa, recipient)`` pairs to list, defaults to None.
    :type assignments: list[tuple[Participant, Participant]] | None, optional
    :return: LayoutView containing the assignment summary container.
    :rtype: LayoutView
    """
    view = LayoutView()
    final_desc = ""
    if assignments is not None:
        for santa, recipient in assignments:
            final_desc += f"{get_mention(santa)} :gift: :arrow_right: {get_mention(recipient)}\n"
    view.add_item(InfoContainer(
        title="Assignments Generated",
        info=final_desc.rstrip()
    ))
    return view

def build_test_pings_view(desc: str, all_pings_worked: bool = True) -> LayoutView:
    """Build a view reporting the results of testing participant private channel pings.

    :param desc: Formatted summary lines describing per-participant ping results.
    :type desc: str
    :param all_pings_worked: Whether all pings succeeded, controlling title and accent color, defaults to True.
    :type all_pings_worked: bool, optional
    :return: LayoutView summarizing the ping test results.
    :rtype: LayoutView
    """
    view = LayoutView()
    color = Colors.SUCCESS if all_pings_worked else Colors.ERROR
    title = "All Pings Sucessful" if all_pings_worked else "Some Pings Failed"
    pings_container = InfoContainer(title, desc)
    pings_container.accent_color = color
    view.add_item(pings_container)
    
    return view

def build_config_view(role_mention: str, channel_jump_url: str, channel_category_name: str|None = None) -> LayoutView:
    """Build a view confirming the server's Secret Santa configuration.

    :param role_mention: Mention string for the configured participant role.
    :type role_mention: str
    :param channel_jump_url: Jump URL for the configured announcement channel.
    :type channel_jump_url: str
    :param channel_category_name: Name of the private channel category, if set, defaults to None.
    :type channel_category_name: str | None, optional
    :return: LayoutView displaying the saved configuration details.
    :rtype: LayoutView
    """
    info = (
    f"Participant Role Set: {role_mention}"
    f"\nAnnouncement Channel Set: {channel_jump_url}")
    if channel_category_name is not None:
        info += f"\nPrivate Channel Category: {channel_category_name}"
    
    return build_info_view("Guild Configured", info)