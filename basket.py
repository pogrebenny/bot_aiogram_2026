import asyncio
import aiogram
from aiogram import Bot, Dispatcher, Router
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from dotenv import load_dotenv
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram import F
from aiogram.types import LabeledPrice
from info import Form
from aiogram.filters import StateFilter
import os
from aiogram.types import FSInputFile
load_dotenv()
import sqlite3

Token = os.getenv("BOT_TOKEN")
dp = Dispatcher()
router = Router()
dp.include_router(router)

stars = "XTR"
bot_username = "basketball_casinobot"

CHANNEL_LINK = "https://t.me/basket_channel_xdxd"
CHANNEL_ID = -1004343401700
ADMIN_ID = 5467012252

BETS = {"bet_1": (1, 9), "bet_2": (2, 8), "bet_3": (3, 7), "bet_4": (4, 6)}

# Соответствие значений слот-машины Telegram выигрышным комбинациям
SLOTS_WINS = {
    64: "7️⃣7️⃣7️⃣ (джекпот)",
    43: "🍋🍋🍋 (три лимона)",
    22: "🍇🍇🍇 (три винограда)",
    1:  "🅱️🅱️🅱️ (три бара)",
}

# --- БД ---
def init_db():
    conn = sqlite3.connect("bot.db")
    cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        username TEXT,
        referrer_id INTEGER,
        invited INTEGER DEFAULT 0,
        zayavka_sent INTEGER DEFAULT 0)""")

    cur.execute("PRAGMA table_info(users)")
    columns = [col[1] for col in cur.fetchall()]
    if "free_ball_used" not in columns:
        cur.execute("ALTER TABLE users ADD COLUMN free_ball_used INTEGER DEFAULT 0")

    conn.commit()
    conn.close()

def add_user(user_id, username, referrer_id=None):
    conn = sqlite3.connect("bot.db")
    cur = conn.cursor()
    cur.execute("""INSERT OR IGNORE INTO users (user_id, referrer_id, username) VALUES (?,?,?)""", (user_id, referrer_id, username))
    conn.commit()
    conn.close()

def get_user(user_id):
    conn = sqlite3.connect("bot.db")
    cur = conn.cursor()
    cur.execute("""SELECT * FROM users WHERE user_id = ?""", (user_id,))
    row = cur.fetchone()
    conn.close()
    return row

def has_used_free_ball(user_id):
    conn = sqlite3.connect("bot.db")
    cur = conn.cursor()
    cur.execute("SELECT free_ball_used FROM users WHERE user_id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    if row and row[0] == 1:
        return True
    return False

def set_used_free_ball(user_id):
    conn = sqlite3.connect("bot.db")
    cur = conn.cursor()
    cur.execute("UPDATE users SET free_ball_used = 1 WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()

def invite_user(user_id):
    conn = sqlite3.connect("bot.db")
    cur = conn.cursor()
    cur.execute("""UPDATE users SET invited = invited + 1 WHERE user_id = ?""", (user_id,))
    conn.commit()
    conn.close()

# --- КЛАВИАТУРЫ ---
@router.message(Command("testboms"))
async def test_boms_def(message:Message):
    await message.answer("Нажми кнопку:",test_bobs_kb)

def test_bobs_kb():
    return InlineKeyboardMarkup(
        inline_keyboard=[InlineKeyboardButton(text="⬜", callback_data="test_callback_bombs")]
    )
def sub_check_kb():
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Проверить подписку", callback_data="sub_check")]]
    )

def basket_pay_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="купить 1 бросок 🏀", pay=True)], [InlineKeyboardButton(text="отмена", callback_data="cancel_basket")]]
    )

def basket_pay_keyboard2():
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="купить 2 броска 🏀", pay=True)], [InlineKeyboardButton(text="отмена", callback_data="cancel_basket2")]]
    )

def basket_pay_keyboard3():
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="купить 3 броска 🏀", pay=True)], [InlineKeyboardButton(text="отмена", callback_data="cancel_basket3")]]
    )

def basket_pay_keyboard4():
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="купить 4 броска 🏀", pay=True)], [InlineKeyboardButton(text="отмена", callback_data="cancel_basket4")]]
    )

def osn_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="В меню 🧪"), KeyboardButton(text="О боте")],
            [KeyboardButton(text="Выбрать игру"), KeyboardButton(text="Поддержать звёздами")],
            [KeyboardButton(text="Реферальная система")]
        ],
        resize_keyboard=True
    )

def link_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="📎Получить ссылку!", callback_data="give_link")]]
    )

def get_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Оплатить", pay=True)], [InlineKeyboardButton(text="Отмена", callback_data="cancel_payment")]]
    )

def price_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="1 мяч🏀- 9 ⭐", callback_data="bet_1"), InlineKeyboardButton(text="2 мяча🏀- 8 ⭐", callback_data="bet_2")],
            [InlineKeyboardButton(text="3 мяча🏀- 7 ⭐", callback_data="bet_3"), InlineKeyboardButton(text="4 мяча🏀- 6 ⭐", callback_data="bet_4")]
        ]
    )

def menu_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Играть 🧪", callback_data="play"), InlineKeyboardButton(text="Бесплатный мяч 🎁", callback_data="free_ball_menu")],
            [InlineKeyboardButton(text="Поддержать донатом", callback_data="donate"), InlineKeyboardButton(text="О боте", callback_data="about_bot")]
        ]
    )

def game_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Баскетбол 🏀", callback_data="basket"), 
             InlineKeyboardButton(text="Слоты 🎰", callback_data="slots")],
            [InlineKeyboardButton(text="Бомбы 💣 (скоро)", callback_data="bombs_soon")]
        ]
    )

# --- ПРОВЕРКА ПОДПИСКИ ---
async def sub_cheack(bot, user_id):
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        if member.status in ["member", "administrator", "creator"]:
            return True
        else:
            return False
    except Exception as e:
        print(f"Ошибка проверки подписки: {e}")
        return False

# --- ХЕНДЛЕРЫ ОПЛАТЫ БАСКЕТБОЛА ---
@router.callback_query(F.data == "bet_1")
async def pay_basket1(callback_query):
    await callback_query.answer()
    prices = [LabeledPrice(label="1 Бросок", amount=9)]
    await callback_query.message.answer_invoice(
        title="Купить 1 бросок", description="Купить 1 бросок", prices=prices,
        provider_token="", payload="bet_1", currency="XTR", reply_markup=basket_pay_keyboard()
    )

@router.callback_query(F.data == "bet_2")
async def pay_basket2(callback_query):
    await callback_query.answer()
    prices = [LabeledPrice(label="2 Броска", amount=8)]
    await callback_query.message.answer_invoice(
        title="Купить 2 броска", description="Купить 2 броска", prices=prices,
        provider_token="", payload="bet_2", currency="XTR", reply_markup=basket_pay_keyboard2()
    )

@router.callback_query(F.data == "bet_3")
async def pay_basket3(callback_query):
    await callback_query.answer()
    prices = [LabeledPrice(label="3 Броска", amount=7)]
    await callback_query.message.answer_invoice(
        title="Купить 3 броска", description="Купить 3 броска", prices=prices,
        provider_token="", payload="bet_3", currency="XTR", reply_markup=basket_pay_keyboard3()
    )

@router.callback_query(F.data == "bet_4")
async def pay_basket4(callback_query):
    await callback_query.answer()
    prices = [LabeledPrice(label="4 Броска", amount=6)]
    await callback_query.message.answer_invoice(
        title="Купить 4 броска", description="Купить 4 броска", prices=prices,
        provider_token="", payload="bet_4", currency="XTR", reply_markup=basket_pay_keyboard4()
    )

# --- БЕСПЛАТНЫЙ БРОСОК ---
@router.callback_query(F.data == "free_ball_menu")
async def callback_free_ball_menu(callback_query):
    await callback_query.answer() 
    photo = FSInputFile("IMG_20261212_162408.jpg")
    await callback_query.message.answer_photo(  
        photo=photo,
        caption=(
            "🎁 <b>Бонус от Рика!</b>\n\n"
            "Подпишись на наш канал (https://t.me/basket_channel_xdxd) и получи <b>1 бесплатный бросок</b> в подарок.\n"
            "Нажми кнопку ниже, чтобы проверить подписку и испытать удачу!"
        ),
        reply_markup=sub_check_kb(),
        parse_mode="HTML"
    )
    
@router.message(Command("free_ball"))
async def free_ball_def(message: Message):
    photo = FSInputFile("IMG_20261212_162408.jpg")
    await message.answer_photo(
        photo=photo,
        caption=
        "🎁 <b>Бонус от Рика!</b>\n\n"
        "Подпишись на наш канал (https://t.me/basket_channel_xdxd) и получи <b>1 бесплатный бросок</b> в подарок.\n"
        "Нажми кнопку ниже, чтобы проверить подписку и испытать удачу!",
        reply_markup=sub_check_kb(),
        parse_mode ="HTML"
    )

@router.message(Command("free_ball"))
async def free_ball_def(message: Message):
    photo = FSInputFile("IMG_20261212_162408.jpg")
    await message.answer_photo(
        photo=photo,
        caption=
        "🎁 <b>Бонус от Рика!</b>\n\n"
        "Подпишись на наш канал (https://t.me/basket_channel_xdxd) и получи <b>1 бесплатный бросок</b> в подарок.\n"
        "Нажми кнопку ниже, чтобы проверить подписку и испытать удачу!",
        reply_markup=sub_check_kb(),
        parse_mode ="HTML"
    )
@router.callback_query(F.data == "sub_check")
async def callback_sub_check(callback_query, state: FSMContext):
    await callback_query.answer()
    user_id = callback_query.from_user.id

    if has_used_free_ball(user_id):
        await callback_query.message.answer("❌ Вы уже использовали свой бесплатный бросок!")
        return

    result = await sub_cheack(callback_query.bot, user_id)
    if result:
        await callback_query.message.answer("✅ Вы подписаны!")
        dice_free_ball = await callback_query.message.answer_dice(emoji="🏀")
        value = dice_free_ball.dice.value

        if value >= 4:
            set_used_free_ball(user_id)
            await state.set_state(Form.username)
            await callback_query.message.answer(
                "Поздравляю! Введите свой юзернейм чтобы я мог отправить подарок\n(Пример: @username)\n"
                "Примечание: если вы измените username или введете несуществующий, я не смогу отправить подарок"
            )
        else:
            set_used_free_ball(user_id)
            await callback_query.message.answer("❌ Промах! Бесплатный мяч потрачен.")
    else:
        await callback_query.message.answer("❌ Вы не подписаны. Подпишитесь и попробуйте снова.")

# --- СЛОТЫ ---
@router.callback_query(F.data == "slots")
async def slots_menu(callback_query):
    await callback_query.answer()
    text = (
        "🎰 **Игра «Слоты»**\n\n"
        "Один прокрут стоит **8 ⭐**.\n\n"
        "**Выигрышные комбинации (3 в ряд):**\n"
        "7️⃣7️⃣7️⃣ — джекпот\n"
        "🍋🍋🍋 — три лимона\n"
        "🍇🍇🍇 — три винограда\n"
        "🅱️🅱️🅱️ — три бара\n\n"
        "Всё остальное — проигрыш."
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Купить прокрут за 8⭐", callback_data="slots_pay")]]
    )
    await callback_query.message.answer(text, reply_markup=kb, parse_mode="Markdown")

@router.message(Command("testslots"))
async def test_slots(message:Message,state:State):
    spin_slots_logic(message,state)
    slots_username_handler(message,state)

@router.callback_query(F.data == "slots_pay")
async def slots_pay(callback_query):
    await callback_query.answer()
    prices = [LabeledPrice(label="Прокрут слотов", amount=8)]
    await callback_query.message.answer_invoice(
        title="Прокрут слотов 🎰",
        description="Один прокрут слот-машины",
        prices=prices,
        provider_token="",
        payload="slots_spin",
        currency="XTR",
        reply_markup=get_keyboard()
    )

async def spin_slots_logic(message: Message, state: FSMContext):
    """Крутит слоты один раз. Вызывается после успешной оплаты."""
    dice_msg = await message.answer_dice(emoji="🎰")
    value = dice_msg.dice.value

    # Любая комбинация 3 в ряд = выигрыш — просим юз
    if value in SLOTS_WINS:
        combo = SLOTS_WINS[value]
        await state.update_data(slots_combo=combo)
        await state.set_state(Form.slots_username)
        await message.answer(
            f"""🎉 **Поздравляем! Вы выбили {combo}!**
            
            Введите свой юзернейм чтобы я мог отправить подарок\n(Пример: @username)\nПримечание: если вы измените username или введете несуществующий, я не смогу отправить подарок,""",
            parse_mode="Markdown"
        )
        return

    # Всё остальное — проигрыш
    await message.answer("😢 **Проигрыш.** Попробуйте ещё раз!")
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Крутить ещё за 8⭐", callback_data="slots_pay")]]
    )
    await message.answer("Хотите крутить ещё?", reply_markup=kb)

@router.message(Form.slots_username, F.text)
async def slots_username_handler(message: Message, state: FSMContext):
    username_text = message.text.strip()
    if not username_text.startswith("@"):
        await message.answer("❌ Введите корректный юзернейм, начинающийся с `@`:")
        return

    data = await state.get_data()
    combo = data.get("slots_combo", "неизвестно")

    await message.answer("")

    await message.bot.send_message(
        chat_id=ADMIN_ID,
        text=(
            f"🎰 **Выигрыш в слотах!**\n"
            f"Игрок: {message.from_user.full_name}\n"
            f"ID: {message.from_user.id}\n"
            f"Комбинация: {combo}\n"
            f"Юз для подарка: {username_text}"
        ),
        parse_mode="Markdown"
    )

    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Крутить ещё за 8⭐", callback_data="slots_pay")]]
    )
    await message.answer("Хотите испытать удачу ещё раз?", reply_markup=kb)
    await state.clear()

@router.message(Command("slots"))
async def slots_command(message: Message):
    text = (
        "🎰 **Игра «Слоты»**\n\n"
        "Один прокрут стоит **8 ⭐**.\n\n"
        "**Выигрышные комбинации (3 в ряд):**\n"
        "7️⃣7️⃣7️⃣ — джекпот\n"
        "🍋🍋🍋 — три лимона\n"
        "🍇🍇🍇 — три винограда\n"
        "🅱️🅱️🅱️ — три бара\n\n"
        "Всё остальное — проигрыш."
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Купить прокрут за 8⭐", callback_data="slots_pay")]]
    )
    await message.answer(text, reply_markup=kb, parse_mode="Markdown")

# --- ОСТАЛЬНЫЕ ХЕНДЛЕРЫ ---
@router.callback_query(F.data == "give_link")
async def link(callback_query):
    await callback_query.answer()
    user_id = callback_query.from_user.id
    link = f"https://t.me/{bot_username}?start=ref_{user_id}"
    await callback_query.message.answer(f"🔗 Вот твоя ссылка:\n{link}")

@router.message(F.text == "Запуск бота")
async def bot_start_button(message: Message, state: FSMContext):
    await start_com(message, state)

@router.message(F.text == "В меню 🧪")
async def back_to_menu(message: Message, state: FSMContext):
    await state.clear()
    photo = FSInputFile("IMG_20261212_145211.jpg")
    await message.answer_photo(
        photo=photo,
        caption="""Wubba lubba dub dub!
