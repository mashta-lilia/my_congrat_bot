from fluentogram import FluentTranslator, TranslatorHub
from fluent_compiler.bundle import FluentBundle

# Эта функция создаст "Хаб" переводов
def create_translator_hub():
    # 1. Загружаем английский
    translator_en = FluentTranslator(
        locale="en",
        translator=FluentBundle.from_files("en-US", filenames=["locales/en/messages.ftl"])
    )
    
    # 2. Загружаем украинский
    translator_ua = FluentTranslator(
        locale="ua",
        translator=FluentBundle.from_files("uk-UA", filenames=["locales/ua/messages.ftl"])
    )
    
    # 3. Загружаем немецкий (если есть)
    translator_dt = FluentTranslator(
        locale="dt",
        translator=FluentBundle.from_files("de-DE", filenames=["locales/de/messages.ftl"])
    )

    # 4. Собираем всё в Хаб. 
    # root_locale="en" значит, что если перевода нет на UA, бот возьмет EN.
    hub = TranslatorHub(
        {"ua": ("ua", "en"), "dt": ("dt", "en"), "en": ("en",)},
        [translator_ua, translator_dt, translator_en],
        root_locale="en"
    )
    return hub