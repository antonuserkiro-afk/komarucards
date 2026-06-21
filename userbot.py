import logging
from telethon import TelegramClient, events
from telethon.tl.types import User as TLUser

from config import API_ID, API_HASH, PHONE, TARGET_BOT_ID, TRIGGER_WORDS

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("userbot")


def has_trigger_word(text: str) -> bool:
    if not text:
        return False
    text_lower = text.lower()
    return any(w.lower() in text_lower for w in TRIGGER_WORDS)


async def start_userbot():
    """Запускает Telethon-клиент и слушает ВСЕ группы."""
    client = TelegramClient("userbot_session", API_ID, API_HASH)

    @client.on(events.NewMessage())
    async def handler(event):
        # Нас интересуют ТОЛЬКО группы
        if not event.is_group and not event.is_channel:
            return

        try:
            sender = await event.get_sender()
        except Exception as e:
            logger.warning(f"Не удалось получить отправителя: {e}")
            return

        # Проверяем, что это сообщение от целевого бота
        if not sender or sender.id != TARGET_BOT_ID:
            return

        text = event.message.text or event.message.message or ""
        if not has_trigger_word(text):
            return

        chat = await event.get_chat()
        chat_title = getattr(chat, 'title', f'chat_{event.chat_id}')
        logger.info(f"🎯 Триггер от целевого бота в группе '{chat_title}': {text!r}")

        # ВАЖНО: карта выдается САМОМУ ЦЕЛЕВОМУ БОТУ
        target_user = sender
        
        user_name = (
            target_user.first_name
            or target_user.username
            or f"Bot_{target_user.id}"
        )

        logger.info(f"🎁 Выдаём карту целевому боту: {user_name} (ID: {target_user.id})")

        # Импортируем здесь, чтобы избежать циклических импортов
        from bot import give_card_to_user

        # НЕ передаём reply_to_message_id — aiogram не может reply на сообщения от ботов
        await give_card_to_user(
            user_id=target_user.id,
            user_name=user_name,
            chat_id=event.chat_id
        )
        logger.info(f"✅ Карта выдана целевому боту в группе '{chat_title}'")

    # Запуск
    await client.start(phone=PHONE)
    me = await client.get_me()
    logger.info(f"✅ Userbot запущен: {me.first_name} (@{me.username}, ID: {me.id})")

    # Выводим список групп
    groups_count = 0
    async for dialog in client.iter_dialogs():
        if dialog.is_group or dialog.is_channel:
            groups_count += 1
            logger.info(f"   📍 Группа: {dialog.name} (ID: {dialog.id})")
    logger.info(f"📊 Всего групп/каналов: {groups_count}")
    logger.info("👂 Слушаю все группы...")

    await client.run_until_disconnected()