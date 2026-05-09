"""
🖤 LIEBERT TEAM BOT — Professional Savdo Boti
Kerakli kutubxonalar: pip install aiogram aiohttp python-dotenv
"""

import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
)
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

# ===================== CONFIG =====================
BOT_TOKEN = "8771481491:AAHe0xFNEwNHUyX8ZVigOPBRUW8JlJbtnqY"        # @BotFather dan oling
ADMIN_ID = 8505877130
ADMIN_ID = 8560458125# Sizning Telegram ID
CHANNEL_ID = "@liebert_team"              # Kanal username
LOG_CHANNEL = -1001234567890              # Log kanal ID (raqamli)

# ===================== NARXLAR =====================
PRICES = {
    "premium": {
        "1_oy": {"som": 40_000, "usd": 7},
        "3_oy": {"som": 175_000, "usd": 19},
        "6_oy": {"som":  240_000, "usd": 36},
        "12_oy": {"som": 300_000, "usd": 68},
    },
    "stars": {
        "50": {"som": 11_000},
        "100": {"som": 22_000},
        "500": {"som": 110_000},
        "1000": {"som": 230_000},
    }
}

CRYPTO_INFO = {
    "BTC": "Bitcoin — eng katta coin. Uzoq muddatli investitsiya.",
    "ETH": "Ethereum — smart contract platformasi.",
    "TON": "Telegram asosida ishlovchi coin — eng istiqbolli.",
    "USDT": "Stablecoin — narx tushganda shu yerda turish.",
    "SOL": "Solana — tez va arzon tranzaksiyalar.",
}

# ===================== BOT & DP =====================
bot = Bot(token=BOT_TOKEN, parse_mode="HTML")
dp = Dispatcher(storage=MemoryStorage())
logging.basicConfig(level=logging.INFO)

# ===================== FSM STATES =====================
class OrderState(StatesGroup):
    choosing_product = State()
    choosing_variant = State()
    entering_username = State()
    choosing_payment = State()
    waiting_payment = State()

class CryptoState(StatesGroup):
    choosing_coin = State()
    entering_amount = State()

# ===================== KEYBOARDS =====================
def main_menu():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="💎 Telegram Premium"), KeyboardButton(text="⭐ Telegram Stars")],
        [KeyboardButton(text="₿ Crypto Savdo"), KeyboardButton(text="🤖 Botlar & Dizayn")],
        [KeyboardButton(text="📊 Kurs", ), KeyboardButton(text="👤 Mening Hisobim")],
        [KeyboardButton(text="❓ Yordam"), KeyboardButton(text="📢 Kanal")],
    ], resize_keyboard=True)

def premium_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="1 oy — 40,000 so'm", callback_data="prem_1_oy")],
        [InlineKeyboardButton(text="3 oy — 175,000 so'm ⭐", callback_data="prem_3_oy")],
        [InlineKeyboardButton(text="6 oy — 240,000 so'm", callback_data="prem_6_oy")],
        [InlineKeyboardButton(text="12 oy — 300,000 so'm 👑", callback_data="prem_12_oy")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_menu")],
    ])

def stars_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ 50 yulduz — 11,000 so'm", callback_data="stars_50")],
        [InlineKeyboardButton(text="⭐ 100 yulduz — 22,000 so'm", callback_data="stars_100")],
        [InlineKeyboardButton(text="⭐ 500 yulduz — 110,000 so'm", callback_data="stars_500")],
        [InlineKeyboardButton(text="⭐ 1000 yulduz — 230,000 so'm", callback_data="stars_1000")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_menu")],
    ])

def payment_keyboard(order_id: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 Karta (Click/Payme)", callback_data=f"pay_card_{order_id}")],
        [InlineKeyboardButton(text="₿ Crypto (USDT/TON)", callback_data=f"pay_crypto_{order_id}")],
        [InlineKeyboardButton(text="⭐ Telegram Stars", callback_data=f"pay_stars_{order_id}")],
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_order")],
    ])

