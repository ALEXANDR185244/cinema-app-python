import sqlite3
import hashlib
import threading
from database.db_helper import DatabaseHelper


class CinemaRepository:
    def __init__(self):
        self.db = DatabaseHelper()

    def make_hash(self, text):
        return hashlib.sha256(text.encode('utf-8')).hexdigest()

    # Запуск любой функции в фоновом потоке, чтобы интерфейс не тормозил
    def run_in_thread(self, task_func, callback=None):
        def wrapper():
            res = task_func()
            if callback:
                callback(res)
        t = threading.Thread(target=wrapper, daemon=True)
        t.start()

    # Проверка логина и пароля
    def login_user(self, username, password, on_result):
        def task():
            conn = self.db.get_connection()
            cur = conn.cursor()
            pw_hash = self.make_hash(password)
            cur.execute(
                "SELECT * FROM users WHERE username = ? AND password_hash = ?",
                (username, pw_hash)
            )
            user = cur.fetchone()
            conn.close()
            return dict(user) if user else None

        self.run_in_thread(task, on_result)

    # Регистрация нового зрителя
    def register_user(self, username, password, on_result):
        def task():
            conn = self.db.get_connection()
            cur = conn.cursor()
            try:
                cur.execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, 'user')",
                    (username, self.make_hash(password))
                )
                conn.commit()
                return True
            except sqlite3.IntegrityError:
                # Такой логин уже занят
                return False
            finally:
                conn.close()

        self.run_in_thread(task, on_result)

    def update_user_bio(self, user_id, new_bio, on_done):
        def task():
            conn = self.db.get_connection()
            conn.execute("UPDATE users SET bio = ? WHERE id = ?", (new_bio, user_id))
            conn.commit()
            conn.close()

        self.run_in_thread(task, on_done)

    # Получаем список всех фильмов и считаем средний рейтинг из таблицы комментариев
    def fetch_movies(self, on_result):
        def task():
            conn = self.db.get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT movies.*, ROUND(AVG(comments.rating), 1) as rating
                FROM movies
                LEFT JOIN comments ON movies.id = comments.movie_id
                GROUP BY movies.id
                ORDER BY movies.id DESC
            """)
            rows = cur.fetchall()
            conn.close()
            return [dict(r) for r in rows]

        self.run_in_thread(task, on_result)

    def create_movie(self, title, genre, year, desc, poster, on_done):
        def task():
            # Если ссылку на картинку не ввели, ставим случайную заглушку
            img = poster if poster != "" else f"https://picsum.photos{title}/300/450"
            conn = self.db.get_connection()
            conn.execute(
                "INSERT INTO movies (title, genre, year, description, poster_url) VALUES (?, ?, ?, ?, ?)",
                (title, genre, year, desc, img)
            )
            conn.commit()
            conn.close()

        self.run_in_thread(task, on_done)

    def remove_movie(self, movie_id, on_done):
        def task():
            conn = self.db.get_connection()
            conn.execute("DELETE FROM movies WHERE id = ?", (movie_id,))
            conn.commit()
            conn.close()

        self.run_in_thread(task, on_done)

    # Работа с лайками (избранным)
    def get_user_favorites(self, user_id, on_result):
        def task():
            conn = self.db.get_connection()
            cur = conn.cursor()
            cur.execute("SELECT movie_id FROM favorites WHERE user_id = ?", (user_id,))
            ids = [row["movie_id"] for row in cur.fetchall()]
            conn.close()
            return ids

        self.run_in_thread(task, on_result)

    def switch_favorite(self, user_id, movie_id, on_done):
        def task():
            conn = self.db.get_connection()
            cur = conn.cursor()
            cur.execute("SELECT id FROM favorites WHERE user_id = ? AND movie_id = ?", (user_id, movie_id))
            exists = cur.fetchone()
            if exists:
                cur.execute("DELETE FROM favorites WHERE user_id = ? AND movie_id = ?", (user_id, movie_id))
            else:
                cur.execute("INSERT INTO favorites (user_id, movie_id) VALUES (?, ?)", (user_id, movie_id))
            conn.commit()
            conn.close()

        self.run_in_thread(task, on_done)

    # Комментарии к фильму
    def fetch_comments(self, movie_id, on_result):
        def task():
            conn = self.db.get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT comments.*, users.username 
                FROM comments
                JOIN users ON comments.user_id = users.id
                WHERE comments.movie_id = ?
                ORDER BY comments.id DESC
            """, (movie_id,))
            data = [dict(r) for r in cur.fetchall()]
            conn.close()
            return data

        self.run_in_thread(task, on_result)

    def post_comment(self, movie_id, user_id, text, rating, on_done):
        def task():
            conn = self.db.get_connection()
            conn.execute(
                "INSERT INTO comments (movie_id, user_id, text, rating) VALUES (?, ?, ?, ?)",
                (movie_id, user_id, text, rating)
            )
            conn.commit()
            conn.close()

        self.run_in_thread(task, on_done)