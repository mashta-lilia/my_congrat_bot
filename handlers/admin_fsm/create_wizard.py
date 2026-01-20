from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, KeyboardButtonRequestChat, KeyboardButtonRequestUsers
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from aiogram.enums import ChatMemberStatus 
from aiogram_calendar import SimpleCalendar 

from handlers.states import CongratFSM
from .utils import make_back_keyboard, is_back_button, LOCALE_MAP, LocalizedText
from database.methods import get_chat_language
from services.logger import save

router = Router()

# ==========================================
#              HELPER FUNCTIONS
# ==========================================

async def show_style_selection(message: Message, state: FSMContext, i18n):
    btn_funny = KeyboardButton(text=i18n.get("btn-funny"))
    btn_formal = KeyboardButton(text=i18n.get("btn-formal"))
    btn_heartfelt = KeyboardButton(text=i18n.get("btn-heartfelt"))
    btn_custom = KeyboardButton(text=i18n.get("btn-custom"))
    btn_back = KeyboardButton(text=i18n.get("btn-back"))

    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [btn_funny, btn_formal],
            [btn_heartfelt, btn_custom],
            [btn_back]
        ],
        resize_keyboard=True,
        one_time_keyboard=True 
    )

    await message.answer(i18n.get("step-4-style"), reply_markup=keyboard)
    await state.set_state(CongratFSM.choose_style)


async def prompt_template_choice(message: Message, i18n, state: FSMContext):
    btn_balloons = KeyboardButton(text=i18n.get("btn-balloons"))
    btn_cake = KeyboardButton(text=i18n.get("btn-cake"))
    btn_space = KeyboardButton(text=i18n.get("btn-space"))
    btn_neutral = KeyboardButton(text=i18n.get("btn-neutral"))
    btn_back = KeyboardButton(text=i18n.get("btn-back"))

    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [btn_balloons, btn_cake],
            [btn_space, btn_neutral],
            [btn_back]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await message.answer(i18n.get("step-5-template"), reply_markup=keyboard)
    await state.set_state(CongratFSM.choose_template)


# ==========================================
#            STEP 0: START WIZARD
# ==========================================

@router.message(Command("create"))
@router.message(LocalizedText("create"))
async def cmd_create_congrat(message: Message, state: FSMContext, i18n):
    save(f"ВИЗАРД_СТАРТ: Пользователь {message.from_user.id} начал создание поздравления")
    
    data = await state.get_data()
    current_locale = data.get("locale") or "en"
    if not isinstance(current_locale, str):
        current_locale = "en"

    await state.clear()
    await state.update_data(locale=current_locale)
    
    btn_request = KeyboardButton(
        text=i18n.get("btn-choose-group"), 
        request_chat=KeyboardButtonRequestChat(
            request_id=1,
            chat_is_channel=False, 
            bot_is_member=True     
        )
    )
    btn_back = KeyboardButton(text=i18n.get("btn-back"))
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[btn_request], [btn_back]],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    
    await message.answer(i18n.get("step-1-choose"), reply_markup=keyboard)
    await state.set_state(CongratFSM.choose_chat)


# ==========================================
#            STEP 1: CHOOSE CHAT
# ==========================================