🧪 Добро пожаловать в казино Рика Санчеза. 
Тут ты можешь испытать удачу и выиграть подарки Telegram.
Жми «Играть», если осмелишься!
Пропиши /help ,что бы увидеть команды""",
        reply_markup=menu_keyboard()
    )

@router.message(F.text == "О боте")
async def about_key(message: Message, state: FSMContext):
    await state.clear()
    await about_func(message, state)

@router.message(F.text == "Выбрать игру")
async def select_key(message: Message, state: FSMContext):
    await state.clear()
    photo = FSInputFile("IMG_20261212_145207.jpg")
    await message.answer_photo(
        photo=photo,
        caption="Выбери игру🎮:",reply_markup=game_keyboard())

@router.message(F.text == "Поддержать звёздами")
async def donate_key(message: Message, state: FSMContext):
    await state.clear()
    await quantity_func(message, state)

@router.message(F.text == "Реферальная система")
async def button_ref(message: Message, state: FSMContext):
    await ref_func(message, state)

@router.callback_query(F.data == "play")
async def callback_play(callback_query):
    await callback_query.answer()
    await callback_query.message.answer("🎮 Выбери игру:", reply_markup=game_keyboard())

@router.callback_query(F.data == "basket")
async def basket_game(callback_query):
    await callback_query.answer()
    await callback_query.message.answer(
        "<b>🏀 Игра баскетбол</b>\n\n"
        "Правила просты: покупаешь броски за звёзды. Чем меньше мячей — тем выше шанс, что все залетят в кольцо!\n"
        "Если все мячи попали — забираешь <b>15 звёзд</b>! 🌟\n\n"
        "Рискнешь?",
        reply_markup=price_keyboard(),
        parse_mode="HTML"
    )

@router.callback_query(F.data == "donate")
async def don_inline(callback_query, state: FSMContext):
    await quantity_func(callback_query.message, state)

@router.callback_query(F.data == "about_bot")
async def callback_about(callback_query, state: FSMContext):
    await callback_query.answer()
    await about_func(callback_query.message, state)

@router.message(Command("start"), StateFilter("*"))
async def start_com(message: Message, state: FSMContext):
    user_id = message.from_user.id
    username = message.from_user.username
    referrer_id = None
    parts = message.text.split()
    if len(parts) > 1 and parts[1].startswith("ref_"):
        try:
            referrer_id = int(parts[1][4:])
        except ValueError:
            referrer_id = None

    if referrer_id == user_id:
        referrer_id = None

    add_user(user_id, username, referrer_id)
    await state.clear()
    
    photo = FSInputFile("IMG_20261212_145211.jpg") 
    
    await message.answer_photo(
        photo=photo,
        caption=(
            "🧪 <b>Wubba lubba dub dub!</b>\n\n"
            "Добро пожаловать в казино Рика Санчеза!\n"
            "Тут ты можешь испытать удачу и выиграть подарки Telegram.\n"
            "Жми «Играть», если осмелишься!\n"
            "Пропиши /help, чтобы увидеть команды"
        ),
        parse_mode="HTML",
        reply_markup=menu_keyboard()
    )

@router.message(Command("referal"))
async def ref_func(message: Message, state: FSMContext):
    await message.answer(
        "Тут ты можешь заработать звёзды telegram. Чтобы получить 15 звёзд, тебе нужно:\n"
        "<b>1. Собрать 3 оплаты от приглашённых</b>\n"
        "Неважно, кто платит: 3 друга по разу или 1 друг трижды. Главное — 3 оплаты\n"
        "<b>2. Отправится заявка</b>\n"
        "После того как все рефералы начислятся, вам придет уведомление что админ уже получил вашу заявку\n"
        "<b>Ждать</b>\n"
        "Подарок может придти как мгновенно, так и в течении 2-х дней",
        parse_mode="HTML", reply_markup=link_keyboard()
    )

@router.message(Command("donate"), StateFilter("*"))
async def quantity_func(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Спасибо за то, что хотите поддержать моего бота.\n"
        "Введите пожалуйста количество звезд, которое хотели бы отправить (пример: 50), если передумаете - пропишите /start"
    )
    await state.set_state(Form.quantity)

@router.message(Form.quantity, F.text)
async def check(message: Message, state: FSMContext):
    try:
        amount = int(message.text)
    except ValueError:
        await message.answer("Это не число. Введи цифру:")
        return
    prices = [LabeledPrice(label="Поддержка бота", amount=amount)]
    await message.answer_invoice(
        title="Поддержка донатом", description="Поддержать бота", prices=prices,
        provider_token="", payload="channel_support", currency="XTR", reply_markup=get_keyboard()
    )
    await state.clear()

@router.message(Command("select"), StateFilter("*"))
async def about_com(message: Message, state: FSMContext):
    await state.clear()
    photo = FSInputFile("IMG_20261212_145207.jpg")
    await message.answer_photo(
        photo=photo,
        caption="🎮 Выбери игру:", reply_markup=game_keyboard())

@router.message(Command("help"), StateFilter("*"))
async def help_com(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "🧪 <b>Меню команд Rick's Casino:</b>\n"
        "<b>/start</b> - Главное меню\n"
        "<b>/about</b> - О казино\n"
        "<b>/donate</b> - Поддержать казино звёздами\n"
        "<b>/select</b> - Выбор игры\n"
        "<b>/free_ball</b> - Получить 1 бесплатный бросок за подписку\n"
        "<b>/referal</b> - Заработать звёзды с реферальной системой\n"
        "<b>/slots</b> - Игра «Слоты»",
        parse_mode="HTML", reply_markup=osn_keyboard()
    )

@router.pre_checkout_query()
async def pre_chekout(pre_checkout_query):
    await pre_checkout_query.answer(ok=True)

@router.message(Command("test"))
async def testy_def(message: Message):
    msg = await message.answer_dice(emoji="🏀")
    await message.answer(f"value={msg.dice.value}")

@router.message(F.successful_payment)
async def succ_pay(message: Message, state: FSMContext):
    payload = message.successful_payment.invoice_payload
    if payload != "channel_support":
        user = get_user(message.from_user.id)
        if user:
            referrer_id = user[2]
            if referrer_id:
                invite_user(referrer_id)
                referrer = get_user(referrer_id)
                if referrer:
                    invited = referrer[3]
                    try:
                        await message.bot.send_message(referrer_id, "✅ Твой реферал заплатил! +1 засчитан.")
                    except Exception:
                        pass
                    if invited % 3 == 0 and invited > 0:
                        try:
                            await message.bot.send_message(
                                ADMIN_ID,
                                f"🔔 Автозаявка на 15⭐!\nЮзер: @{referrer[1]}\nID: {referrer_id}\nЗасчитано: {invited}\nВыплатить: 15⭐"
                            )
                        except Exception:
                            pass
                        try:
                            await message.bot.send_message(referrer_id, "🎉 Ещё 3 реферала — заявка отправлена!\nЖди 15⭐ до 2 дней")
                        except Exception:
                            pass

    if payload == "channel_support":
        await message.answer("Спасибо за донат!")
    elif payload == "slots_spin":
        await spin_slots_logic(message, state)
    elif payload == "bet_1":
        value1 = await message.answer_dice(emoji="🏀")
        if value1.dice.value >= 4:
            await state.set_state(Form.username)
            await message.answer("Поздравляю! Введите свой юзернейм чтобы я мог отправить подарок\n(Пример: @username)\nПримечание: если вы измените username или введете несуществующий, я не смогу отправить подарок")
        else:
            await message.answer("Промах❌ Вы проиграли!")
    elif payload == "bet_2":
        value20 = await message.answer_dice(emoji="🏀")
        value21 = await message.answer_dice(emoji="🏀")
        if value20.dice.value >= 4 and value21.dice.value >= 4:
            await state.set_state(Form.username)
            await message.answer("Поздравляю! Введите свой юзернейм чтобы я мог отправить подарок\n(Пример: @username)\nПримечание: если вы измените username или введете несуществующий, я не смогу отправить подарок")
        else:
            await message.answer("Промах❌ Вы проиграли!")
    elif payload == "bet_3":
        value30 = await message.answer_dice(emoji="🏀")
        value32 = await message.answer_dice(emoji="🏀")
        value33 = await message.answer_dice(emoji="🏀")
        if value30.dice.value >= 4 and value32.dice.value >= 4 and value33.dice.value >= 4:
            await state.set_state(Form.username)
            await message.answer("Поздравляю! Введите свой юзернейм чтобы я мог отправить подарок\n(Пример: @username)\nПримечание: если вы измените username или введете несуществующий, я не смогу отправить подарок")
        else:
            await message.answer("Промах❌ Вы проиграли!")
    elif payload == "bet_4":
        value40 = await message.answer_dice(emoji="🏀")
        value41 = await message.answer_dice(emoji="🏀")
        value42 = await message.answer_dice(emoji="🏀")
        value43 = await message.answer_dice(emoji="🏀")
        if value40.dice.value >= 4 and value41.dice.value >= 4 and value42.dice.value >= 4 and value43.dice.value >= 4:
            await state.set_state(Form.username)
            await message.answer("Поздравляю! Введите свой юзернейм чтобы я мог отправить подарок\n(Пример: @username)\nПримечание: если вы измените username или введете несуществующий, я не смогу отправить подарок")
        else:
            await message.answer("Промах❌ Вы проиграли!")

@router.message(Form.username, F.text)
async def info_user(message: Message, state: FSMContext):
    username_text = message.text
    if "@" not in username_text:
        await message.answer("Введите корректный username")
        return
    await state.update_data(username=username_text)
    await message.answer("Отлично, ожидайте подарок. Он может придти как мгновенно, так и до 2-х дней")
    await message.bot.send_message(chat_id=ADMIN_ID, text=f"Выигрыш! юз-{username_text}")
    await state.clear()

@router.message(Command("about"), StateFilter("*"))
async def about_func(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        """🎰 Rick's Casino — это казино, которое Рик открыл в одной из параллельных вселенных. 
Здесь ты можешь кидать мячи, крутить слоты и скоро взрывать бомбы! 
🎁 Выигрывай звезды и подарки. Покажи, на что ты способен!""",
        parse_mode="HTML"
    )

async def main():
    init_db()
    bot = Bot(token=Token)
    print("start...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
