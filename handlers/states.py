from aiogram.fsm.state import StatesGroup, State

class CongratsStates(StatesGroup):
    select_chat = State()

    input_name = State()
    input_reason = State()

    select_style = State()
    select_template = State()
    input_photo = State()

    input_time = State()

    confirm = State()