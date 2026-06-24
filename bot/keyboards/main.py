"""Keyboard builders for the DUOVEL bot."""
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    WebAppInfo,
)

from config import settings
from locales.strings import t


def main_menu_keyboard(language: str = "en") -> ReplyKeyboardMarkup:
    """Main menu reply keyboard."""
    mini_app_url = settings.mini_app_url or f"https://t.me/{settings.telegram_bot_username}"
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(
                    text=t("btn_open_app", language),
                    web_app=WebAppInfo(url=mini_app_url) if settings.mini_app_url else None,
                )
            ],
            [
                KeyboardButton(text=t("btn_favorites", language)),
                KeyboardButton(text=t("btn_profile", language)),
            ],
            [
                KeyboardButton(text=t("btn_settings", language)),
                KeyboardButton(text=t("btn_contact", language)),
            ],
        ],
        resize_keyboard=True,
        input_field_placeholder="Search places...",
    )


def language_keyboard() -> InlineKeyboardMarkup:
    """Language selection inline keyboard."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="lang:uz"),
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
                InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en"),
            ]
        ]
    )


def settings_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """Settings inline keyboard."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t("btn_change_language", language), callback_data="settings:language")],
        ]
    )


def open_app_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """Open mini app inline keyboard."""
    mini_app_url = settings.mini_app_url or f"https://t.me/{settings.telegram_bot_username}"
    buttons = []
    if settings.mini_app_url:
        buttons.append([
            InlineKeyboardButton(
                text=t("btn_open_app", language),
                web_app=WebAppInfo(url=mini_app_url),
            )
        ])
    else:
        buttons.append([
            InlineKeyboardButton(text=t("btn_open_app", language), url=mini_app_url)
        ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def place_keyboard(place_slug: str, language: str = "en") -> InlineKeyboardMarkup:
    """View place details keyboard."""
    mini_app_url = settings.mini_app_url
    if mini_app_url:
        url = f"{mini_app_url}/places/{place_slug}"
        btn = InlineKeyboardButton(
            text="🗺 View on DUOVEL",
            web_app=WebAppInfo(url=url),
        )
    else:
        btn = InlineKeyboardButton(text="🗺 View on DUOVEL", callback_data=f"place:{place_slug}")
    return InlineKeyboardMarkup(inline_keyboard=[[btn]])
