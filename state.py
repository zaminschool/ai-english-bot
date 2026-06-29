"""
Foydalanuvchi holati va konstantalar.
"""

from aiogram.fsm.state import State, StatesGroup


# ─── FSM holatlari ────────────────────────────────────────────────────────────

class UserState(StatesGroup):
    choosing_level = State()
    choosing_mode  = State()
    chatting       = State()


# ─── Konstantalar ─────────────────────────────────────────────────────────────

MODES: dict[str, str] = {
    "grammar":      "📝 Grammar Check",
    "translate":    "🌐 Tarjima",
    "vocabulary":   "📚 So'z o'rganish",
    "conversation": "💬 Suhbat mashqi",
    "writing":      "✍️ Yozish tekshiruvi",
    "quiz":         "🎯 Test",
}

LEVELS: dict[str, str] = {
    "beginner":     "🟢 Boshlang'ich (A1-A2)",
    "intermediate": "🟡 O'rta (B1-B2)",
    "advanced":     "🔴 Yuqori (C1-C2)",
}

MODE_HINTS: dict[str, str] = {
    "grammar":      "Inglizcha gap yoki matn yozing, men grammatikasini tekshiraman.",
    "translate":    "O'zbekcha yoki inglizcha matn yozing, tarjima qilaman.",
    "vocabulary":   "Bilib olmoqchi bo'lgan inglizcha so'z yoki iborani yozing.",
    "conversation": "Ingliz tilida xohlagan mavzuda gaplashing. Men javob beraman va xatolarni tuzataman.",
    "writing":      "Inglizcha yozgan matnizni yuboring (hech bo'lmasa 2-3 gap). Tekshirib beraman.",
    "quiz":         "Tayyor bo'lsangiz «Boshlash» yozing yoki shunchaki xabar yuboring!",
}

SYSTEM_PROMPT = """Sen ingliz tili o'qituvchisi bo'lgan "English Coach" botisan.
Foydalanuvchi bilan O'ZBEK TILIDA muloqot qil, lekin ingliz tilini o'rgatishda
inglizcha misollar, tuzatishlar va tushuntirishlar ber.

Qoidalar:
- Doim qo'llab-quvvatluvchi va ijobiy bo'l
- Xatolarni muloyimlik bilan tuzat
- Har bir tushuntirishdan keyin misol kel
- Foydalanuvchining darajasiga mos tarzda o'rget
- Qisqa va aniq javob ber (juda uzun bo'lmasin)
- Har doim amaliy mashq taklif qil
"""

MODE_SYSTEM_PROMPTS: dict[str, str] = {
    "grammar":      "Foydalanuvchi darajasi: {level}. Inglizcha matnni grammatika jihatidan tekshir. Xatolarni ko'rsat, tuzatilgan variantini ber va qisqa tushuntirish qil.",
    "translate":    "Foydalanuvchi darajasi: {level}. Matnni tarjima qil (O'zbekchadan inglizchaga yoki aksincha). Muhim so'zlar va iboralarni tushuntir.",
    "vocabulary":   "Foydalanuvchi darajasi: {level}. So'ragan so'z yoki iborani tushuntir: ma'nosi, talaffuzi (IPA), 3 ta misol gap, sinonimlar, antonimlar.",
    "conversation": "Foydalanuvchi darajasi: {level}. Ingliz tilida suhbat mashqi qil. Javob ber, xatolarni ohista tuzat va suhbatni davom ettiruvchi savol ber.",
    "writing":      "Foydalanuvchi darajasi: {level}. Inglizcha matnni tekshir: grammatika, uslub, mantiq, lug'at boyligi. Batafsil fikr va yaxshilangan variant ber.",
    "quiz":         "Foydalanuvchi darajasi: {level}. Test o'yini: ingliz tili bo'yicha savol ber (grammatika, so'zlar, idiomalar). Foydalanuvchi javob bersa, to'g'ri-noto'g'riligini ayt, tushuntir va yangi savol ber.",
}

POINTS_PER_MESSAGE = 5
MAX_HISTORY        = 20   # xotiraga saqlanadigan max xabarlar soni
GPT_HISTORY_WINDOW = 8    # GPT-ga yuboriladigan oxirgi xabarlar soni