def crypto_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="₿ Bitcoin (BTC)", callback_data="crypto_BTC"),
         InlineKeyboardButton(text="Ξ Ethereum (ETH)", callback_data="crypto_ETH")],
        [InlineKeyboardButton(text="💎 TON", callback_data="crypto_TON"),
         InlineKeyboardButton(text="💵 USDT", callback_data="crypto_USDT")],
        [InlineKeyboardButton(text="◎ Solana (SOL)", callback_data="crypto_SOL")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_menu")],
    ])

def confirm_keyboard(order_id: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ To'lovni Tasdiqlash", callback_data=f"confirm_{order_id}")],
        [InlineKeyboardButton(text="❌ Bekor Qilish", callback_data="cancel_order")],
    ])

def admin_order_keyboard(user_id: int, order_id: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"admin_confirm_{user_id}_{order_id}")],
        [InlineKeyboardButton(text="❌ Rad Etish", callback_data=f"admin_reject_{user_id}_{order_id}")],
    ])

# ===================== HANDLERS =====================

@dp.message(CommandStart())
async def start(msg: types.Message):
    """Start komandasi"""
    await msg.answer(
        f"🖤 <b>Liebert Team</b>ga xush kelibsiz, {msg.from_user.first_name}!\n\n"
        "「<i>Haqiqiy kuch — to'g'ri tizimda.</i>」\n\n"
        "Quyidagi xizmatlardan birini tanlang:",
        reply_markup=main_menu()
    )
    # Log
    await bot.send_message(
        LOG_CHANNEL,
        f"🆕 Yangi foydalanuvchi: {msg.from_user.full_name}\n"
        f"ID: <code>{msg.from_user.id}</code>\n"
        f"Username: @{msg.from_user.username or 'yo\'q'}"
    )

@dp.message(F.text == "💎 Telegram Premium")
async def premium_menu(msg: types.Message):
    await msg.answer(
        "💎 <b>Telegram Premium</b>\n\n"
        "✅ Qo'shimcha stiker paketlari\n"
        "✅ Tez yuklash tezligi\n"
        "✅ 4 GB fayl yuborish\n"
        "✅ Reklama yo'q\n"
        "✅ Premium emoji\n\n"
        "Muddatni tanlang:",
        reply_markup=premium_keyboard()
    )

@dp.message(F.text == "⭐ Telegram Stars")
async def stars_menu(msg: types.Message):
    await msg.answer(
        "⭐ <b>Telegram Stars</b>\n\n"
        "Bot xizmatlarini to'lash uchun ishlatiladigan\n"
        "Telegram'ning rasmiy valyutasi.\n\n"
        "Miqdorni tanlang:",
        reply_markup=stars_keyboard()
    )

@dp.message(F.text == "₿ Crypto Savdo")
async def crypto_menu(msg: types.Message):
    await msg.answer(
        "₿ <b>Crypto Savdo — Liebert Strategiyasi</b>\n\n"
        "📌 Asosiy qoida:\n"
        "→ Kurs pastga tushganda <b>SOTIB OL</b>\n"
        "→ Kurs yuqoriga chiqqanda <b>SOT</b>\n\n"
        "Qaysi coin haqida ma'lumot kerak?",
        reply_markup=crypto_keyboard()
    )

@dp.message(F.text == "🤖 Botlar & Dizayn")
async def bots_menu(msg: types.Message):
    await msg.answer(
        "🤖 <b>Professional Xizmatlar</b>\n\n"
        "🔹 <b>Savdo boti</b> — to'liq avtomatik\n"
        "   Narx: 500,000+ so'm\n\n"
        "🔹 <b>Anime bot</b> — rasm generatsiya\n"
        "   Narx: 300,000+ so'm\n\n"
        "🔹 <b>Web Landing Page</b> — dark uslub\n"
        "   Narx: 200,000+ so'm\n\n"
        "🔹 <b>3D Sayt</b> — premium dizayn\n"
        "   Narx: 500,000+ so'm\n\n"
        "📩 Buyurtma berish uchun admin bilan bog'laning:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="👤 Admin bilan Bog'lanish", url="https://t.me/liebert_admin")]
        ])
    )

