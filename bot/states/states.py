"""FSM states for the DUOVEL bot."""
from aiogram.fsm.state import State, StatesGroup


class LanguageSelection(StatesGroup):
    choosing = State()


class SearchState(StatesGroup):
    waiting_for_query = State()


class ContactState(StatesGroup):
    waiting_for_message = State()
