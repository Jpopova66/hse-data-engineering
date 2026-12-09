-- База выдуманного магазина: категории, товары, заказы за полгода.
-- Выполняется автоматически при первом старте контейнера PostgreSQL
-- (каталог /docker-entrypoint-initdb.d).

CREATE TABLE categories (
    id   SERIAL PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE products (
    id          SERIAL PRIMARY KEY,
    name        TEXT NOT NULL,
    category_id INT REFERENCES categories (id),
    price       NUMERIC(10, 2) NOT NULL
);

CREATE TABLE orders (
    id         SERIAL PRIMARY KEY,
    product_id INT REFERENCES products (id),
    quantity   INT NOT NULL,
    order_date DATE NOT NULL,
    city       TEXT NOT NULL
);

INSERT INTO categories (name) VALUES
    ('Электроника'), ('Одежда'), ('Продукты'), ('Книги'), ('Спорт');

INSERT INTO products (name, category_id, price) VALUES
    ('Смартфон X1',      1, 29990.00),
    ('Ноутбук Pro',      1, 89990.00),
    ('Наушники Air',     1,  7990.00),
    ('Футболка',         2,  1490.00),
    ('Джинсы',           2,  3990.00),
    ('Куртка зимняя',    2,  9990.00),
    ('Кофе зерновой',    3,   890.00),
    ('Шоколад',          3,   190.00),
    ('Чай зелёный',      3,   390.00),
    ('Роман "Мастер"',   4,   690.00),
    ('Учебник по SQL',   4,  1290.00),
    ('Комикс',           4,   490.00),
    ('Гантели 10 кг',    5,  2990.00),
    ('Коврик для йоги',  5,  1590.00),
    ('Велосипед',        5, 24990.00);

SELECT setseed(0.42);

-- ~8 заказов в день с июня по ноябрь 2026
INSERT INTO orders (product_id, quantity, order_date, city)
SELECT
    1 + floor(random() * 15),
    1 + floor(random() * 5),
    d::date,
    (ARRAY['Москва', 'Санкт-Петербург', 'Казань', 'Новосибирск', 'Екатеринбург'])
        [1 + floor(random() * 5)]
FROM generate_series('2026-06-01'::date, '2026-11-30'::date, '1 day') AS d,
     generate_series(1, 8) AS n;

-- Витрина для чартов: заказы с названиями и суммой.
-- В Superset будем делать dataset по этому view.
CREATE VIEW order_items AS
SELECT
    o.id,
    o.order_date,
    o.city,
    o.quantity,
    p.name  AS product,
    p.price,
    c.name  AS category,
    (o.quantity * p.price) AS amount
FROM orders o
JOIN products p   ON p.id = o.product_id
JOIN categories c ON c.id = p.category_id;

