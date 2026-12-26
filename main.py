import tkinter as tk
from tkinter import ttk, messagebox
from database.repository import CinemaRepository
from resources.strings import Strings
from resources.theme import LightTheme, DarkTheme, Dimens

repo = CinemaRepository()
current_user = None
is_dark = False
reg_mode = False


def get_theme():
    return DarkTheme if is_dark else LightTheme


class CinemaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(Strings.APP_TITLE)
        self.geometry("460x720")
        self.minsize(400, 600)
        self.show_login()

    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()
        t = get_theme()
        self.configure(bg=t.BG)

    def toggle_theme(self, reload_func):
        global is_dark
        is_dark = not is_dark
        reload_func()

    # --- ЭКРАН ВХОДА И РЕГИСТРАЦИИ ---
    def show_login(self):
        global reg_mode
        self.clear_window()
        t = get_theme()

        top_bar = tk.Frame(self, bg=t.BG)
        top_bar.pack(fill="x", padx=Dimens.PAD_M, pady=Dimens.PAD_S)
        tk.Button(
            top_bar, text="Сменить тему", bg=t.CARD, fg=t.FG,
            command=lambda: self.toggle_theme(self.show_login)
        ).pack(side="right")

        box = tk.Frame(self, bg=t.CARD, padx=Dimens.PAD_L, pady=Dimens.PAD_L)
        box.pack(expand=True, fill="x", padx=30)

        title_lbl = Strings.REGISTER_TITLE if reg_mode else Strings.LOGIN_TITLE
        tk.Label(box, text=title_lbl, font=("Arial", 16, "bold"), bg=t.CARD, fg=t.FG).pack(pady=10)

        tk.Label(box, text=Strings.USERNAME_HINT, bg=t.CARD, fg=t.FG).pack(anchor="w")
        login_entry = tk.Entry(box, font=("Arial", 11))
        login_entry.pack(fill="x", pady=5)

        tk.Label(box, text=Strings.PASSWORD_HINT, bg=t.CARD, fg=t.FG).pack(anchor="w")
        pass_entry = tk.Entry(box, show="*", font=("Arial", 11))
        pass_entry.pack(fill="x", pady=5)

        def submit():
            global reg_mode
            u = login_entry.get().strip()
            p = pass_entry.get().strip()
            if u == "" or p == "":
                messagebox.showerror("Ошибка", Strings.ERR_EMPTY_FIELDS)
                return

            if reg_mode:
                def on_reg(ok):
                    def ui_update():
                        global reg_mode
                        if ok:
                            messagebox.showinfo("Успех", "Регистрация прошла успешно! Войдите в аккаунт.")
                            reg_mode = False
                            self.show_login()
                        else:
                            messagebox.showerror("Ошибка", Strings.ERR_USER_EXISTS)
                    self.after(0, ui_update)

                repo.register_user(u, p, on_reg)
            else:
                def on_login(user):
                    def ui_update():
                        global current_user
                        if user:
                            current_user = user
                            self.show_main()
                        else:
                            messagebox.showerror("Ошибка", Strings.ERR_AUTH)
                    self.after(0, ui_update)

                repo.login_user(u, p, on_login)

        def switch():
            global reg_mode
            reg_mode = not reg_mode
            self.show_login()

        btn_text = Strings.REGISTER_BTN if reg_mode else Strings.LOGIN_BTN
        tk.Button(
            box, text=btn_text, bg=t.ACCENT, fg=t.BTN_TEXT,
            font=("Arial", 11, "bold"), command=submit
        ).pack(fill="x", pady=12)

        switch_text = Strings.SWITCH_TO_LOGIN if reg_mode else Strings.SWITCH_TO_REG
        tk.Button(box, text=switch_text, bg=t.CARD, fg=t.ACCENT, bd=0, command=switch).pack()

        tk.Label(
            box, text="Тест: admin / admin  или  viewer / 1234",
            font=("Arial", 9), bg=t.CARD, fg="gray"
        ).pack(pady=(15, 0))

    # --- ГЛАВНЫЙ ЭКРАН С ВКЛАДКАМИ ---
    def show_main(self):
        self.clear_window()
        t = get_theme()
        is_admin = (current_user["role"] == "admin")

        # Верхняя панель
        header = tk.Frame(self, bg=t.ACCENT, height=45)
        header.pack(fill="x")
        tk.Label(
            header, text=f"{Strings.APP_TITLE} ({current_user['username']})",
            bg=t.ACCENT, fg=t.BTN_TEXT, font=("Arial", 11, "bold")
        ).pack(side="left", padx=10, pady=8)

        def logout():
            global current_user
            current_user = None
            self.show_login()

        tk.Button(header, text="Выход", bg=t.CARD, fg=t.FG, command=logout).pack(side="right", padx=6, pady=6)
        tk.Button(
            header, text="Тема", bg=t.CARD, fg=t.FG,
            command=lambda: self.toggle_theme(self.show_main)
        ).pack(side="right", padx=2, pady=6)

        # Нижняя панель навигации (кнопки вкладок)
        nav_bar = tk.Frame(self, bg=t.CARD, bd=1, relief="raised")
        nav_bar.pack(side="bottom", fill="x")

        content_area = tk.Frame(self, bg=t.BG)
        content_area.pack(expand=True, fill="both", padx=Dimens.PAD_M, pady=Dimens.PAD_M)

        def clear_content():
            for w in content_area.winfo_children():
                w.destroy()

        # Вкладка 1 и 2: Афиша / Избранное
        def open_feed(only_fav=False):
            clear_content()
            title = Strings.NAV_FAV if only_fav else Strings.NAV_FEED
            tk.Label(content_area, text=title, font=("Arial", 14, "bold"), bg=t.BG, fg=t.FG).pack(anchor="w", pady=(0, 8))

            canvas = tk.Canvas(content_area, bg=t.BG, highlightthickness=0)
            scrollbar = ttk.Scrollbar(content_area, orient="vertical", command=canvas.yview)
            scroll_frame = tk.Frame(canvas, bg=t.BG)

            scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
            canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)

            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            def render_list(movies, fav_ids):
                def draw():
                    items = [m for m in movies if m["id"] in fav_ids] if only_fav else movies
                    if not items:
                        tk.Label(scroll_frame, text="Список пока пуст", bg=t.BG, fg=t.FG).pack(pady=20)
                        return

                    for m in items:
                        card = tk.Frame(scroll_frame, bg=t.CARD, padx=10, pady=10, bd=1, relief="solid")
                        card.pack(fill="x", pady=5)

                        rate_str = f"★ {m['rating']}/10" if m["rating"] else "Нет оценок"
                        tk.Label(
                            card, text=f"{m['title']} ({m['year']}) — {rate_str}",
                            font=("Arial", 12, "bold"), bg=t.CARD, fg=t.FG
                        ).pack(anchor="w")
                        tk.Label(card, text=f"Жанр: {m['genre']}", font=("Arial", 9), bg=t.CARD, fg="gray").pack(anchor="w")
                        tk.Label(
                            card, text=m["description"], wraplength=360, justify="left",
                            bg=t.CARD, fg=t.FG
                        ).pack(anchor="w", pady=4)

                        btn_row = tk.Frame(card, bg=t.CARD)
                        btn_row.pack(fill="x", pady=(4, 0))

                        tk.Button(
                            btn_row, text="Подробнее и отзывы", bg=t.ACCENT, fg=t.BTN_TEXT,
                            command=lambda item=m: self.show_movie_detail(item)
                        ).pack(side="left")

                        liked = m["id"] in fav_ids
                        like_txt = "♥ В избранном" if liked else "♡ В избранное"
                        tk.Button(
                            btn_row, text=like_txt, bg=t.CARD, fg=t.DANGER if liked else t.FG,
                            command=lambda mid=m["id"]: repo.switch_favorite(
                                current_user["id"], mid, lambda _: self.after(0, lambda: open_feed(only_fav))
                            )
                        ).pack(side="right")

                self.after(0, draw)

            repo.fetch_movies(
                lambda movies: repo.get_user_favorites(
                    current_user["id"],
                    lambda favs: render_list(movies, favs)
                )
            )

        # Вкладка 3: Профиль
        def open_profile():
            clear_content()
            tk.Label(content_area, text=Strings.NAV_PROFILE, font=("Arial", 14, "bold"), bg=t.BG, fg=t.FG).pack(anchor="w", pady=8)

            card = tk.Frame(content_area, bg=t.CARD, padx=15, pady=15)
            card.pack(fill="x")

            tk.Label(card, text=f"Логин: {current_user['username']}", font=("Arial", 12, "bold"), bg=t.CARD, fg=t.FG).pack(anchor="w")
            role_name = "Администратор" if is_admin else "Зритель"
            tk.Label(card, text=f"Роль: {role_name}", bg=t.CARD, fg="gray").pack(anchor="w", pady=(0, 10))

            tk.Label(card, text="О себе:", bg=t.CARD, fg=t.FG).pack(anchor="w")
            bio_box = tk.Text(card, height=4, font=("Arial", 10))
            bio_box.insert("1.0", current_user["bio"])
            bio_box.pack(fill="x", pady=5)

            def save_bio():
                new_text = bio_box.get("1.0", "end").strip()
                repo.update_user_bio(
                    current_user["id"], new_text,
                    lambda _: self.after(0, lambda: messagebox.showinfo("Готово", Strings.PROFILE_SAVED))
                )
                current_user["bio"] = new_text

            tk.Button(card, text="Сохранить изменения", bg=t.ACCENT, fg=t.BTN_TEXT, command=save_bio).pack(pady=8)

         # Вкладка 4: Панель администратора
        def open_admin():
            clear_content()
            tk.Label(content_area, text=Strings.ADD_MOVIE_TITLE, font=("Arial", 14, "bold"), bg=t.BG, fg=t.FG).pack(anchor="w", pady=5)

            form = tk.Frame(content_area, bg=t.CARD, padx=10, pady=10)
            form.pack(fill="x")

            tk.Label(form, text="Название *:", bg=t.CARD, fg=t.FG).pack(anchor="w")
            e_title = tk.Entry(form)
            e_title.pack(fill="x")

            tk.Label(form, text="Жанр *:", bg=t.CARD, fg=t.FG).pack(anchor="w")
            e_genre = tk.Entry(form)
            e_genre.pack(fill="x")

            tk.Label(form, text="Год выпуска *:", bg=t.CARD, fg=t.FG).pack(anchor="w")
            e_year = tk.Entry(form)
            e_year.pack(fill="x")

            tk.Label(form, text="Описание *:", bg=t.CARD, fg=t.FG).pack(anchor="w")
            e_desc = tk.Entry(form)
            e_desc.pack(fill="x")

            def add_movie():
                title = e_title.get().strip()
                genre = e_genre.get().strip()
                year = e_year.get().strip()
                desc = e_desc.get().strip()

                if title == "" or genre == "" or year == "" or desc == "":
                    messagebox.showerror("Ошибка", Strings.ERR_EMPTY_FIELDS)
                    return
                if not year.isdigit():
                    messagebox.showerror("Ошибка", Strings.ERR_INVALID_YEAR)
                    return

                def after_add(_):
                    self.after(0, lambda: (messagebox.showinfo("Успех", Strings.MOVIE_ADDED), open_admin()))

                repo.create_movie(title, genre, int(year), desc, "", after_add)

            tk.Button(form, text="Добавить фильм", bg=t.ACCENT, fg=t.BTN_TEXT, command=add_movie).pack(fill="x", pady=8)

            tk.Label(content_area, text="Удаление фильмов из БД:", font=("Arial", 11, "bold"), bg=t.BG, fg=t.FG).pack(anchor="w", pady=(10, 4))
            list_box = tk.Frame(content_area, bg=t.BG)
            list_box.pack(fill="both", expand=True)

            def load_del_list(movies):
                def draw():
                    for m in movies:
                        row = tk.Frame(list_box, bg=t.CARD, pady=4, padx=6)
                        row.pack(fill="x", pady=2)
                        tk.Label(row, text=f"{m['title']} ({m['year']})", bg=t.CARD, fg=t.FG).pack(side="left")
                        tk.Button(
                            row, text="Удалить", bg=t.DANGER, fg=t.BTN_TEXT,
                            command=lambda mid=m["id"]: repo.remove_movie(mid, lambda _: self.after(0, open_admin))
                        ).pack(side="right")
                self.after(0, draw)

            repo.fetch_movies(load_del_list)

        # Кнопки нижней навигации
        tk.Button(nav_bar, text=Strings.NAV_FEED, bg=t.CARD, fg=t.FG, command=lambda: open_feed(False)).pack(side="left", expand=True, fill="x", ipady=6)
        tk.Button(nav_bar, text=Strings.NAV_FAV, bg=t.CARD, fg=t.FG, command=lambda: open_feed(True)).pack(side="left", expand=True, fill="x", ipady=6)
        tk.Button(nav_bar, text=Strings.NAV_PROFILE, bg=t.CARD, fg=t.FG, command=open_profile).pack(side="left", expand=True, fill="x", ipady=6)
        if is_admin:
            tk.Button(nav_bar, text=Strings.NAV_ADMIN, bg=t.CARD, fg=t.FG, command=open_admin).pack(side="left", expand=True, fill="x", ipady=6)

        open_feed(False)

    # --- ЭКРАН ДЕТАЛЕЙ ФИЛЬМА И ОТЗЫВОВ ---
    def show_movie_detail(self, movie):
        self.clear_window()
        t = get_theme()

        top = tk.Frame(self, bg=t.ACCENT)
        top.pack(fill="x")
        tk.Button(top, text="← Назад", bg=t.CARD, fg=t.FG, command=self.show_main).pack(side="left", padx=8, pady=6)
        tk.Label(top, text=movie["title"], bg=t.ACCENT, fg=t.BTN_TEXT, font=("Arial", 11, "bold")).pack(side="left", padx=6)

        body = tk.Frame(self, bg=t.BG)
        body.pack(fill="both", expand=True, padx=Dimens.PAD_M, pady=Dimens.PAD_M)

        info_card = tk.Frame(body, bg=t.CARD, padx=10, pady=10)
        info_card.pack(fill="x")
        tk.Label(info_card, text=f"{movie['title']} ({movie['year']})", font=("Arial", 14, "bold"), bg=t.CARD, fg=t.FG).pack(anchor="w")
        tk.Label(info_card, text=f"Жанр: {movie['genre']}", bg=t.CARD, fg="gray").pack(anchor="w")
        tk.Label(info_card, text=movie["description"], wraplength=400, justify="left", bg=t.CARD, fg=t.FG).pack(anchor="w", pady=6)

        review_form = tk.Frame(body, bg=t.CARD, padx=10, pady=10)
        review_form.pack(fill="x", pady=8)

        tk.Label(review_form, text="Ваша оценка (от 1 до 10):", bg=t.CARD, fg=t.FG).pack(anchor="w")
        rating_scale = tk.Scale(review_form, from_=1, to=10, orient="horizontal", bg=t.CARD, fg=t.FG)
        rating_scale.set(8)
        rating_scale.pack(fill="x")

        tk.Label(review_form, text="Текст комментария:", bg=t.CARD, fg=t.FG).pack(anchor="w")
        comment_entry = tk.Entry(review_form)
        comment_entry.pack(fill="x", pady=4)

        def send_comment():
            txt = comment_entry.get().strip()
            if txt == "":
                messagebox.showerror("Ошибка", Strings.ERR_EMPTY_FIELDS)
                return
            repo.post_comment(
                movie["id"], current_user["id"], txt, rating_scale.get(),
                lambda _: self.after(0, lambda: self.show_movie_detail(movie))
            )

        tk.Button(review_form, text="Отправить отзыв", bg=t.ACCENT, fg=t.BTN_TEXT, command=send_comment).pack(fill="x", pady=4)

        tk.Label(body, text="Отзывы зрителей:", font=("Arial", 11, "bold"), bg=t.BG, fg=t.FG).pack(anchor="w")
        comments_box = tk.Frame(body, bg=t.BG)
        comments_box.pack(fill="both", expand=True)

        def load_comments(comments):
            def draw():
                if not comments:
                    tk.Label(comments_box, text="Пока нет отзывов. Будьте первым!", bg=t.BG, fg="gray").pack(anchor="w")
                    return
                for c in comments:
                    c_frame = tk.Frame(comments_box, bg=t.CARD, padx=8, pady=6, bd=1, relief="solid")
                    c_frame.pack(fill="x", pady=3)
                    tk.Label(
                        c_frame, text=f"{c['username']} — Оценка: {c['rating']}/10",
                        font=("Arial", 9, "bold"), bg=t.CARD, fg=t.ACCENT
                    ).pack(anchor="w")
                    tk.Label(c_frame, text=c["text"], wraplength=380, justify="left", bg=t.CARD, fg=t.FG).pack(anchor="w")
            self.after(0, draw)

        repo.fetch_comments(movie["id"], load_comments)


if __name__ == "__main__":
    app = CinemaApp()
    app.mainloop()