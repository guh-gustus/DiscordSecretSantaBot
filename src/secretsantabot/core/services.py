from copy import deepcopy
from random import shuffle

from .exceptions import RegistrationError
from .models import EventState, GuildEvent, Participant


def register_participant(event: GuildEvent, participant: Participant) -> None:    
    if event.state != EventState.REGISTRATION_OPEN:
        raise RegistrationError("Could not register, event registration is not open.")
    if participant.user_id in event.participants:
        raise RegistrationError("Could not register, already registered.")

    event.participants[participant.user_id] = participant

def unregister_participant(event: GuildEvent, participant: Participant) -> None:
    if event.state != EventState.REGISTRATION_OPEN:
        raise RegistrationError("Could not unregister, event registration is not open.")
    
    if participant.user_id not in event.participants:
        raise RegistrationError("Could not unregister, user was not registered.")
    
    event.participants.pop(participant.user_id)

def assign_participants(event: GuildEvent) -> dict[int, Participant]:

        participant_ids = list(event.participants.keys())
        shuffle(participant_ids)
        assigned_participants = deepcopy(event.participants)


        for i, current_id in enumerate(participant_ids):
            assigned_participants[current_id].recipient_id = participant_ids[(i+1)%len(participant_ids)]
            assigned_participants[participant_ids[(i+1)%len(participant_ids)]].santa_id = current_id
        
        return assigned_participants