@router.message(CongratFSM.choose_chat, F.chat_shared)
async def process_chat_choice(message: Message, state: FSMContext, i18n):
    err_no_access = i18n.get("err-bot-no-access")
    
    if not message.chat_shared:
        save(f"ВИЗАРД_ОШИБКА: Нет chat_shared в сообщении от {message.from_user.id}")
        await message.answer(err_no_access)
        return
    
    shared_chat_id = message.chat_shared.chat_id
    save(f"ВИЗАРД: Пользователь выбрал чат ID {shared_chat_id}")
    
    try:
        if not message.bot:
            await message.answer(err_no_access)
            return
            
        bot_member = await message.bot.get_chat_member(
            chat_id=shared_chat_id, 
            user_id=message.bot.id
        )
        
        if bot_member.status in [ChatMemberStatus.LEFT, ChatMemberStatus.KICKED]:
            save(f"ВИЗАРД_ОШИБКА: Бот не состоит в чате {shared_chat_id} (Status: {bot_member.status})")
            await message.answer(i18n.get("err-bot-not-in-chat"))
            return

    except Exception as e:
        save(f"ВИЗАРД_ОШИБКА: Не удалось проверить права бота в чате {shared_chat_id}: {e}")
        await message.answer(err_no_access)
        return

    target_chat_title = i18n.get("default-group-name")
    try:
        chat_info = await message.bot.get_chat(shared_chat_id)
        target_chat_title = chat_info.title
    except Exception:
        pass

    await state.update_data(target_chat_id=shared_chat_id)
    await state.update_data(target_chat=target_chat_title) 
    
    btn_select_user = KeyboardButton(
        text=i18n.get("btn-choose-user"), 
        request_users=KeyboardButtonRequestUsers(
            request_id=2, 
            user_is_bot=False,
            request_name=True 
        )
    )
    btn_back = KeyboardButton(text=i18n.get("btn-back"))

    keyboard = ReplyKeyboardMarkup(
        keyboard=[[btn_select_user], [btn_back]],
        resize_keyboard=True,
        one_time_keyboard=True,
        input_field_placeholder=i18n.get("placeholder-select-user") 
    )
    
    await message.answer(i18n.get("step-2-choose-user"), reply_markup=keyboard)
    await state.set_state(CongratFSM.choose_user)


@router.message(CongratFSM.choose_chat)
async def process_chat_choice_invalid(message: Message, i18n):
    if is_back_button(message.text, i18n):
        return 

    try:
        await message.delete()
    except:
        pass

    await message.answer(i18n.get("err-use-buttons"))


# ==========================================
#            STEP 2: CHOOSE USER
# ==========================================

@router.message(CongratFSM.choose_user, F.users_shared)
async def process_user_choice_button(message: Message, state: FSMContext, i18n):
    if not message.users_shared or not message.users_shared.users:
        save(f"ВИЗАРД_ОШИБКА: Пустой список пользователей от {message.from_user.id}")
        await message.answer(i18n.get("err-user-selection")) 
        return

    selected_user = message.users_shared.users[0]
    user_id = selected_user.user_id

    data = await state.get_data()
    target_chat_id = data.get('target_chat_id')
    user_name = "User"

    try:
        if message.bot and target_chat_id:
            member_info = await message.bot.get_chat_member(chat_id=target_chat_id, user_id=user_id)
            user_name = member_info.user.full_name
        else:
            user_name = f"User (ID: {user_id})"
    except Exception as e:
        save(f"ВИЗАРД_ПРЕДУПРЕЖДЕНИЕ: Не удалось получить имя юзера {user_id}: {e}")
        user_name = f"User (ID: {user_id})"

    save(f"ВИЗАРД: Выбран получатель {user_name} (ID: {user_id})")
    await state.update_data(target_user=user_name)
    
    await message.answer(
        f"✅ Обрано: {user_name}\n\n{i18n.get('step-3-reason')}", 
        reply_markup=make_back_keyboard(i18n)
    )
    await state.set_state(CongratFSM.input_reason)


@router.message(CongratFSM.choose_user, F.text)
async def process_user_choice_text(message: Message, state: FSMContext, i18n):
    if is_back_button(message.text, i18n):
        return 

    text = message.text.strip() if message.text else ""
    
    if len(text) < 2:
        await message.answer("⚠️ Ім'я занадто коротке.")
        return

    await state.update_data(target_user=text)
    
    await message.answer(
        f"✅ Введено: {text}\n\n{i18n.get('step-3-reason')}", 
        reply_markup=make_back_keyboard(i18n)
    )
    await state.set_state(CongratFSM.input_reason)


# ==========================================
#            STEP 3: INPUT REASON
# ==========================================

@router.message(CongratFSM.input_reason)
async def process_reason_input(message: Message, state: FSMContext, i18n):
    if is_back_button(message.text, i18n): 
        btn_select_user = KeyboardButton(
            text=i18n.get("btn-choose-user"), 
            request_users=KeyboardButtonRequestUsers(
                request_id=2, 
                user_is_bot=False,
                request_name=True 
            )
        )
        btn_back = KeyboardButton(text=i18n.get("btn-back"))

        keyboard = ReplyKeyboardMarkup(
            keyboard=[[btn_select_user], [btn_back]],
            resize_keyboard=True,
            one_time_keyboard=True,
            input_field_placeholder=i18n.get("placeholder-select-user") 
        )

        await message.answer(i18n.get("step-2-choose-user"), reply_markup=keyboard)
        await state.set_state(CongratFSM.choose_user)
        return

    save(f"ВИЗАРД: Причина поздравления введена: {message.text[:20]}...")
    await state.update_data(target_reason=message.text)
    
    await show_style_selection(message, state, i18n)


