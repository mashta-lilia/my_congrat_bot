from fluent_compiler.bundle import FluentBundle
from fluentogram import FluentTranslator, TranslatorHub

def create_translator_hub():
    translator_hub = TranslatorHub(
        {
            "ua": ("ua", "en"),
            "en": ("en", "ua"),
            "de": ("de", "en"),
        },
        [
            FluentTranslator(
                locale="ua",  
                translator=FluentBundle.from_files(
                    "uk-UA",  
                    filenames=["locales/ua/messages.ftl"] 
                )
            ),
            
            FluentTranslator(
                locale="en",
                translator=FluentBundle.from_files(
                    "en-US",
                    filenames=["locales/en/messages.ftl"]
                )
            ),
            FluentTranslator(
                locale="de",
                translator=FluentBundle.from_files(
                    "de-DE",
                    filenames=["locales/de/messages.ftl"]
                )
            ),
        ],
    )
    return translator_hub