@dp.message(F.text == "📊 Kurs")
async def rates_menu(msg: types.Message):
    # Haqiqiy loyihada bu yerda API chaqiruvlar bo'ladi
    text = (
        "📊 <b>Joriy Kurslar</b>\n\n"
        "₿ BTC: ~$98,420 <code>▲ +2.1%</code>\n"
        "Ξ ETH: ~$3,840 <code>▲ +1.8%</code>\n"
        "💎 TON: ~$2.65 <code>▲ +3.2%</code>\n"
        "💵 USDT: $1.00 <code>= stabil</code>\n"
        "◎ SOL: ~$184 <code>▲ +0.9%</code>\n\n"
        "⭐ TG Stars: ~250 so'm/star\n"
        "💎 Premium: <b>89,000 so'm/oy</b>\n\n"
        "<i>Kurslar har 30 daqiqada yangilanadi</i>"
    )
    await msg.answer(text)

@dp.message(F.text == "👤 Mening Hisobim")
async def my_account(msg: types.Message):
    await msg.answer(
        f"👤 <b>Sizning Hisobingiz</b>\n\n"
        f"Ism: {msg.from_user.full_name}\n"
        f"ID: <code>{msg.from_user.id}</code>\n"
        f"Username: @{msg.from_user.username or 'belgilanmagan'}\n\n"
        f"📦 Buyurtmalar: 0\n"
        f"👥 Taklif qilinganlar: 0\n"
        f"💰 Bonus: 0 so'm\n\n"
        f"<i>Har bir taklif uchun 5,000 so'm bonus!</i>"
    )

@dp.message(F.text == "❓ Yordam")
async def help_menu(msg: types.Message):
    await msg.answer(
        "❓ <b>Yordam</b>\n\n"
        "1️⃣ Mahsulotni tanlang\n"
        "2️⃣ Variantni belgilang\n"
        "3️⃣ To'lov usulini tanlang\n"
        "4️⃣ To'lovni amalga oshiring\n"
        "5️⃣ Chekni yuboring\n"
        "6️⃣ Admin tasdiqlaydi\n\n"
        "⏱ Tasdiqlash vaqti: 5-30 daqiqa\n\n"
        "Muammo bo'lsa:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📩 Admin", url="https://t.me/liebert_admin")]
        ])
    )

@dp.message(F.text == "📢 Kanal")
async def channel_link(msg: types.Message):
    await msg.answer(
        "📢 Rasmiy kanalimizga obuna bo'ling!\n\n"
        "✅ Kurs yangiliklari\n"
        "✅ Chegirmalar\n"
        "✅ Yangi xizmatlar\n"
        "✅ Crypto tahlil",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📢 Liebert Team Kanaliga O'tish", url=f"https://t.me/liebert_team")]
        ])
    )

# ============ CALLBACK HANDLERS ============

@dp.callback_query(F.data.startswith("prem_"))
async def premium_order(callback: types.CallbackQuery, state: FSMContext):
    variant = callback.data.replace("prem_", "")  # "1_oy", "3_oy", etc.
    price = PRICES["premium"][variant]

    await state.update_data(
        product="Premium",
        variant=variant,
        price_som=price["som"],
        order_id=f"PRM{callback.from_user.id}{variant[:1]}"
    )

    await callback.message.edit_text(
        f"💎 <b>Telegram Premium — {variant.replace('_', ' ')}</b>\n\n"
        f"💰 Narx: <b>{price['som']:,} so'm</b>\n\n"
        f"📱 Premium yuboriladigan Telegram username yoki raqamni kiriting:\n"
        f"<i>Masalan: @username yoki +998901234567</i>"
    )
    await state.set_state(OrderState.entering_username)

