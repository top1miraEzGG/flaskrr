# Flaskr — блог на Flask

Учебный блог по официальному руководству Flask (пакеты `auth` и `blog`, MySQL).

## Запуск (Windows)

### 1. MySQL (один раз, от имени root)

Пароль приложения хранится только в переменной окружения.

PowerShell:
```
$env:MYSQL_PASSWORD = "придумайте_пароль"
mysql -u root -p -e "CREATE USER IF NOT EXISTS 'flaskr'@'localhost' IDENTIFIED BY '$env:MYSQL_PASSWORD'"
mysql -u root -p < setup_mysql.sql
```

bash:
```
export MYSQL_PASSWORD='придумайте_пароль'
mysql -u root -p -e "CREATE USER IF NOT EXISTS 'flaskr'@'localhost' IDENTIFIED BY '$MYSQL_PASSWORD'"
mysql -u root -p < setup_mysql.sql
```

Необязательные переменные: `MYSQL_HOST` (127.0.0.1), `MYSQL_PORT` (3306), `MYSQL_USER` (flaskr), `MYSQL_DATABASE` (flaskr).

### 2. Приложение

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
flask --app flaskr init-db
flask --app flaskr run --debug
```

`MYSQL_PASSWORD` должен быть задан в том же терминале, где запускаете `flask`.

Приложение откроется на http://127.0.0.1:5000

## Что доработано

| # | Правка | Где |
|---|--------|-----|
| 1 | Приветствие пользователя рядом с Log Out (`g.user['username']`) | `templates/base.html` |
| 2 | Заголовок поста обязателен: `required` в форме + flash-ошибка над формой | `blog/create.html`, `blog/update.html` |
| 3 | `try/except pymysql.MySQLError` при вставке поста → `flash(..., 'error')` → redirect на `/create` | `blog.py` |
| 4 | Счётчик постов на главной (`posts\|length`) | `blog/index.html` |
| 5 | Стили flash-сообщений: класс `flash error` по категории сообщения | `base.html`, `static/style.css` |
| 6 | Теги к постам: таблицы `tags` и `post_tags` (многие-ко-многим), теги заранее в `schema.sql`, выбор в форме, показ на главной | `schema.sql`, `blog.py`, `blog/create.html`, `blog/index.html` |
| 7 | Переезд SQLite → MySQL: `db.py` (PyMySQL, настройки из окружения), `schema.sql` (InnoDB, внешние ключи с `ON DELETE CASCADE`, таблица `likes` с `PRIMARY KEY (user_id, post_id)`), плейсхолдеры `%s` | `db.py`, `schema.sql`, `blog.py`, `auth.py`, `__init__.py` |

## Пояснения

- `g.user` — текущий пользователь, заполняется в `load_logged_in_user` на каждый запрос.
- `flash()` — кладёт сообщение (с категорией) в сессию, показывается один раз.
- `pymysql.MySQLError` — базовый класс ошибок MySQL-драйвера.
- `|length` — Jinja-фильтр, длина списка.
- `required` — HTML-атрибут: браузер не отправит пустое поле.
- `tags` — справочник тегов, `post_tags` — связка пост ↔ тег (многие-ко-многим).
- `GROUP_CONCAT(... SEPARATOR ',')` — собирает теги поста в одну строку, в шаблоне она режется по запятой.
- После изменения `schema.sql` базу нужно пересоздать: `flask --app flaskr init-db` (старые данные удалятся).
