from secretsantabot.core.exceptions import CommandError
from secretsantabot.core.models import EventState, GuildEvent, Participant


def register_participant(event: GuildEvent, participant: Participant) -> None:    
    if event.state != EventState.REGISTRATION_OPEN:
        raise CommandError("Could not register, event registration is not open.")
    if participant.user_id in event.participants:
        raise CommandError("Could not register, already registered.")

    event.participants[participant.user_id] = participant

def unregister_participant(event: GuildEvent, participant_id: int) -> Participant:

    if event.state != EventState.REGISTRATION_OPEN:
        raise CommandError("Could not unregister, event registration is not open.")
    
    if participant_id not in event.participants:
        raise CommandError("Could not unregister, user was not registered.")
    participant = event.participants[participant_id]
    event.participants.pop(participant_id)
    return participant