from discord.ui import LayoutView, TextDisplay

from secretsantabot.ui.components import RulesContainer


def build_event_start_view(participant_role_id: int) -> LayoutView:
    view = LayoutView()
    view.add_item(
    TextDisplay(
        "# 🎁 Secret Santa Event Has Begun!\n"
        f"## <@&{participant_role_id}>, check your private channels for your assignments! The rules are there too, but it doesn't hurt to say them again:"
    ))
    view.add_item(RulesContainer())
    return view

def build_event_end_view(participant_role_id: int) -> LayoutView:
    view = LayoutView()
    view.add_item(
    TextDisplay(
        "# 🎁 Secret Santa Event Has Ended!\n"
        f"## <@&{participant_role_id}>, Thank you for participating, please exchange gifts if you haven't already!"
    ))
    return view