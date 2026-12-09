SET NAMES utf8mb4;
-- База службы доставки: выполняется при первом старте контейнера MySQL.
-- В compose подключается в /docker-entrypoint-initdb.d, база delivery
-- создаётся переменной MYSQL_DATABASE.

CREATE TABLE deliveries (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    courier      VARCHAR(100) NOT NULL,
    district     VARCHAR(100) NOT NULL,
    orders_count INT NOT NULL,
    rating       DECIMAL(3, 2) NOT NULL,
    delivery_date DATE NOT NULL
);

-- ~500 доставок за полгода (рекурсивный CTE — аналог generate_series)
INSERT INTO deliveries (courier, district, orders_count, rating, delivery_date)
WITH RECURSIVE seq AS (
    SELECT 1 AS n
    UNION ALL
    SELECT n + 1 FROM seq WHERE n < 500
)
SELECT
    ELT(1 + FLOOR(RAND() * 8),
        'Анна', 'Борис', 'Вера', 'Григорий',
        'Дарья', 'Егор', 'Жанна', 'Иван'),
    ELT(1 + FLOOR(RAND() * 5),
        'Центр', 'Север', 'Юг', 'Запад', 'Восток'),
    1 + FLOOR(RAND() * 12),
    ROUND(3.5 + RAND() * 1.5, 2),
    DATE_SUB('2026-11-30', INTERVAL FLOOR(RAND() * 180) DAY)
FROM seq;

