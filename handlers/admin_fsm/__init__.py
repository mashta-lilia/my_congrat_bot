from aiogram import Router
from services.logger import save

admin_fsm_router = Router()

try:
    from .navigation import router as nav_router
    from .create_wizard import router as create_router
    from .date_time import router as dt_router
    from .management import router as mgmt_router

    admin_fsm_router.include_router(nav_router)
    admin_fsm_router.include_router(create_router)
    admin_fsm_router.include_router(dt_router)
    admin_fsm_router.include_router(mgmt_router)

    save("СИСТЕМА: Роутеры админ-панели (FSM) успешно загружены")

except ImportError as e:
    save(f"КРИТИЧЕСКАЯ ОШИБКА ИМПОРТА (init.py): {e}")
    raise e