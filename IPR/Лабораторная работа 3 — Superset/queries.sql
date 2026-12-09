-- 1. Выручка по месяцам
SELECT date_trunc('month',o.order_date) AS month,
       SUM(o.quantity*p.price) AS revenue
FROM orders o JOIN products p ON p.id=o.product_id
GROUP BY 1 ORDER BY 1;

-- 2. Топ-5 товаров
SELECT p.name,SUM(o.quantity*p.price) AS revenue
FROM orders o JOIN products p ON p.id=o.product_id
GROUP BY p.name ORDER BY revenue DESC LIMIT 5;

-- 3. Средний чек по городам в текущей учебной модели:
-- каждая строка orders имеет уникальный id и описывает отдельный заказ.
SELECT o.city,ROUND(AVG(o.quantity*p.price),2) AS avg_check
FROM orders o JOIN products p ON p.id=o.product_id
GROUP BY o.city ORDER BY avg_check DESC;

-- Универсальное решение для модели с несколькими позициями на один заказ:
-- сначала группировать строки по order_id и city, затем AVG(order_total).
-- В текущей схеме роль order_id выполняет o.id.
WITH checks AS (
  SELECT o.id AS order_id,o.city,SUM(o.quantity*p.price) AS order_total
  FROM orders o JOIN products p ON p.id=o.product_id
  GROUP BY o.id,o.city
)
SELECT city,ROUND(AVG(order_total),2) AS avg_check
FROM checks GROUP BY city ORDER BY avg_check DESC;

-- Независимая сверка
SELECT COUNT(*) AS rows,COUNT(DISTINCT id) AS orders,
       SUM(amount) AS revenue
FROM order_items;
SELECT category,SUM(amount) AS revenue FROM order_items
GROUP BY category ORDER BY revenue DESC;
SELECT city,COUNT(*) AS orders,SUM(amount) AS revenue FROM order_items
GROUP BY city ORDER BY orders DESC;

-- Новые заказы: использовать только один раз после фиксации исходных итогов.
-- INSERT INTO orders(product_id,quantity,order_date,city)
-- SELECT 1+floor(random()*15),1+floor(random()*5),'2026-12-09','Москва'
-- FROM generate_series(1,50);

