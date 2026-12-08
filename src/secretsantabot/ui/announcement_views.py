from discord.ui import LayoutView, TextDisplay

from secretsantabot.ui.components import RulesContainer


def build_event_start_view(participant_role_id: int) -> LayoutView:
    """Build the announcement view notifying participants that the event has started.

    :param participant_role_id: Discord role ID pinged in the announcement.
    :type participant_role_id: int
    :return: Announcement view including the Secret Santa rules container.
    :rtype: LayoutView
    """
    view = LayoutView()
    view.add_item(
    TextDisplay(
        "# 🎁 Secret Santa Event Has Begun!\n"
        f"## <@&{participant_role_id}>, check your private channels for your assignments! The rules are there too, but it doesn't hurt to say them again:"
    ))
    view.add_item(RulesContainer())
    return view

def build_event_end_view(participant_role_id: int) -> LayoutView:
    """Build the announcement view notifying participants that the event has ended.

    :param participant_role_id: Discord role ID pinged in the announcement.
    :type participant_role_id: int
    :return: Announcement view marking the end of the event.
    :rtype: LayoutView
    """
    view = LayoutView()
    view.add_item(
    TextDisplay(
        "# 🎁 Secret Santa Event Has Ended!\n"
        f"## <@&{participant_role_id}>, Thank you for participating, please exchange gifts if you haven't already!"
    ))
    return view