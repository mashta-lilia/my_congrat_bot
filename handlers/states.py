from aiogram.fsm.state import State, StatesGroup

class CongratFSM(StatesGroup):
    choosing_language = State()
    choose_chat = State()     # Шаг 1
    choose_user = State()     # Шаг 2 
    input_reason = State()    # Шаг 3
    choose_style = State()    # Шаг 4
    custom_style = State() 
    choose_template = State() # Шаг 5
    input_photo = State()     # Шаг 6
    choose_date = State()     # Шаг 7
    choose_time = State()     # Шаг 8
    confirm = State()         # Финал