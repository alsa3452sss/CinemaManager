import sqlite3
from flask import Flask, render_template_string, request, redirect, url_for

app = Flask(__name__)
DB_NAME = "cinema.db"


# --- РАБОТА С БАЗОЙ ДАННЫХ ---
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # Таблица фильмов
    c.execute('''CREATE TABLE IF NOT EXISTS movies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    genre TEXT,
                    duration INTEGER
                )''')

    # Таблица сеансов
    c.execute('''CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    movie_id INTEGER,
                    hall TEXT,
                    start_time TEXT,
                    price INTEGER,
                    rows INTEGER DEFAULT 5,
                    cols INTEGER DEFAULT 8,
                    FOREIGN KEY(movie_id) REFERENCES movies(id)
                )''')

    # Таблица бронирований (билетов)
    c.execute('''CREATE TABLE IF NOT EXISTS bookings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    row_num INTEGER,
                    col_num INTEGER,
                    customer_name TEXT,
                    UNIQUE(session_id, row_num, col_num),
                    FOREIGN KEY(session_id) REFERENCES sessions(id)
                )''')

    # Наполняем тестовыми данными, если база пустая
    c.execute("SELECT COUNT(*) FROM movies")
    if c.fetchone()[0] == 0:
        c.executemany("INSERT INTO movies (title, genre, duration) VALUES (?, ?, ?)", [
            ("Дюна: Часть вторая", "Фантастика, приключения", 166),
            ("Интерстеллар", "Фантастика, драма", 169),
            ("Джентльмены", "Криминал, комедия", 113)
        ])
        c.executemany("INSERT INTO sessions (movie_id, hall, start_time, price, rows, cols) VALUES (?, ?, ?, ?, ?, ?)",
                      [
                          (1, "Зал 1 (IMAX)", "18:30", 550, 6, 10),
                          (1, "Зал 2", "21:45", 400, 5, 8),
                          (2, "Зал 1 (IMAX)", "15:00", 500, 6, 10),
                          (3, "VIP Зал", "20:00", 800, 4, 6)
                      ])
    conn.commit()
    conn.close()


