import os

import click
import pymysql
from flask import current_app, g


def get_db():
    """Соединение с MySQL на время запроса. Параметры — из конфига/окружения."""
    if 'db' not in g:
        cfg = current_app.config
        if not cfg['MYSQL_PASSWORD']:
            raise RuntimeError(
                'Не задана переменная окружения MYSQL_PASSWORD '
                '(пароль к MySQL не хранится в коде)'
            )
        g.db = pymysql.connect(
            host=cfg['MYSQL_HOST'],
            port=cfg['MYSQL_PORT'],
            user=cfg['MYSQL_USER'],
            password=cfg['MYSQL_PASSWORD'],
            database=cfg['MYSQL_DATABASE'],
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor,  # строки как словари
            autocommit=False,
        )

    return g.db


def execute(sql, args=()):
    """Выполнить запрос и вернуть курсор.

    В sqlite3 db.execute() возвращал результат прямо с соединения,
    в PyMySQL результат получают через курсор: cur.fetchone()/fetchall().
    """
    cur = get_db().cursor()
    cur.execute(sql, args)
    return cur


def close_db(e=None):
    db = g.pop('db', None)

    if db is not None:
        db.close()


def init_db():
    db = get_db()

    with current_app.open_resource('schema.sql') as f:
        script = f.read().decode('utf8')

    # убираем строки-комментарии, чтобы они не мешали разбивке по ';'
    script = '\n'.join(
        line for line in script.splitlines() if not line.lstrip().startswith('--')
    )

    # PyMySQL выполняет одну команду за раз (аналога executescript нет)
    with db.cursor() as cur:
        for statement in script.split(';'):
            if statement.strip():
                cur.execute(statement)
    db.commit()


@click.command('init-db')
def init_db_command():
    """Clear the existing data and create new tables."""
    init_db()
    click.echo('Initialized the database.')


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
