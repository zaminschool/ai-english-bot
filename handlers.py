import logging
from aiogram import Router, F, Bot
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from state import MODES, LEVELS, MODE_HINTS, UserState
from keyboards import main_menu_kb, level_kb, back_kb, back_and_level_kb
from gpt_client import ask_gpt

logger = logging.getLogger(__name__)
router = Router()


# ─── Yordamchi funksiyalar ────────────────────────────────────────────────────

def rank_label(points: int) -> str:
    if points < 50:
        return "🌱 Yangi o'quvchi"
    if points < 200:
        return "⭐ Harakat qiluvchi"
    if points < 500:
        return "🔥 Faol o'quvchi"
    return "🏆 Champion"


async def _default_data() -> dict:
    """FSM uchun boshlang'ich ma'lumotlar."""
    return {"mode": None, "history": [], "level": "intermediate", "points": 0}


# ─── /start ───────────────────────────────────────────────────────────────────

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.set_data(await _default_data())
    await state.set_state(UserState.choosing_level)

    await message.answer(
        f"👋 Salom, *{message.from_user.first_name}*\\!\n\n"
        "🎯 Men sizning *English Coach*ingizman\\!\n\n"
        "Men sizga quyidagilarda yordam bera olaman:\n"
        "• Grammatika xatolarini tuzatish\n"
        "• Tarjima qilish\n"
        "• Yangi so'zlar o'rgatish\n"
        "• Inglizcha suhbat mashqi\n"
        "• Yozgan matnlarni tekshirish\n"
        "• Testlar orqali bilimni mustahkamlash\n\n"
        "📌 Avval *darajangizni* tanlang:",
        parse_mode="MarkdownV2",
        reply_markup=level_kb(),
    )


# ─── /help ────────────────────────────────────────────────────────────────────

@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "📖 *Qo'llanma*\n\n"
        "🔸 /start — Botni qayta ishga tushirish\n"
        "🔸 /menu — Bosh menyu\n"
        "🔸 /level — Darajani o'zgartirish\n"
        "🔸 /points — Ballaringiz\n"
        "🔸 /clear — Suhbat tarixini tozalash\n\n"
        "💡 *Maslahat:* Har kuni kamida 10 daqiqa mashq qiling\\!",
        parse_mode="MarkdownV2",
        reply_markup=main_menu_kb(),
    )


# ─── /menu ────────────────────────────────────────────────────────────────────

@router.message(Command("menu"))
async def cmd_menu(message: Message, state: FSMContext):
    data = await state.get_data()
    if not data:
        await state.set_data(await _default_data())
    await state.set_state(UserState.choosing_mode)

    await message.answer(
        "🏠 *Bosh menyu* — Nima qilmoqchisiz?",
        reply_markup=main_menu_kb(),
    )


# ─── /level ───────────────────────────────────────────────────────────────────

@router.message(Command("level"))
async def cmd_level(message: Message, state: FSMContext):
    await state.set_state(UserState.choosing_level)
    await message.answer("📊 *Darajani tanlang:*", reply_markup=level_kb())


# ─── /points ──────────────────────────────────────────────────────────────────

@router.message(Command("points"))
async def cmd_points(message: Message, state: FSMContext):
    data = await state.get_data() or await _default_data()
    pts = data.get("points", 0)
    await message.answer(
        f"🏆 *Sizning ballaringiz*\n\n"
        f"💰 Ball: *{pts}*\n"
        f"🎖️ Daraja: {rank_label(pts)}\n\n"
        f"Har bir xabar uchun \\+5 ball olasiz\\!",
        parse_mode="MarkdownV2",
        reply_markup=main_menu_kb(),
    )


# ─── /clear ───────────────────────────────────────────────────────────────────

@router.message(Command("clear"))
async def cmd_clear(message: Message, state: FSMContext):
    await state.update_data(history=[])
    await message.answer(
        "🗑️ Suhbat tarixi tozalandi\\!\n\nYangi mavzudan boshlashingiz mumkin\\.",
        parse_mode="MarkdownV2",
        reply_markup=main_menu_kb(),
    )


