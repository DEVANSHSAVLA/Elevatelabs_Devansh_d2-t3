-- 1. Basic SELECT with WHERE
-- Retrieve users from New York
SELECT * FROM Users WHERE state = 'NY';

-- 2. Aggregations (SUM, AVG) with GROUP BY
-- Calculate total sales per user
SELECT u.name, SUM(o.total_amount) as total_spent
FROM Users u
JOIN Orders o ON u.user_id = o.user_id
GROUP BY u.name;

-- 3. JOINS (INNER, LEFT)
-- List all orders with user names and order details (Inner Join)
SELECT o.order_id, u.name, o.order_date, o.total_amount
FROM Orders o
INNER JOIN Users u ON o.user_id = u.user_id
ORDER BY o.order_date;

-- List all products and any orders they might have (Left Join)
SELECT p.name, COUNT(od.order_id) as times_ordered
FROM Products p
LEFT JOIN OrderDetails od ON p.product_id = od.product_id
GROUP BY p.name;

-- 4. Subqueries
-- Find users who have spent more than the average spending
SELECT name, total_spent
FROM (
    SELECT u.name, SUM(o.total_amount) as total_spent
    FROM Users u
    JOIN Orders o ON u.user_id = o.user_id
    GROUP BY u.name
) AS user_spending
WHERE total_spent > (SELECT AVG(total_amount) FROM Orders);

-- 5. Creating Views
-- Create a view for easy access to order summaries
CREATE VIEW IF NOT EXISTS OrderSummary AS
SELECT o.order_id, u.name AS user_name, o.order_date, o.total_amount
FROM Orders o
JOIN Users u ON u.user_id = o.user_id;

-- Select from the View
SELECT * FROM OrderSummary;
