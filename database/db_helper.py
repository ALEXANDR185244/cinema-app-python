import sqlite3
import hashlib

class DatabaseHelper:
    DB_NAME = "cinema.db"
    DB_VERSION = 1

    def __init__(self):
        self.init_db()

    def get_connection(self):
        conn = sqlite3.connect(self.DB_NAME, check_same_thread=False)
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("PRAGMA user_version;")
            current_version = cursor.fetchone()[0]

            if current_version < self.DB_VERSION:
                self._create_tables(cursor)
                self._seed_initial_data(cursor)
                cursor.execute(f"PRAGMA user_version = {self.DB_VERSION};")
                conn.commit()

    def _create_tables(self, cursor):
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                bio TEXT DEFAULT 'Любитель кино'
            );
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS movies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                genre TEXT NOT NULL,
                year INTEGER NOT NULL,
                description TEXT NOT NULL,
                poster_url TEXT
            );
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                movie_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                text TEXT NOT NULL,
                rating INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (movie_id) REFERENCES movies(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                movie_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                UNIQUE(movie_id, user_id),
                FOREIGN KEY (movie_id) REFERENCES movies(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );
        """)

    def _seed_initial_data(self, cursor):
        admin_pass = hashlib.sha256("admin".encode()).hexdigest()
        user_pass = hashlib.sha256("1234".encode()).hexdigest()

        cursor.execute(
            "INSERT OR IGNORE INTO users (username, password_hash, role, bio) VALUES (?, ?, ?, ?)",
            ("admin", admin_pass, "admin", "Администратор кинотеатра")
        )
        cursor.execute(
            "INSERT OR IGNORE INTO users (username, password_hash, role, bio) VALUES (?, ?, ?, ?)",
            ("viewer", user_pass, "user", "Смотрю фантастику по выходным")
        )

        sample_movies = [
            ("Интерстеллар", "Фантастика", 2014, "Команда исследователей отправляется сквозь червоточину в поисках нового дома для человечества.", "https://picsum.photos"),
            ("Начало", "Триллер", 2010, "Кобб — талантливый вор, лучший из лучших в опасном искусстве извлечения секретов из глубин подсознания.", "https://picsum.photos"),
            ("Дюна", "Фантастика", 2021, "Наследник знаменитого дома Атрейдесов отправляется на самую опасную планету во Вселенной.", "https://picsum.photos")
        ]
        cursor.executemany(
            "INSERT INTO movies (title, genre, year, description, poster_url) VALUES (?, ?, ?, ?, ?)",
            sample_movies
        )