"""Command handlers for the DUOVEL bot."""
import logging
from datetime import datetime

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from keyboards.main import (
    language_keyboard,
    main_menu_keyboard,
    open_app_keyboard,
    place_keyboard,
    settings_keyboard,
)
from locales.strings import t
from states.states import ContactState, LanguageSelection, SearchState
from utils.api_client import api_client
from utils.storage import user_storage

logger = logging.getLogger(__name__)
router = Router(name="commands")


# ------------------------------------------------------------------ #
# /start
# ------------------------------------------------------------------ #
@router.message(CommandStart())
async def cmd_start(message: Message, user_language: str, user_data: dict, state: FSMContext):
    await state.clear()
    tid = message.from_user.id

    # Attempt backend registration/login
    try:
        auth_data = {
            "id": tid,
            "first_name": message.from_user.first_name or "",
            "last_name": message.from_user.last_name or "",
            "username": message.from_user.username or "",
            "auth_date": int(datetime.utcnow().timestamp()),
            "hash": "",  # Will be rejected by backend — that's fine; bot uses its own auth
        }
        # Just store user info locally; full login happens via Mini App
        await user_storage.update_user(
            tid,
            first_name=message.from_user.first_name or "",
            last_name=message.from_user.last_name or "",
            username=message.from_user.username or "",
        )
    except Exception as e:
        logger.warning("Start registration warning: %s", e)

    await message.answer(
        t("welcome", user_language),
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(user_language),
    )


# ------------------------------------------------------------------ #
# /help
# ------------------------------------------------------------------ #
@router.message(Command("help"))
async def cmd_help(message: Message, user_language: str):
    await message.answer(t("help", user_language), parse_mode="HTML")


# ------------------------------------------------------------------ #
# /language
# ------------------------------------------------------------------ #
@router.message(Command("language"))
async def cmd_language(message: Message, user_language: str, state: FSMContext):
    await state.set_state(LanguageSelection.choosing)
    await message.answer(
        t("choose_language", user_language),
        reply_markup=language_keyboard(),
    )


@router.callback_query(F.data.startswith("lang:"))
async def cb_language_selected(callback: CallbackQuery, state: FSMContext):
    lang = callback.data.split(":")[1]
    if lang not in ("uz", "ru", "en"):
        lang = "en"

    tid = callback.from_user.id
    await user_storage.update_user(tid, language=lang)

    # Also sync with backend if we have a token
    token = await user_storage.get_token(tid)
    if token:
        await api_client.update_language(token, lang)

    await state.clear()
    await callback.message.edit_text(t("language_set", lang), parse_mode="HTML")
    await callback.message.answer(
        t("welcome", lang),
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(lang),
    )
    await callback.answer()


# ------------------------------------------------------------------ #
# /profile
# ------------------------------------------------------------------ #
@router.message(Command("profile"))
@router.message(F.text.in_(["👤 Profile", "👤 Профиль", "👤 Profil"]))
async def cmd_profile(message: Message, user_language: str, user_data: dict):
    tid = message.from_user.id
    token = await user_storage.get_token(tid)

    if token:
        profile = await api_client.get_profile(token)
        if profile:
            joined = profile.get("created_at", "")[:10]
            text = t(
                "profile",
                user_language,
                name=profile.get("display_name", "—"),
                username=profile.get("telegram_username") or "—",
                role=profile.get("role", "user").title(),
                language={"en": "English", "ru": "Русский", "uz": "O'zbek"}.get(
                    profile.get("language", "en"), "English"
                ),
                joined=joined,
            )
            await message.answer(text, parse_mode="HTML")
            return

    # Fallback to local data
    name = f"{user_data.get('first_name', '')} {user_data.get('last_name', '')}".strip() or "—"
    text = t(
        "profile",
        user_language,
        name=name,
        username=user_data.get("username") or "—",
        role="User",
        language={"en": "English", "ru": "Русский", "uz": "O'zbek"}.get(user_language, "English"),
        joined="—",
    )
    await message.answer(
        text,
        parse_mode="HTML",
        reply_markup=open_app_keyboard(user_language),
    )


# ------------------------------------------------------------------ #
# /favorites
# ------------------------------------------------------------------ #
@router.message(Command("favorites"))
@router.message(F.text.in_(["❤️ Favourites", "❤️ Избранное", "❤️ Sevimlilar"]))
async def cmd_favorites(message: Message, user_language: str, user_data: dict):
    tid = message.from_user.id
    token = await user_storage.get_token(tid)

    if not token:
        await message.answer(
            t("favorites_empty", user_language),
            reply_markup=open_app_keyboard(user_language),
        )
        return

    favorites = await api_client.get_favorites(token)
    if not favorites:
        await message.answer(
            t("favorites_empty", user_language),
            reply_markup=open_app_keyboard(user_language),
        )
        return

    header = t("favorites_title", user_language, count=len(favorites))
    await message.answer(header, parse_mode="HTML")

    for fav in favorites[:10]:  # show max 10
        place = fav.get("place", {})
        name = place.get("name", "—")
        rating = place.get("rating", 0)
        address = place.get("address", "")
        slug = place.get("slug", "")
        text = f"📍 <b>{name}</b>\n⭐ {rating}  |  {address}"
        await message.answer(
            text,
            parse_mode="HTML",
            reply_markup=place_keyboard(slug, user_language) if slug else None,
        )


# ------------------------------------------------------------------ #
# /settings
# ------------------------------------------------------------------ #
@router.message(Command("settings"))
@router.message(F.text.in_(["⚙️ Settings", "⚙️ Настройки", "⚙️ Sozlamalar"]))
async def cmd_settings(message: Message, user_language: str):
    lang_label = {"en": "English", "ru": "Русский", "uz": "O'zbek"}.get(user_language, "English")
    await message.answer(
        t("settings", user_language, language=lang_label),
        parse_mode="HTML",
        reply_markup=settings_keyboard(user_language),
    )


@router.callback_query(F.data == "settings:language")
async def cb_settings_language(callback: CallbackQuery, state: FSMContext):
    user_language = await user_storage.get_language(callback.from_user.id)
    await state.set_state(LanguageSelection.choosing)
    await callback.message.answer(
        t("choose_language", user_language),
        reply_markup=language_keyboard(),
    )
    await callback.answer()


# ------------------------------------------------------------------ #
# /contact
# ------------------------------------------------------------------ #
@router.message(Command("contact"))
@router.message(F.text.in_(["📬 Contact", "📬 Контакт", "📬 Aloqa"]))
async def cmd_contact(message: Message, user_language: str):
    await message.answer(t("contact", user_language), parse_mode="HTML")


# ------------------------------------------------------------------ #
# Inline search (when user types in the main menu input field)
# ------------------------------------------------------------------ #
@router.message(F.text & ~F.text.startswith("/"))
async def handle_text_search(message: Message, user_language: str):
    query = message.text.strip()
    if len(query) < 2:
        return

    results = await api_client.search_places(query, user_language)
    if not results:
        await message.answer(f"🔍 No results found for «{query}».")
        return

    await message.answer(f"🔍 <b>Results for «{query}»:</b>", parse_mode="HTML")
    for place in results[:5]:
        name = place.get("localized_name") or place.get("name", "—")
        rating = place.get("rating", 0)
        address = place.get("localized_address") or place.get("address", "")
        slug = place.get("slug", "")
        text = f"📍 <b>{name}</b>\n⭐ {rating}  |  {address}"
        await message.answer(
            text,
            parse_mode="HTML",
            reply_markup=place_keyboard(slug, user_language) if slug else None,
        )
