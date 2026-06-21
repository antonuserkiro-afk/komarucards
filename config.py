# Токен вашего бота (получить у @BotFather)
BOT_TOKEN = "8621995029:AAHWhKfYJ-_5-f40kXRrQ6ZmFOAbdDqrJEk"

# ID целевого ИИ-бота, за которым следит userbot
TARGET_BOT_ID = 6444735563

# Триггер-слова (будут искаться в любом месте сообщения)
TRIGGER_WORDS = ["комар", "комару", "комары", "комариха"]

# Кулдаун в секундах (3600 = 1 час)
COOLDOWN_SECONDS = 3600

# Награды за редкость: (мин. монет, макс. монет, очки рейтинга)
REWARD = {
    "common":    (1, 5, 1),
    "uncommon":  (5, 10, 2),
    "rare":      (10, 20, 5),
    "epic":      (20, 40, 10),
    "mythic":    (40, 80, 20),
    "legendary": (80, 150, 50),
    "fabulous":  (150, 300, 100)
}

# Веса для выбора редкости (чем больше число, тем выше шанс)
RARITY_WEIGHTS = {
    "common": 50,
    "uncommon": 25,
    "rare": 15,
    "epic": 8,
    "mythic": 4,
    "legendary": 2,
    "fabulous": 1
}

# ===== НАСТРОЙКИ USERBOT (Telethon) =====
# Получить API_ID и API_HASH здесь: https://my.telegram.org → API development tools
API_ID = 36477621                 # замени на свой (целое число)
API_HASH = "f293f07378d42ad176821c69ec0412b9"     # замени на свой (строка)
PHONE = "+79939908529"            # номер телефона аккаунта-userbot

# ID группы, в которой оба бота. Для supergroup — с префиксом -100
# Узнать можно через @RawDataBot или @userinfobot в группе
GROUP_ID = -1002696868701