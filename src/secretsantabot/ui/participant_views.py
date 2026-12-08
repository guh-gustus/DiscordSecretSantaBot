import discord
from discord.ui import Container, LayoutView, Section, Separator, TextDisplay, Thumbnail

from secretsantabot.core.models import Participant
from secretsantabot.services.event_data import get_mention
from secretsantabot.ui.components import Colors, InfoContainer, RulesContainer
from secretsantabot.ui.utility_views import build_info_view


def build_assignment_view(
    recipient: Participant, pfp_url: str
) -> LayoutView:
    view = LayoutView()

    view.add_item(
        TextDisplay(
            "# 🎁 Assignments Have Been Drawn...\n"
            "## You will be giving *this* person a gift..."
        )
    )

    view.add_item(Separator(visible=True, spacing=discord.SeparatorSpacing.small))

    recipient_container = Container(
        accent_colour=Colors.GREEN,
        spoiler=True,
    )

    request = str(recipient.request)

    recipient_container.add_item(
        Section(
            TextDisplay(f"# {get_mention(recipient)}\n## Here's what they requested:"),
            TextDisplay(request),
            accessory=Thumbnail(pfp_url),
        )
    )
    view.add_item(recipient_container)

    view.add_item(Separator(visible=True, spacing=discord.SeparatorSpacing.small))
    view.add_item(RulesContainer())

    return view


def build_withdraw_view() -> LayoutView:
    view = LayoutView()
    view.add_item(
        InfoContainer(
            title="Withdrawal Successful",
            info="You are no longer a participant. You will not recieve an assignment, "
            "and your private channel is deleted. If you wish to rejoin, use the `signup` command!",
        )
    )
    return view


def build_signup_view(channel_jump_url: str) -> LayoutView:
    view = LayoutView()
    signup_container = InfoContainer(
        title="Sign Up Successful",
        info="You are now a participant! You will recieve an assignment in "
        f"your own private channel ({channel_jump_url}) When a host starts an event!\n"
        "If you wish to withdraw, use the `withdraw` command.",
    )
    signup_container.accent_color = Colors.GREEN
    view.add_item(signup_container)
    return view


def build_communication_view(
    salutation: str, communication: str
) -> LayoutView:
    return build_info_view(salutation, communication)