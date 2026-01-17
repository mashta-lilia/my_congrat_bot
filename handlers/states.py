from aiogram.fsm.state import State, StatesGroup

class CongratFSM(StatesGroup):
    choosing_language = State()
    choose_chat = State()
    choose_user = State()
    input_reason = State()
    choose_style = State()
    custom_style = State()
    choose_template = State()
    input_photo = State()
    choose_date = State()
    choose_time = State()
    adding_description = State() 
    confirm = State()
    wait_for_ai_approval = State()