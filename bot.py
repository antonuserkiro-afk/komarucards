import asyncio
import random
import logging
import os
from datetime import datetime

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import FSInputFile

from config import *
from database import *
from userbot import start_userbot

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
init_db()

IMAGES_DIR = "cards_images"


# ================= УТИЛИТЫ =================

def get_random_image(rarity: str):
    folder = os.path.join(IMAGES_DIR, rarity)
    if not os.path.exists(folder):
        return None
    files = [f for f in os.listdir(folder) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif'))]
    if not files:
        return None
    chosen = random.choice(files)
    return os.path.join(folder, chosen)


def get_rarity_by_weight():
    rarities = list(RARITY_WEIGHTS.keys())
    weights = list(RARITY_WEIGHTS.values())
    return random.choices(rarities, weights=weights)[0]


def format_time(seconds):
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def has_trigger_word(text: str) -> bool:
    if not text:
        return False
    text_lower = text.lower()
    for word in TRIGGER_WORDS:
        if word.lower() in text_lower:
            return True
    return False


# ================= ВЫДАЧА КАРТЫ =================

async def give_card_to_user(
    user_id: int,
    user_name: str,
    chat_id: int = None,
    reply_to_message_id: int = None
):
    """
    Универсальная функция выдачи карты.
    Вызывается как из aiogram-хэндлеров, так и из Telethon-userbot'а.
    """
    register_user(user_id, user_name)
    user = get_user(user_id)
    if not user:
        await bot.send_message(chat_id or user_id, "❌ Ошибка: пользователь не найден")
        return

    name, rating, coins, wins, losses, last_claim = user
    now = int(datetime.now().timestamp())

    # Проверка кулдауна
    if now - last_claim < COOLDOWN_SECONDS:
        remaining = COOLDOWN_SECONDS - (now - last_claim)
        msg = f"⏳ {user_name}, комару не была найдена, попробуй снова через {format_time(remaining)}"
        if chat_id:
            await bot.send_message(chat_id, msg, reply_to_message_id=reply_to_message_id)
        else:
            await bot.send_message(user_id, msg)
        return

    # Выбор редкости и картинки
    rarity = get_rarity_by_weight()
    image_path = get_random_image(rarity)
    if not image_path:
        err = "❌ Ошибка: нет картинок для этой редкости. Сообщите администратору."
        if chat_id:
            await bot.send_message(chat_id, err, reply_to_message_id=reply_to_message_id)
        else:
            await bot.send_message(user_id, err)
        return

    # Расчёт наград
    min_coins, max_coins, rating_points = REWARD[rarity]
    coins_earned = random.randint(min_coins, max_coins)
    rating_earned = rating_points

    update_user_stats(user_id, rating_earned, coins_earned, now)
    card_name = os.path.splitext(os.path.basename(image_path))[0]
    add_card(user_id, card_name, rarity)

    # Отправка карты
    photo = FSInputFile(image_path)
    caption = (
        f"✨ {user_name} нашёл новую карту!\n\n"
        f"🃏 {card_name}\n"
        f"⭐ Редкость: {rarity.upper()}\n"
        f"🪙 +{coins_earned} монет\n"
        f"🏆 +{rating_earned} очков рейтинга"
    )

    if chat_id:
        await bot.send_photo(
            chat_id,
            photo=photo,
            caption=caption,
            reply_to_message_id=reply_to_message_id
        )
    else:
        await bot.send_photo(user_id, photo=photo, caption=caption)


# ================= КОМАНДЫ =================

@dp.message(Command("start"))
async def start(message: types.Message):
    register_user(message.from_user.id, message.from_user.full_name)
    await message.answer(
        "🦟 Добро пожаловать в Komaru Cards!\n\n"
        "Просто напиши в группе любое слово из списка:\n"
        "комар, комару, комары, комариха\n"
        "И я выдам тебе карточку!\n"
        "У каждого свой кулдаун — 1 час!\n\n"
        "/profile — твой профиль\n"
        "/top — рейтинг игроков\n"
        "/balance — твои монеты"
    )


@dp.message(Command("komaru"))
async def komaru(message: types.Message):
    await give_card_to_user(
        user_id=message.from_user.id,
        user_name=message.from_user.full_name,
        chat_id=message.chat.id,
        reply_to_message_id=message.message_id
    )


@dp.message(Command("profile"))
async def profile(message: types.Message):
    user = get_user(message.from_user.id)
    if not user:
        await message.answer("Сначала получи карту, написав 'комар' в группе!")
        return
    name, rating, coins, wins, losses, last_claim = user
    cards = get_user_cards(message.from_user.id)
    now = int(datetime.now().timestamp())
    if now - last_claim < COOLDOWN_SECONDS:
        remaining = COOLDOWN_SECONDS - (now - last_claim)
        cooldown_text = f"⏳ До следующей карты: {format_time(remaining)}"
    else:
        cooldown_text = "✅ Можно получать карту!"

    await message.answer(
        f"👤 {name}\n"
        f"🏆 Рейтинг: {rating}\n"
        f"🪙 Монет: {coins}\n"
        f"✅ Побед: {wins}\n"
        f"❌ Поражений: {losses}\n"
        f"🃏 Карт: {len(cards)}\n"
        f"\n{cooldown_text}"
    )


@dp.message(Command("balance"))
async def balance(message: types.Message):
    user = get_user(message.from_user.id)
    if not user:
        await message.answer("Ты ещё не играл. Напиши 'комар' в группе!")
        return
    await message.answer(f"🪙 У тебя {user[2]} монет.")


@dp.message(Command("top"))
async def top(message: types.Message):
    top_players = get_top_players()
    if not top_players:
        await message.answer("Пока никого нет... Напишите 'комар' в группе!")
        return
    text = "🏆 ТОП ИГРОКОВ (по рейтингу):\n\n"
    for i, (user_id, name, rating, coins) in enumerate(top_players, 1):
        text += f"{i}. {name} — {rating} очков (🪙{coins})\n"
    await message.answer(text)


# ================= ОБЫЧНЫЕ СООБЩЕНИЯ (от людей) =================

@dp.message()
async def handle_all_messages(message: types.Message):
    # Игнорируем сообщения от любого бота (включая себя)
    # От целевого бота сообщения всё равно не придут — это ограничение Telegram API.
    # Их ловит userbot в userbot.py
    if message.from_user and message.from_user.is_bot:
        return

    if message.chat.type in ["group", "supergroup"] and message.text:
        if has_trigger_word(message.text):
            user_name = (
                message.from_user.full_name
                or message.from_user.username
                or "Unknown"
            )
            await give_card_to_user(
                user_id=message.from_user.id,
                user_name=user_name,
                chat_id=message.chat.id,
                reply_to_message_id=message.message_id
            )


# ================= ЗАПУСК =================

async def main():
    # Одновременно запускаем:
    # 1. Aiogram polling (команды + обычные сообщения от людей)
    # 2. Telethon userbot (ловит сообщения от целевого бота)
    await asyncio.gather(
        dp.start_polling(bot),
        start_userbot()
    )


if __name__ == "__main__":
    asyncio.run(main())