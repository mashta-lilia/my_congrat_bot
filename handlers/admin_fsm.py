from aiogram import Router, F
from aiogram.types import (
    Message, 
    ReplyKeyboardMarkup, 
    KeyboardButton, 
    ReplyKeyboardRemove
)
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from .states import CongratFSM
from datetime import datetime
from database.methods import add_congratulation_task

router = Router()


@router.message(Command("create"))
async def cmd_create_congrat(message: Message, state: FSMContext, i18n):
    # Clear the FSM state while preserving locale
    await state.clear()
    await message.answer(i18n.get("step-1-choose"))
    await state.set_state(CongratFSM.choose_chat)

@router.message(CongratFSM.choose_chat)
async def process_chat_choice(message: Message, state: FSMContext, i18n):
    await state.update_data(target_chat=message.text)
    
    await message.answer(i18n.get("step-2-choose-user"))
    await state.set_state(CongratFSM.choose_user)



@router.message(CongratFSM.choose_user)
async def process_user_choice(message: Message, state: FSMContext, i18n):
    await state.update_data(target_user=message.text)
    await message.answer(i18n.get("step-3-reason"))
    await state.set_state(CongratFSM.input_reason)


@router.message(CongratFSM.input_reason)
async def process_reason_input(message: Message, state: FSMContext, i18n):
    await state.update_data(target_reason=message.text)
    

    await message.answer(i18n.get("step-4-style"))
    await state.set_state(CongratFSM.choose_style)


@router.message(CongratFSM.choose_style)
async def process_style_choice(message: Message, state: FSMContext, i18n):
    await state.update_data(target_style=message.text)
    await message.answer(i18n.get("step-5-template"))
    await state.set_state(CongratFSM.choose_template)

@router.message(CongratFSM.choose_template)
async def process_template_choice(message: Message, state: FSMContext, i18n):
    await state.update_data(target_template=message.text)
    
    await message.answer(i18n.get("step-6-photo"))
    await state.set_state(CongratFSM.input_photo)

@router.message(CongratFSM.input_photo)
async def process_photo_input(message: Message, state: FSMContext, i18n):
    if message.photo:
        # Берем самую большую версию фото
        photo_id = message.photo[-1].file_id
        await state.update_data(target_photo=photo_id)
    elif message.text and message.text.lower() in ['no', 'нет', '-', 'skip', 'ні', 'nein']:
        await state.update_data(target_photo=None)
    else:
        # Если прислали файл или стикер, или бред в тексте
        await message.answer(i18n.get("err-photo"))
        return # Выходим, состояние не меняем, пользователь пробует снова

    await message.answer(i18n.get("step-7-date"))
    await state.set_state(CongratFSM.choose_date)


@router.message(CongratFSM.choose_date)
async def process_date_choice(message: Message, state: FSMContext, i18n):
    await state.update_data(target_date=message.text)
    await message.answer(i18n.get("step-8-time", date=message.text))
    await state.set_state(CongratFSM.choose_time)


@router.message(CongratFSM.choose_time)
async def process_time_choice(message: Message, state: FSMContext, i18n):
    await state.update_data(target_time=message.text)
    
    data = await state.get_data()
    
    caption = i18n.get("summary-caption")
    confirm_q = i18n.get("summary-confirm")
    has_photo = "✅ Yes" if data.get('target_photo') else "❌ No"
    
    summary_text = (
        f"{caption}\n\n"
        f"💬 <b>Chat:</b> {data.get('target_chat')}\n"
        f"👤 <b>User:</b> {data.get('target_user')}\n"
        f"🎉 <b>Reason:</b> {data.get('target_reason')}\n"
        f"🎨 <b>Style:</b> {data.get('target_style')}\n"
        f"🖼 <b>Template:</b> {data.get('target_template')}\n"
        f"📸 <b>Photo:</b> {has_photo}\n"
        f"📅 <b>Date:</b> {data.get('target_date')}\n"
        f"⏰ <b>Time:</b> {data.get('target_time')}\n\n"
        f"{confirm_q}"
    )
    
    btn_yes_text = i18n.get("btn-confirm") 
    btn_no_text = i18n.get("btn-cancel")
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=btn_yes_text), KeyboardButton(text=btn_no_text)]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    
    # Если было фото, можно отправить его вместе с саммари (опционально)
    # Но для простоты оставим текст
    await message.answer(summary_text, reply_markup=keyboard)

    await state.set_state(CongratFSM.confirm)


@router.message(CongratFSM.confirm)
async def process_confirm(message: Message, state: FSMContext, i18n):
    btn_yes_text = i18n.get("btn-confirm")
    btn_no_text = i18n.get("btn-cancel")
    
    if message.text == btn_yes_text:
        data = await state.get_data()
        time_str = f"{data.get('target_date')} {data.get('target_time')}"

        try:
            send_dt = datetime.strptime(time_str, "%Y-%m-%d %H:%M")
            success, result_text = await add_congratulation_task(
                chat_id=message.chat.id, #СЮда надо айди чата куда отправлять
                target_name=data.get('target_user'),
                send_dt=send_dt
            )
            await message.answer(result_text, reply_markup=ReplyKeyboardRemove())
        except ValueError:
            await message.answer("Error: Wrong fortmat date/time. Need YYYY-MM-DD HH:MM")
        
        await state.clear()

    elif message.text == btn_no_text:
        await message.answer("Decline", reply_markup=ReplyKeyboardRemove())
        await state.clear()
    
    else:
        await message.answer(i18n.get("summary-confirm"))
        
