from aiogram import Router, F
from aiogram.enums import ChatType
from .navigation import router as nav_router
from .create_wizard import router as create_router
from .date_time import router as dt_router
from .management import router as mgmt_router

admin_fsm_router = Router()

admin_fsm_router.message.filter(F.chat.type == ChatType.PRIVATE)
admin_fsm_router.callback_query.filter(F.chat.type == ChatType.PRIVATE)

admin_fsm_router.include_router(nav_router)
admin_fsm_router.include_router(create_router)
admin_fsm_router.include_router(dt_router)
admin_fsm_router.include_router(mgmt_router)