# ─── Callback: level:* ────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("level:"))
async def cb_level(call: CallbackQuery, state: FSMContext):
    level_key = call.data.split(":", 1)[1]
    if level_key not in LEVELS:
        await call.answer("Noma'lum daraja.", show_alert=True)
        return

    await state.update_data(level=level_key)
    await state.set_state(UserState.choosing_mode)
    await call.answer()

    await call.message.edit_text(
        f"✅ Darajangiz belgilandi: *{LEVELS[level_key]}*\n\n"
        "Endi qaysi mashqdan boshlashni tanlang:",
        reply_markup=main_menu_kb(),
    )


# ─── Callback: mode:* ─────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("mode:"))
async def cb_mode(call: CallbackQuery, state: FSMContext):
    mode_key = call.data.split(":", 1)[1]
    if mode_key not in MODES:
        await call.answer("Noma'lum rejim.", show_alert=True)
        return

    data = await state.get_data() or await _default_data()
    level_key = data.get("level", "intermediate")

    await state.update_data(mode=mode_key, history=[])
    await state.set_state(UserState.chatting)
    await call.answer()

    await call.message.edit_text(
        f"🎯 *{MODES[mode_key]}* rejimi\n"
        f"📊 Darajangiz: {LEVELS[level_key]}\n\n"
        f"💬 {MODE_HINTS[mode_key]}",
        reply_markup=back_and_level_kb(),
    )


# ─── Callback: action:* ───────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("action:"))
async def cb_action(call: CallbackQuery, state: FSMContext):
    action = call.data.split(":", 1)[1]
    data   = await state.get_data() or await _default_data()
    await call.answer()

    if action == "main_menu":
        await state.update_data(mode=None)
        await state.set_state(UserState.choosing_mode)
        await call.message.edit_text(
            "🏠 *Bosh menyu* — Nima qilmoqchisiz?",
            reply_markup=main_menu_kb(),
        )

    elif action == "my_level":
        await state.set_state(UserState.choosing_level)
        await call.message.edit_text(
            "📊 *Darajani tanlang:*",
            reply_markup=level_kb(),
        )

    elif action == "my_points":
        pts = data.get("points", 0)
        await call.message.edit_text(
            f"🏆 *Sizning ballaringiz:* {pts}\n\n"
            f"🎖️ {rank_label(pts)}\n\n"
            f"Har bir xabar uchun \\+5 ball\\!",
            parse_mode="MarkdownV2",
            reply_markup=back_kb(),
        )

    else:
        await call.answer("Noma'lum harakat.", show_alert=True)


# ─── Matn xabarlari ───────────────────────────────────────────────────────────

@router.message(UserState.chatting, F.text)
async def handle_chat(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    mode    = data.get("mode")
    level   = data.get("level", "intermediate")
    history = data.get("history", [])
    points  = data.get("points", 0)

    if not mode:
        await state.set_state(UserState.choosing_mode)
        await message.answer("👆 Avval rejim tanlang:", reply_markup=main_menu_kb())
        return

    await bot.send_chat_action(chat_id=message.chat.id, action="typing")

    try:
        reply, history, points = await ask_gpt(
            history=history,
            points=points,
            user_message=message.text,
            mode=mode,
            level=level,
        )
        await state.update_data(history=history, points=points)
        try:
            await message.answer(reply, reply_markup=back_and_level_kb())
        except Exception:
            await message.answer(reply, reply_markup=back_and_level_kb(), parse_mode=None)

    except Exception as exc:
        logger.exception("GPT xatosi: %s", exc)
        await message.answer(
            "⚠️ Xatolik yuz berdi\\. Iltimos qayta urinib ko'ring\\.",
            parse_mode="MarkdownV2",
            reply_markup=main_menu_kb(),
        )


@router.message(~StateFilter(UserState.chatting), F.text)
async def handle_no_mode(message: Message, state: FSMContext):
    """Rejim tanlanmagan holda kelgan xabar."""
    current = await state.get_state()
    if current == UserState.choosing_level.state:
        await message.answer("📊 Iltimos, avval darajangizni tanlang:", reply_markup=level_kb())
    else:
        await state.set_state(UserState.choosing_mode)
        await message.answer("👆 Avval rejim tanlang:", reply_markup=main_menu_kb())