@dp.callback_query(F.data.startswith("stars_"))
async def stars_order(callback: types.CallbackQuery, state: FSMContext):
    amount = callback.data.replace("stars_", "")
    price = PRICES["stars"][amount]

    await state.update_data(
        product="Stars",
        variant=f"{amount} stars",
        price_som=price["som"],
        order_id=f"STR{callback.from_user.id}{amount}"
    )

    await callback.message.edit_text(
        f"⭐ <b>{amount} Telegram Stars</b>\n\n"
        f"💰 Narx: <b>{price['som']:,} so'm</b>\n\n"
        f"📱 Stars yuboriladigan username kiriting:"
    )
    await state.set_state(OrderState.entering_username)

@dp.message(OrderState.entering_username)
async def process_username(msg: types.Message, state: FSMContext):
    data = await state.get_data()
    await state.update_data(target_user=msg.text)

    await msg.answer(
        f"✅ <b>Buyurtma tafsiloti:</b>\n\n"
        f"📦 Mahsulot: {data['product']}\n"
        f"📋 Variant: {data['variant']}\n"
        f"👤 Kimga: <code>{msg.text}</code>\n"
        f"💰 Narx: <b>{data['price_som']:,} so'm</b>\n\n"
        f"To'lov usulini tanlang:",
        reply_markup=payment_keyboard(data['order_id'])
    )
    await state.set_state(OrderState.choosing_payment)

