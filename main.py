import asyncio
import nest_asyncio
import random
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

nest_asyncio.apply()

# Твой рабочий токен
TOKEN = '8662627720:AAFkYDor3NZ5kMNxIJWSX9PnSV8YfIax3c8'
bot = Bot(token=TOKEN)
dp = Dispatcher()

# ----------------- НАСТРОЙКИ КАНАЛА -----------------
YOUR_CHANNEL_ID = '@DistorsioneSolareLunare'
# -----------------------------------------------------

# База данных игроков в памяти
players = {}

# Главное меню бота
main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="⚡️ КЛИКНУТЬ!"), KeyboardButton(text="🎰 Казино Лудомана")],
        [KeyboardButton(text="🛒 Магазин Бонусов"), KeyboardButton(text="ℹ️ Мой Баланс")]
    ],
    resize_keyboard=True
)

# Клавиатура магазина бонусов
def get_shop_keyboard():
    buttons = [
        [InlineKeyboardButton(text="🚀 Супер-сообщение (Среднее) | 💰 50", callback_data="buy_super")],
        [InlineKeyboardButton(text="🔥 Мега-сообщение (Большое) | 💰 150", callback_data="buy_mega")],
        [InlineKeyboardButton(text="🛒 ЯДЕРНЫЙ КЛИК! (ГИГАНТСКОЕ) | 💰 500", callback_data="buy_nuke")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def check_player(user_id):
    if user_id not in players:
        players[user_id] = {
            "clicks": 20, 
            "buffered_clicks": 0
        }

@dp.message(Command("start"))
async def start_cmd(message: Message):
    check_player(message.from_user.id)
    await message.answer(
        f"👋 Привет, {message.from_user.first_name}!\n\n"
        f"Ты в интерактивном боте. Твои действия транслируются в канал {YOUR_CHANNEL_ID}!\n\n"
        "Кликай, копи нано-клики, рискуй в казино и взрывай канал супер-ударами!",
        reply_markup=main_keyboard
    )

# 1. СКОРОСТНОЙ КЛИК (Трансляция пачками по 15 кликов)
@dp.message(F.text == "⚡️ КЛИКНУТЬ!")
async def process_click(message: Message):
    user_id = message.from_user.id
    check_player(user_id)
    
    players[user_id]["clicks"] += 1
    players[user_id]["buffered_clicks"] += 1
    
    user_username = f"@{message.from_user.username}" if message.from_user.username else message.from_user.first_name
    await message.answer(f"➕ 1 нано-клик! Твой баланс: *{players[user_id]['clicks']}*", parse_mode="Markdown")
    
    if players[user_id]["buffered_clicks"] >= 15:
        players[user_id]["buffered_clicks"] = 0
        try:
            await bot.send_message(
                chat_id=YOUR_CHANNEL_ID,
                text=f"⚡️ Игрок {user_username} жестко тапает! Накликал еще +15 нано-кликов! 🔥"
            )
        except Exception as e:
            print(f"Ошибка канала: {e}")

# 2. ИНФО О БАЛАНСЕ
@dp.message(F.text == "ℹ️ Мой Баланс")
async def show_balance(message: Message):
    user_id = message.from_user.id
    check_player(user_id)
    await message.answer(f"💰 Ваш текущий баланс: *{players[user_id]['clicks']}* нано-кликов.", parse_mode="Markdown")

# 3. МАГАЗИН БОНУСОВ
@dp.message(F.text == "🛒 Магазин Бонусов")
async def open_shop(message: Message):
    await message.answer("🛒 *МАГАЗИН ГИГАНТСКИХ УДАРОВ В КАНАЛ*\n\nПокупай бонусы, чтобы занять ВСЮ ленту канала сообщениями в высоту:", parse_mode="Markdown", reply_markup=get_shop_keyboard())

# ОБРАБОТКА ПОКУПКИ СУПЕР-УДАРОВ
@dp.callback_query(F.data.startswith("buy_"))
async def process_shop(callback: CallbackQuery):
    user_id = callback.from_user.id
    check_player(user_id)
    user_username = f"@{callback.from_user.username}" if callback.from_user.username else callback.from_user.first_name
    
    balance = players[user_id]["clicks"]
    
    try:
        # СУПЕР-СООБЩЕНИЕ (СРЕДНЕЕ)
        if callback.data == "buy_super" and balance >= 50:
            players[user_id]["clicks"] -= 50
            await callback.message.answer("🚀 Среднее супер-сообщение отправлено!")
            
            super_text = (
                "🚀 ✨ *СУПЕР-СООБЩЕНИЕ* ✨ 🚀\n"
                "🔷──────────────────🔷\n\n"
                f"😎 Игрок {user_username} ворвался в ленту!\n"
                "Он потратил 50 нано-кликов.\n\n"
                "🔷──────────────────🔷"
            )
            await bot.send_message(YOUR_CHANNEL_ID, super_text, parse_mode="Markdown")
        
        # МЕГА-СООБЩЕНИЕ (БОЛЬШОЕ В ВЫСОТУ)
        elif callback.data == "buy_mega" and balance >= 150:
            players[user_id]["clicks"] -= 150
            await callback.message.answer("🔥 Большое мега-сообщение отправлено!")
            
            mega_text = (
                "🚨🚨🚨 *ВНИМАНИЕ ВСЕМ* 🚨🚨🚨\n"
                "🔥 *МЕГА-УДАР КАПСОМ активирован!* 🔥\n"
                "⬇️\n"
                "⬇️\n"
                "⬇️\n"
                f"🤖 ПОДПИСЧИКИ, СМОТРИТЕ НА НЕГО!\n"
                f"👑 Пользователь {user_username} РАЗРЯДИЛ БАЛАНС!\n"
                "Он потратил 150 нано-кликов на этот post!\n"
                "⬆️\n"
                "⬆️\n"
                "⚡️⚡️⚡️⚡️⚡️⚡️⚡️⚡️⚡️⚡️⚡️⚡️⚡️⚡️"
            )
            await bot.send_message(YOUR_CHANNEL_ID, mega_text, parse_mode="Markdown")
            
        # ЯДЕРНЫЙ ВЗРЫВ (ГИГАНТСКОЕ НА НЕСКОЛЬКО ЭКРАНОВ)
        elif callback.data == "buy_nuke" and balance >= 500:
            players[user_id]["clicks"] -= 500
            await callback.message.answer("☢️ ГИГАНТСКИЙ ЯДЕРНЫЙ ВЗРЫВ ОТПРАВЛЕН В КАНАЛ!")
            
            nuke_text = (
                "☢️ 💣 *Я Д Е Р Н Ы Й   В З Р Ы В* 💣 ☢️\n"
                "⚠️ *ЛЕНТА КАНАЛА УНИЧТОЖЕНА В ВЫСОТУ!* ⚠️\n"
                "💥\n💥\n💥\n💥\n💥\n💥\n💥\n💥\n💥\n💥\n💥\n💥\n💥\n💥\n💥\n"
                f"🔥 ПОЛЬЗОВАТЕЛЬ {user_username} СЖЕГ 500 НАНО-КЛИКОВ!!! 🔥\n"
                "💥\n💥\n💥\n💥\n💥\n💥\n💥\n💥\n💥\n💥\n💥\n💥\n💥\n💥\n💥\n"
                "☢️ ЧАТ ПОЛНОСТЬЮ ВЫЖЖЕН РАДИАЦИЕЙ!!! ☢️"
            )
            await bot.send_message(YOUR_CHANNEL_ID, nuke_text, parse_mode="Markdown")
        else:
            await callback.answer(f"❌ Недостаточно нано-кликов! У тебя всего {balance}", show_alert=True)
            
    except Exception as e:
        print(f"Ошибка магазина: {e}")
        await callback.message.answer("⚠️ Ошибка отправки. Возможно, Telegram блокирует частые посты. Подожди 5 секунд!")
        
    await callback.answer()

# 4. КАЗИНО ЛУДОМАНА С ОТЧЕТОМ В КАНАЛ
@dp.message(F.text == "🎰 Казино Лудомана")
async def process_casino(message: Message):
    user_id = message.from_user.id
    check_player(user_id)
    user_username = f"@{message.from_user.username}" if message.from_user.username else message.from_user.first_name
    
    current_clicks = players[user_id]["clicks"]
    
    if current_clicks < 20:
        await message.answer("❌ Минимальная ставка в казино — 20 нано-кликов! Иди покликай!")
        return

    bet = random.randint(20, max(20, int(current_clicks / 2)))
    
    try:
        if random.choice([True, False]):
            win_amount = bet * 2
            players[user_id]["clicks"] += win_amount
            await message.answer(f"🎰 Ты выиграл! *+{win_amount}* нано-кликов!\nБаланс: {players[user_id]['clicks']}", parse_mode="Markdown")
            await bot.send_message(YOUR_CHANNEL_ID, f"🎰 📈 Пользователь {user_username} только что ВЫИГРАЛ *{win_amount}* нано-кликов в казино бота! 💰", parse_mode="Markdown")
        else:
            players[user_id]["clicks"] -= bet
            await message.answer(f"🎰 Эх, проигрыш... *-{bet}* нано-кликов.\nБаланс: {players[user_id]['clicks']}", parse_mode="Markdown")
            await bot.send_message(YOUR_CHANNEL_ID, f"🎰 📉 Лудоман {user_username} только что СЛИЛ *{bet}* нано-кликов в казино бота! 💸", parse_mode="Markdown")
    except Exception as e:
        print(f"Ошибка казино: {e}")
        await message.answer("⚠️ Бот временно заблокирован за спам. Подожди 5 секунд!")

async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
