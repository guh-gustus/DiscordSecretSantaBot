from secretsantabot.core.exceptions import CommandError
from secretsantabot.core.models import EventState, GuildEvent, Participant


def register_participant(event: GuildEvent, participant: Participant) -> None:
    """Register a participant for a guild event while registration is open.

    :param event: Guild event to register the participant in.
    :type event: GuildEvent
    :param participant: Participant record to add.
    :type participant: Participant
    :raises CommandError: If registration is not open or the user is already registered.
    """
    if event.state != EventState.REGISTRATION_OPEN:
        raise CommandError("Could not register, event registration is not open.")
    if participant.user_id in event.participants:
        raise CommandError("Could not register, already registered.")

    event.participants[participant.user_id] = participant

def unregister_participant(event: GuildEvent, participant_id: int) -> Participant:
    """Remove and return a registered participant while registration is open.

    :param event: Guild event to remove the participant from.
    :type event: GuildEvent
    :param participant_id: Discord user ID of the participant to remove.
    :type participant_id: int
    :return: The removed participant record.
    :rtype: Participant
    :raises CommandError: If registration is not open or the user is not registered.
    """
    if event.state != EventState.REGISTRATION_OPEN:
        raise CommandError("Could not unregister, event registration is not open.")
    
    if participant_id not in event.participants:
        raise CommandError("Could not unregister, user was not registered.")
    participant = event.participants[participant_id]
    event.participants.pop(participant_id)
    return participant