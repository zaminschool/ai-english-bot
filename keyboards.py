from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def main_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📝 Grammar Check",   callback_data="mode:grammar"),
        InlineKeyboardButton(text="🌐 Tarjima",         callback_data="mode:translate"),
    )
    builder.row(
        InlineKeyboardButton(text="📚 So'z o'rganish",  callback_data="mode:vocabulary"),
        InlineKeyboardButton(text="💬 Suhbat mashqi",   callback_data="mode:conversation"),
    )
    builder.row(
        InlineKeyboardButton(text="✍️ Yozish tekshiruvi", callback_data="mode:writing"),
        InlineKeyboardButton(text="🎯 Test",             callback_data="mode:quiz"),
    )
    builder.row(
        InlineKeyboardButton(text="📊 Darajam",  callback_data="action:my_level"),
        InlineKeyboardButton(text="🏆 Ballarim", callback_data="action:my_points"),
    )
    return builder.as_markup()


def level_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🟢 Boshlang'ich (A1-A2)", callback_data="level:beginner")
    builder.button(text="🟡 O'rta (B1-B2)",        callback_data="level:intermediate")
    builder.button(text="🔴 Yuqori (C1-C2)",        callback_data="level:advanced")
    builder.adjust(1)
    return builder.as_markup()


def back_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🏠 Bosh menyu", callback_data="action:main_menu")
    return builder.as_markup()


def back_and_level_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="📊 Darajani o'zgartirish", callback_data="action:my_level")
    builder.button(text="🏠 Bosh menyu",            callback_data="action:main_menu")
    builder.adjust(1)
    return builder.as_markup()