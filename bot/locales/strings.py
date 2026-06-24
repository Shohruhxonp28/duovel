"""Bot localization - all UI strings in all 3 languages."""
from typing import Any

STRINGS: dict[str, dict[str, str]] = {
    # ---- Welcome ----
    "welcome": {
        "en": "👋 Welcome to <b>DUOVEL</b>!\n\nDiscover the best places in Uzbekistan — restaurants, cafés, hotels, attractions and more.\n\nUse the buttons below to get started.",
        "ru": "👋 Добро пожаловать в <b>DUOVEL</b>!\n\nОткрывайте лучшие места Узбекистана — рестораны, кафе, отели, достопримечательности и многое другое.\n\nИспользуйте кнопки ниже, чтобы начать.",
        "uz": "👋 <b>DUOVEL</b>ga xush kelibsiz!\n\nO'zbekistondagi eng yaxshi joylarni kashf eting — restoranlar, kafe, mehmonxonalar, diqqatga sazovor joylar va boshqalar.\n\nBoshlash uchun quyidagi tugmalardan foydalaning.",
    },
    # ---- Help ----
    "help": {
        "en": "📖 <b>DUOVEL Help</b>\n\n<b>Commands:</b>\n/start — Main menu\n/help — This help message\n/language — Change language\n/profile — Your profile\n/favorites — Saved places\n/settings — Settings\n/contact — Contact support\n\n<b>Mini App:</b>\nTap <b>Open DUOVEL</b> to browse places, search, and manage favorites.",
        "ru": "📖 <b>Помощь DUOVEL</b>\n\n<b>Команды:</b>\n/start — Главное меню\n/help — Эта справка\n/language — Изменить язык\n/profile — Ваш профиль\n/favorites — Сохранённые места\n/settings — Настройки\n/contact — Контакт поддержки\n\n<b>Мини-приложение:</b>\nНажмите <b>Открыть DUOVEL</b> для просмотра мест.",
        "uz": "📖 <b>DUOVEL Yordam</b>\n\n<b>Buyruqlar:</b>\n/start — Asosiy menyu\n/help — Ushbu yordam\n/language — Tilni o'zgartirish\n/profile — Profilingiz\n/favorites — Saqlangan joylar\n/settings — Sozlamalar\n/contact — Qo'llab-quvvatlash\n\n<b>Mini ilova:</b>\nJoylarni ko'rish uchun <b>DUOVELni ochish</b>ga bosing.",
    },
    # ---- Language selection ----
    "choose_language": {
        "en": "🌐 Choose your language:",
        "ru": "🌐 Выберите язык:",
        "uz": "🌐 Tilni tanlang:",
    },
    "language_set": {
        "en": "✅ Language set to <b>English</b>",
        "ru": "✅ Язык изменён на <b>Русский</b>",
        "uz": "✅ Til <b>O'zbek</b>ga o'zgartirildi",
    },
    # ---- Profile ----
    "profile": {
        "en": "👤 <b>Your Profile</b>\n\n🔹 Name: {name}\n🔹 Username: @{username}\n🔹 Role: {role}\n🔹 Language: {language}\n🔹 Member since: {joined}",
        "ru": "👤 <b>Ваш профиль</b>\n\n🔹 Имя: {name}\n🔹 Username: @{username}\n🔹 Роль: {role}\n🔹 Язык: {language}\n🔹 Участник с: {joined}",
        "uz": "👤 <b>Profilingiz</b>\n\n🔹 Ism: {name}\n🔹 Username: @{username}\n🔹 Rol: {role}\n🔹 Til: {language}\n🔹 A'zo bo'lgan: {joined}",
    },
    # ---- Favorites ----
    "favorites_empty": {
        "en": "💔 You haven't saved any places yet.\n\nOpen DUOVEL to discover and save your favourite places!",
        "ru": "💔 У вас пока нет сохранённых мест.\n\nОткройте DUOVEL, чтобы найти и сохранить любимые места!",
        "uz": "💔 Siz hali hech qanday joy saqlamagansiz.\n\nSevimli joylaringizni topish va saqlash uchun DUOVELni oching!",
    },
    "favorites_title": {
        "en": "❤️ <b>Your Favourites</b> ({count} places)",
        "ru": "❤️ <b>Ваши сохранённые места</b> ({count})",
        "uz": "❤️ <b>Sevimlilaringiz</b> ({count} joy)",
    },
    # ---- Settings ----
    "settings": {
        "en": "⚙️ <b>Settings</b>\n\nCurrent language: {language}\n\nWhat would you like to change?",
        "ru": "⚙️ <b>Настройки</b>\n\nТекущий язык: {language}\n\nЧто вы хотите изменить?",
        "uz": "⚙️ <b>Sozlamalar</b>\n\nJoriy til: {language}\n\nNimani o'zgartirmoqchisiz?",
    },
    # ---- Contact ----
    "contact": {
        "en": "📬 <b>Contact Support</b>\n\nFor help and feedback:\n• Email: support@duovel.uz\n• Telegram: @duovel_support\n\nWe'll respond within 24 hours.",
        "ru": "📬 <b>Связаться с поддержкой</b>\n\nДля помощи и отзывов:\n• Email: support@duovel.uz\n• Telegram: @duovel_support\n\nМы ответим в течение 24 часов.",
        "uz": "📬 <b>Qo'llab-quvvatlash</b>\n\nYordam va fikr-mulohazalar uchun:\n• Email: support@duovel.uz\n• Telegram: @duovel_support\n\nBiz 24 soat ichida javob beramiz.",
    },
    # ---- Buttons ----
    "btn_open_app": {
        "en": "🗺 Open DUOVEL",
        "ru": "🗺 Открыть DUOVEL",
        "uz": "🗺 DUOVELni ochish",
    },
    "btn_change_language": {
        "en": "🌐 Change Language",
        "ru": "🌐 Изменить язык",
        "uz": "🌐 Tilni o'zgartirish",
    },
    "btn_profile": {
        "en": "👤 Profile",
        "ru": "👤 Профиль",
        "uz": "👤 Profil",
    },
    "btn_favorites": {
        "en": "❤️ Favourites",
        "ru": "❤️ Избранное",
        "uz": "❤️ Sevimlilar",
    },
    "btn_settings": {
        "en": "⚙️ Settings",
        "ru": "⚙️ Настройки",
        "uz": "⚙️ Sozlamalar",
    },
    "btn_contact": {
        "en": "📬 Contact",
        "ru": "📬 Контакт",
        "uz": "📬 Aloqa",
    },
    "btn_back": {
        "en": "⬅️ Back",
        "ru": "⬅️ Назад",
        "uz": "⬅️ Orqaga",
    },
    # ---- Error ----
    "error_generic": {
        "en": "❌ Something went wrong. Please try again.",
        "ru": "❌ Что-то пошло не так. Пожалуйста, попробуйте снова.",
        "uz": "❌ Nimadir xato ketdi. Iltimos, qayta urinib ko'ring.",
    },
    "not_registered": {
        "en": "Please start the bot with /start first.",
        "ru": "Пожалуйста, сначала запустите бота командой /start.",
        "uz": "Iltimos, avval /start bilan botni ishga tushiring.",
    },
}


def t(key: str, language: str = "en", **kwargs: Any) -> str:
    """Translate a key to the given language, with optional format args."""
    lang = language if language in ("en", "ru", "uz") else "en"
    string = STRINGS.get(key, {}).get(lang) or STRINGS.get(key, {}).get("en", key)
    if kwargs:
        try:
            string = string.format(**kwargs)
        except (KeyError, ValueError):
            pass
    return string
