from enum import IntEnum

from discord.ui import Container, TextDisplay


class Colors(IntEnum):
    """Hex color constants used for Discord UI container accents."""

    RED = 0xf52565
    GREEN = 0x58c482
    BLUE = 0x346eeb
    INFO = BLUE
    ERROR = RED
    SUCCESS = GREEN



class InfoContainer(Container):
    """Reusable Discord UI container displaying a titled informational block."""

    def __init__(self, title:str, info:str):
        """Initialize the container with a title heading and body text.

        :param title: Heading text displayed at the top of the container.
        :type title: str
        :param info: Body text displayed below the heading.
        :type info: str
        """
        super().__init__(accent_colour=Colors.INFO)
        self.add_item(TextDisplay(f"## {title}"))
        self.add_item(TextDisplay(info))

class RulesContainer(InfoContainer):
    """Informational container pre-populated with the Secret Santa rules."""

    RULES_TITLE = "How Secret Santa Works:"
    RULES_TEXT = (
        "- You will be giving this person a gift. They don't know you're their santa\n"
        "-# (That's why it's secret!)\n"
        "- If they didn't request anything, if they were too vague, or if you just want to ask a question, use `/ask`!\n"
        "- To talk to your santa, use `/respond` (You don't need to be asked first to do this)\n"
        "- Do **not** tell **anyone** in the event who your recipient\n"
        "- Do **not** leave the server without speaking to an event host\n"
        "- If you have any problems, concerns, or questions, talk to an event host!\n"
        "## Most importantly...\n"
        "# HAVE FUN!"
    )
    def __init__(self):
        """Initialize the container with the default rules title and body text."""
        super().__init__(self.RULES_TITLE, self.RULES_TEXT)