@dp.callback_query(F.data.startswith("pay_card_"))
async def pay_card(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    await callback.message.edit_text(
        f"💳 <b>Karta orqali To'lov</b>\n\n"
        f"Summa: <b>{data['price_som']:,} so'm</b>\n\n"
        f"📋 Karta raqami:\n"
        f"<code>8600 0000 0000 0000</code>\n"
        f"Egasi: LIEBERT TEAM\n\n"
        f"⚠️ To'lovdan keyin chek screenshot'ini yuboring!\n\n"
        f"<i>Buyurtma ID: {data['order_id']}</i>",
        reply_markup=confirm_keyboard(data['order_id'])
    )

@dp.callback_query(F.data.startswith("pay_crypto_"))
async def pay_crypto(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    await callback.message.edit_text(
        f"₿ <b>Crypto orqali To'lov</b>\n\n"
        f"Summa: ~<b>${data['price_som'] // 12500} USDT</b>\n\n"
        f"💵 USDT (TRC20):\n"
        f"<code>TXxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx</code>\n\n"
        f"💎 TON:\n"
        f"<code>UQxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx</code>\n\n"
        f"⚠️ To'lovdan keyin tx hash yuboring!\n"
        f"<i>Buyurtma ID: {data['order_id']}</i>",
        reply_markup=confirm_keyboard(data['order_id'])
    )

@dp.callback_query(F.data.startswith("confirm_"))
async def confirm_payment(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()

    await callback.message.edit_text(
        "📸 <b>Chek yoki txid yuboring</b>\n\n"
        "Screenshot yoki tranzaksiya ID ni yuboring.\n"
        "Admin 5-30 daqiqa ichida tasdiqlaydi."
    )

    # Admin ga xabar
    await bot.send_message(
        ADMIN_ID,
        f"🔔 <b>YANGI BUYURTMA!</b>\n\n"
        f"👤 Foydalanuvchi: {callback.from_user.full_name}\n"
        f"ID: <code>{callback.from_user.id}</code>\n"
        f"Username: @{callback.from_user.username or 'yo\'q'}\n\n"
        f"📦 Mahsulot: {data.get('product', '?')}\n"
        f"📋 Variant: {data.get('variant', '?')}\n"
        f"👤 Kimga: {data.get('target_user', '?')}\n"
        f"💰 Narx: {data.get('price_som', 0):,} so'm\n"
        f"🆔 Order ID: {data.get('order_id', '?')}",
        reply_markup=admin_order_keyboard(callback.from_user.id, data.get('order_id', '0'))
    )

    await state.set_state(OrderState.waiting_payment)

@dp.message(OrderState.waiting_payment)
async def receive_payment_proof(msg: types.Message, state: FSMContext):
    data = await state.get_data()

    # Admin ga chekni yuborish
    if msg.photo:
        await bot.send_photo(
            ADMIN_ID,
            msg.photo[-1].file_id,
            caption=f"💳 Chek: {msg.from_user.full_name} | {data.get('order_id')}"
        )
    elif msg.text:
        await bot.send_message(
            ADMIN_ID,
            f"📝 TxID: {msg.text}\n"
            f"From: {msg.from_user.full_name} | {data.get('order_id')}"
        )

    await msg.answer(
        "✅ <b>Chek qabul qilindi!</b>\n\n"
        "Admin tez orada tasdiqlaydi.\n"
        "Kutganingiz uchun rahmat! 🖤",
        reply_markup=main_menu()
    )
    await state.clear()

# ============ CRYPTO CALLBACKS ============

@dp.callback_query(F.data.startswith("crypto_"))
async def crypto_info(callback: types.CallbackQuery):
    coin = callback.data.replace("crypto_", "")
    info = CRYPTO_INFO.get(coin, "Ma'lumot topilmadi")

    await callback.message.edit_text(
        f"₿ <b>{coin} — Ma'lumot</b>\n\n"
        f"{info}\n\n"
        f"📊 <b>Liebert Strategiyasi:</b>\n"
        f"→ Kurs -20% dan past bo'lsa: SOTIB OL\n"
        f"→ Kurs +30% yuqori bo'lsa: SOT\n"
        f"→ USDT da ushlab tur — xavfsiz\n\n"
        f"💬 Batafsil maslahat uchun admin bilan bog'laning.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="👤 Maslahat Olish", url="https://t.me/liebert_admin")],
            [InlineKeyboardButton(text="⬅️ Coinlar", callback_data="back_crypto")],
        ])
    )

@dp.callback_query(F.data == "back_crypto")
async def back_crypto(callback: types.CallbackQuery):
    await callback.message.edit_text(
        "₿ <b>Crypto Savdo</b>\n\nCoinni tanlang:",
        reply_markup=crypto_keyboard()
    )

@dp.callback_query(F.data == "back_menu")
async def back_menu(callback: types.CallbackQuery):
    await callback.message.delete()

# ============ ADMIN PANEL ============

@dp.callback_query(F.data.startswith("admin_confirm_"))
async def admin_confirm(callback: types.CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    _, _, user_id, order_id = callback.data.split("_", 3)
    await bot.send_message(
        int(user_id),
        f"✅ <b>Buyurtmangiz tasdiqlandi!</b>\n\n"
        f"Order ID: <code>{order_id}</code>\n\n"
        f"Premium/Stars tez orada yuboriledil.\n"
        f"Rahmat! 🖤 Liebert Team"
    )
    await callback.message.edit_text(
        callback.message.text + "\n\n✅ TASDIQLANDI"
    )

@dp.callback_query(F.data.startswith("admin_reject_"))
async def admin_reject(callback: types.CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    _, _, user_id, order_id = callback.data.split("_", 3)
    await bot.send_message(
        int(user_id),
        f"❌ <b>Buyurtma rad etildi.</b>\n\n"
        f"Order ID: <code>{order_id}</code>\n\n"
        f"Sabab: To'lov tasdiqlanmadi.\n"
        f"Muammo bo'lsa adminга murojaat qiling."
    )
    await callback.message.edit_text(
        callback.message.text + "\n\n❌ RAD ETILDI"
    )

# Admin komandasi: /broadcast — Hammaga xabar
@dp.message(Command("broadcast"))
async def broadcast(msg: types.Message):
    if msg.from_user.id != ADMIN_ID:
        return
    text = msg.text.replace("/broadcast ", "")
    await msg.answer(f"📢 Xabar yuborilmoqda...\n\nMatn: {text}")
    # Real loyihada: barcha foydalanuvchilar DBdan olinadi

# ============ RUN ============
async def main():
    print("🖤 Liebert Team Bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