# --- HTML-ШАБЛОН ИНТЕРФЕЙСА ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Кинотеатр — Учет билетов</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, sans-serif; background: #121212; color: #f0f0f0; margin: 0; padding: 20px; }
        .container { max-width: 900px; margin: 0 auto; }
        h1, h2, h3 { color: #ff9800; }
        nav { background: #1e1e1e; padding: 15px; border-radius: 8px; margin-bottom: 20px; display: flex; gap: 20px; }
        nav a { color: #fff; text-decoration: none; font-weight: bold; }
        nav a:hover { color: #ff9800; }
        .card { background: #1e1e1e; padding: 20px; border-radius: 8px; margin-bottom: 15px; border: 1px solid #333; }
        .session-btn { display: inline-block; background: #ff9800; color: #000; padding: 8px 15px; border-radius: 5px; text-decoration: none; font-weight: bold; margin: 5px 5px 0 0; }
        .session-btn:hover { background: #e68900; }

        /* Схема зала */
        .screen { background: linear-gradient(to bottom, #fff, #444); height: 15px; width: 70%; margin: 20px auto 40px; border-radius: 50% 50% 0 0; text-align: center; color: #888; font-size: 12px; padding-top: 20px; }
        .hall { display: flex; flex-direction: column; align-items: center; gap: 8px; margin-bottom: 25px; }
        .row { display: flex; gap: 8px; align-items: center; }
        .row-label { width: 55px; font-size: 13px; color: #aaa; }
        .seat-label { cursor: pointer; }
        .seat-label input { display: none; }
        .seat { width: 34px; height: 34px; background: #2e7d32; border-radius: 6px; display: flex; align-items: center; justify-content: center; font-size: 12px; font-weight: bold; transition: 0.2s; }
        .seat-label input:checked + .seat { background: #ff9800; color: #000; transform: scale(1.1); }
        .seat.occupied { background: #c62828; cursor: not-allowed; opacity: 0.6; }

        input[type="text"], input[type="number"], select { padding: 10px; border-radius: 5px; border: 1px solid #444; background: #2a2a2a; color: #fff; margin-right: 10px; }
        button { padding: 10px 20px; background: #ff9800; border: none; border-radius: 5px; font-weight: bold; cursor: pointer; }
        button:hover { background: #e68900; }
        .btn-danger { background: #c62828; color: #fff; padding: 5px 10px; font-size: 12px; }
        table { width: 100%; border-collapse: collapse; margin-top: 10px; }
        th, td { padding: 10px; border-bottom: 1px solid #333; text-align: left; }
    </style>
</head>
<body>
<div class="container">
    <nav>
        <a href="/">🎬 Афиша и сеансы</a>
        <a href="/bookings">🎟 Все билеты ({{ total_tickets }})</a>
        <a href="/admin">⚙️ Добавить фильм / сеанс</a>
    </nav>

    {% if page == 'home' %}
        <h1>Расписание сеансов</h1>
        {% for movie in movies %}
            <div class="card">
                <h2>{{ movie.title }}</h2>
                <p style="color: #aaa;">Жанр: {{ movie.genre }} | Длительность: {{ movie.duration }} мин.</p>
                <div>
                    {% for s in movie.sessions %}
                        <a class="session-btn" href="/session/{{ s.id }}">
                            {{ s.start_time }} • {{ s.hall }} ({{ s.price }} ₽)
                        </a>
                    {% else %}
                        <span style="color: #777;">Нет доступных сеансов</span>
                    {% endfor %}
                </div>
            </div>
        {% endfor %}

    {% elif page == 'session' %}
        <div class="card">
            <h2>{{ session.title }}</h2>
            <p><b>{{ session.hall }}</b> | Время: <b>{{ session.start_time }}</b> | Цена билета: <b>{{ session.price }} ₽</b></p>

            <div class="screen">ЭКРАН</div>

            <form method="POST">
                <div class="hall">
                    {% for r in range(1, session.rows + 1) %}
                        <div class="row">
                            <span class="row-label">Ряд {{ r }}</span>
                            {% for c in range(1, session.cols + 1) %}
                                {% if (r, c) in occupied %}
                                    <div class="seat occupied" title="Место занято">{{ c }}</div>
                                {% else %}
                                    <label class="seat-label">
                                        <input type="checkbox" name="seats" value="{{ r }}-{{ c }}">
                                        <div class="seat">{{ c }}</div>
                                    </label>
                                {% endif %}
                            {% endfor %}
                        </div>
                    {% endfor %}
                </div>

                <div style="text-align: center; margin-top: 20px;">
                    <input type="text" name="customer_name" placeholder="Имя зрителя" required>
                    <button type="submit">Забронировать выбранные места</button>
                </div>
            </form>
        </div>

    {% elif page == 'bookings' %}
        <h1>Проданные и забронированные билеты</h1>
        <div class="card">
            <table>
                <tr>
                    <th>ID</th>
                    <th>Фильм</th>
                    <th>Зал и время</th>
                    <th>Место</th>
                    <th>Зритель</th>
                    <th>Цена</th>
                    <th>Действие</th>
                </tr>
                {% for b in bookings %}
                <tr>
                    <td>#{{ b.id }}</td>
                    <td>{{ b.title }}</td>
                    <td>{{ b.hall }} ({{ b.start_time }})</td>
                    <td>Ряд {{ b.row_num }}, Место {{ b.col_num }}</td>
                    <td>{{ b.customer_name }}</td>
                    <td>{{ b.price }} ₽</td>
                    <td>
                        <form method="POST" action="/cancel/{{ b.id }}" style="margin:0;">
                            <button type="submit" class="btn-danger">Отменить</button>
                        </form>
                    </td>
                </tr>
                {% endfor %}
            </table>
        </div>

    {% elif page == 'admin' %}
        <h1>Управление репертуаром</h1>
        <div class="card">
            <h3>Добавить новый фильм</h3>
            <form method="POST" action="/add_movie">
                <input type="text" name="title" placeholder="Название фильма" required>
                <input type="text" name="genre" placeholder="Жанр" required>
                <input type="number" name="duration" placeholder="Минут" required style="width: 90px;">
                <button type="submit">Добавить фильм</button>
            </form>
        </div>

        <div class="card">
            <h3>Добавить сеанс</h3>
            <form method="POST" action="/add_session">
                <select name="movie_id" required>
                    {% for m in all_movies %}
                        <option value="{{ m.id }}">{{ m.title }}</option>
                    {% endfor %}
                </select>
                <input type="text" name="hall" placeholder="Зал (напр. Зал 1)" required>
                <input type="text" name="start_time" placeholder="Время (19:00)" required style="width: 110px;">
                <input type="number" name="price" placeholder="Цена ₽" required style="width: 90px;">
                <button type="submit">Создать сеанс</button>
            </form>
        </div>
    {% endif %}
</div>
</body>
</html>
"""


# --- МАРШРУТЫ ПРИЛОЖЕНИЯ ---
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