# ==========================================
#            STEP 4: CHOOSE STYLE
# ==========================================

@router.message(CongratFSM.choose_style)
async def process_style_choice(message: Message, state: FSMContext, i18n):
    text = message.text
    
    if is_back_button(text, i18n):
        await message.answer(i18n.get("step-3-reason"), reply_markup=make_back_keyboard(i18n))
        await state.set_state(CongratFSM.input_reason)
        return

    if text == i18n.get("btn-custom"):
        await message.answer(
            i18n.get("step-4-custom-prompt"),
            reply_markup=make_back_keyboard(i18n)
        )
        await state.set_state(CongratFSM.custom_style)
        return

    allowed_styles = [
        i18n.get("btn-funny"), 
        i18n.get("btn-formal"), 
        i18n.get("btn-heartfelt")
    ]

    if text not in allowed_styles:
        await message.answer(i18n.get("err-use-buttons"))
        return

    await state.update_data(target_style=text)
    await prompt_template_choice(message, i18n, state)


# ==========================================
#         STEP 4.5: CUSTOM STYLE (OPTIONAL)
# ==========================================

@router.message(CongratFSM.custom_style)
async def process_custom_style_input(message: Message, state: FSMContext, i18n):
    if is_back_button(message.text, i18n):
        await show_style_selection(message, state, i18n)
        return

    save("ВИЗАРД: Пользователь ввел свой стиль")
    await state.update_data(target_style=message.text)
    
    await prompt_template_choice(message, i18n, state)


# ==========================================
#            STEP 5: CHOOSE TEMPLATE
# ==========================================

@router.message(CongratFSM.choose_template)
async def process_template_choice(message: Message, state: FSMContext, i18n):
    text = message.text

    if is_back_button(text, i18n):
        await show_style_selection(message, state, i18n)
        return

    allowed_templates = [
        i18n.get("btn-balloons"),
        i18n.get("btn-cake"),
        i18n.get("btn-space"),
        i18n.get("btn-neutral")
    ]

    if text not in allowed_templates:
        await message.answer(i18n.get("err-use-buttons"))
        return

    await state.update_data(target_template=text)

    await message.answer(i18n.get("step-6-photo"), reply_markup=make_back_keyboard(i18n))
    await state.set_state(CongratFSM.input_photo)


# ==========================================
#            STEP 6: INPUT PHOTO
# ==========================================

@router.message(CongratFSM.input_photo)
async def process_photo_input(message: Message, state: FSMContext, i18n):
    if message.photo:
        photo_id = message.photo[-1].file_id
        await state.update_data(target_photo=photo_id)
        feedback_text = i18n.get("feedback-photo-saved")
    elif message.text and message.text.lower() in ['no', 'нет', '-', 'skip', 'ні', 'nein']:
        await state.update_data(target_photo=None)
        feedback_text = i18n.get("feedback-photo-skipped")
    else:
        if is_back_button(message.text, i18n): 
            await prompt_template_choice(message, i18n, state)
            return 
        await message.answer(i18n.get("err-photo"))
        return

    data = await state.get_data()
    short_lang = data.get("locale", "en")
    system_locale = LOCALE_MAP.get(short_lang, "en_US.UTF-8")

    try:
        calendar = SimpleCalendar(locale=system_locale, show_alerts=True)
        markup = await calendar.start_calendar()
    except Exception as e:
        save(f"ОШИБКА ЛОКАЛИ ККАЛЕНДАРЯ: {e}, используется дефолтная")
        calendar = SimpleCalendar(locale="en_US.UTF-8", show_alerts=True)
        markup = await calendar.start_calendar()
    
    await message.answer(feedback_text, reply_markup=make_back_keyboard(i18n))
    
    await message.answer(i18n.get("step-7-date"), reply_markup=markup)

    await state.set_state(CongratFSM.choose_date)