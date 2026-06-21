import sqlite3

DB_NAME = "komaru.db"


def init_db():
    """Создаёт таблицы, если их нет"""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        name TEXT,
        rating INTEGER DEFAULT 0,
        coins INTEGER DEFAULT 0,
        wins INTEGER DEFAULT 0,
        losses INTEGER DEFAULT 0,
        last_claim INTEGER DEFAULT 0
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS cards (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        card_name TEXT,
        rarity TEXT,
        FOREIGN KEY (user_id) REFERENCES users (user_id)
    )
    """)
    conn.commit()
    conn.close()


def register_user(user_id: int, name: str):
    """Регистрирует пользователя, если его нет"""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("INSERT OR IGNORE INTO users (user_id, name) VALUES (?, ?)", (user_id, name))
    conn.commit()
    conn.close()


def get_user(user_id: int):
    """Возвращает данные пользователя или None"""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute(
        "SELECT name, rating, coins, wins, losses, last_claim FROM users WHERE user_id = ?",
        (user_id,)
    )
    user = cur.fetchone()
    conn.close()
    return user


def update_user_stats(user_id: int, rating_delta: int, coins_delta: int, last_claim: int):
    """Обновляет статистику пользователя"""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        UPDATE users
        SET rating = rating + ?, coins = coins + ?, last_claim = ?
        WHERE user_id = ?
    """, (rating_delta, coins_delta, last_claim, user_id))
    conn.commit()
    conn.close()


def add_card(user_id: int, card_name: str, rarity: str):
    """Добавляет карту пользователю"""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO cards (user_id, card_name, rarity) VALUES (?, ?, ?)",
        (user_id, card_name, rarity)
    )
    conn.commit()
    conn.close()


def get_user_cards(user_id: int):
    """Возвращает все карты пользователя"""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT card_name, rarity FROM cards WHERE user_id = ?", (user_id,))
    cards = cur.fetchall()
    conn.close()
    return cards


def get_top_players(limit: int = 10):
    """Возвращает топ игроков по рейтингу"""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute(
        "SELECT user_id, name, rating, coins FROM users ORDER BY rating DESC LIMIT ?",
        (limit,)
    )
    top = cur.fetchall()
    conn.close()
    return top