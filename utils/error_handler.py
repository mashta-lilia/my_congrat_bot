import logging
import traceback
import html
import json
from aiogram import Router, Bot
from aiogram.types import ErrorEvent, BufferedInputFile
from aiogram.utils.markdown import hbold, hcode
from config import ADMIN_IDS 

router = Router()

@router.errors()
async def global_error_handler(event: ErrorEvent, bot: Bot):
    exception = event.exception
    tb_list = traceback.format_exception(type(exception), exception, exception.__traceback__)
    tb_string = "".join(tb_list)
    
    logging.error(f"Error caught: {exception}", exc_info=True)

    update_dict = event.update.model_dump(exclude_none=True) if event.update else {}
    update_json = json.dumps(update_dict, indent=2, ensure_ascii=False)
    
    if len(update_json) > 1000:
        update_json = update_json[:1000] + "... (truncated)"

    error_message = (
        f"🚨 EXCEPTION\n"
        f"Тип: {hcode(type(exception).__name__)}\n"
        f"Сообщение: {hcode(str(exception))}\n\n"
        f"👤 User Info:\n"
        f"{hcode(update_json)}"
    )

    
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(
                chat_id=admin_id, 
                text=error_message, 
                parse_mode="HTML"
            )
            file = BufferedInputFile(
                tb_string.encode("utf-8"), 
                filename="traceback.txt"
            )
            await bot.send_document(chat_id=admin_id, document=file, caption="📄 Полный лог ошибки")
            
        except Exception as e:
            logging.error(f"Failed to send error report to {admin_id}: {e}")