-- Запускается один раз администратором MySQL (root). Пароля здесь нет.
-- Пользователя создайте отдельно, подставив пароль из переменной окружения (см. README).
CREATE DATABASE IF NOT EXISTS flaskr CHARACTER SET utf8mb4;
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, DROP, REFERENCES, INDEX, ALTER
  ON flaskr.* TO 'flaskr'@'localhost';
