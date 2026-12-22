-- ============================================================
-- Minion demo data
-- Run:  psql -U postgres -d postgres -f db/seed.sql
-- Safe to re-run: wipes the data first, keeps the tables.
-- ============================================================

TRUNCATE support_tickets, payments, order_items, orders,
         products, customers, employees, departments
    RESTART IDENTITY CASCADE;

-- ------------------------------------------------------------
-- Departments
-- ------------------------------------------------------------
INSERT INTO departments (department_id, department_name, location, budget) VALUES
    (1, 'Sales',        'New York',   500000.00),
    (2, 'Engineering',  'Austin',    1200000.00),
    (3, 'Support',      'Remote',     300000.00),
    (4, 'Marketing',    'Chicago',    450000.00),
    (5, 'Finance',      'New York',   250000.00);

-- ------------------------------------------------------------
-- Employees (managers first, then their reports)
-- ------------------------------------------------------------
INSERT INTO employees (employee_id, department_id, manager_id, first_name, last_name,
                       email, job_title, salary, hire_date, employment_status) VALUES
    (1,  1, NULL, 'Alice', 'Chen',    'alice.chen@minion.io',    'Sales Director',        145000.00, '2019-03-04', 'active'),
    (2,  2, NULL, 'Ravi',  'Patel',   'ravi.patel@minion.io',    'Engineering Manager',   160000.00, '2018-07-16', 'active'),
    (3,  3, NULL, 'Maria', 'Lopez',   'maria.lopez@minion.io',   'Support Lead',           95000.00, '2020-01-13', 'active'),
    (10, 4, NULL, 'Nina',  'Haddad',  'nina.haddad@minion.io',   'Marketing Manager',     110000.00, '2019-11-25', 'active'),
    (12, 5, NULL, 'Grace', 'Tan',     'grace.tan@minion.io',     'Finance Manager',       125000.00, '2017-05-08', 'active'),
    (4,  1, 1,    'James', 'Wright',  'james.wright@minion.io',  'Account Executive',      85000.00, '2021-02-15', 'active'),
    (5,  1, 1,    'Priya', 'Nair',    'priya.nair@minion.io',    'Account Executive',      82000.00, '2022-06-01', 'active'),
    (6,  2, 2,    'Tom',   'Becker',  'tom.becker@minion.io',    'Backend Engineer',      120000.00, '2021-09-20', 'active'),
    (7,  2, 2,    'Sara',  'Kim',     'sara.kim@minion.io',      'Frontend Engineer',     115000.00, '2022-04-11', 'active'),
    (8,  3, 3,    'Dan',   'Okafor',  'dan.okafor@minion.io',    'Support Agent',          60000.00, '2023-01-09', 'active'),
    (9,  3, 3,    'Lena',  'Fischer', 'lena.fischer@minion.io',  'Support Agent',          58000.00, '2023-08-14', 'active'),
    (11, 4, 10,   'Oscar', 'Reyes',   'oscar.reyes@minion.io',   'Content Specialist',     70000.00, '2024-03-18', 'active'),
    (13, 1, 1,    'Hana',  'Yildiz',  'hana.yildiz@minion.io',   'Sales Associate',        64000.00, '2025-02-03', 'on_leave');

-- ------------------------------------------------------------
-- Customers
-- ------------------------------------------------------------
INSERT INTO customers (customer_id, customer_name, email, phone, city, country, created_at) VALUES
    (1,  'Northwind Traders',     'orders@northwind.example',   '+1-415-555-0101', 'San Francisco', 'USA',         '2025-04-02 09:12+00'),
    (2,  'Bluepeak Studio',       'hello@bluepeak.example',     '+1-212-555-0102', 'New York',      'USA',         '2025-06-19 14:40+00'),
    (3,  'Kestrel Logistics',     'ops@kestrel.example',        '+44-20-5555-0103','London',        'UK',          '2025-08-27 08:05+00'),
    (4,  'Solstice Coffee Co.',   'buy@solstice.example',       '+1-503-555-0104', 'Portland',      'USA',         '2025-10-11 17:22+00'),
    (5,  'Harbor & Vine',         'team@harborvine.example',    '+61-2-5555-0105', 'Sydney',        'Australia',   '2025-12-03 11:58+00'),
    (6,  'Lumen Health',          'procurement@lumen.example',  '+1-312-555-0106', 'Chicago',       'USA',         '2026-01-15 10:31+00'),
    (7,  'Arctic Fox Outfitters', 'supply@arcticfox.example',   '+46-8-555-0107',  'Stockholm',     'Sweden',      '2026-02-22 13:09+00'),
    (8,  'Meridian Architects',   'admin@meridian.example',     '+1-617-555-0108', 'Boston',        'USA',         '2026-03-30 16:45+00'),
    (9,  'Saffron Kitchen',       'orders@saffron.example',     '+91-80-5555-0109','Bengaluru',     'India',       '2026-05-07 07:18+00'),
    (10, 'Pinecrest Schools',     'finance@pinecrest.example',  '+1-720-555-0110', 'Denver',        'USA',         '2026-06-24 12:00+00');

-- ------------------------------------------------------------
-- Products
-- ------------------------------------------------------------
INSERT INTO products (product_id, product_name, category, price, stock_quantity, is_active) VALUES
    (1,  'Aurora Laptop 14"',           'Electronics', 1299.00,  40, TRUE),
    (2,  'Nimbus Wireless Mouse',       'Electronics',   39.90, 250, TRUE),
    (3,  'Pulse Mechanical Keyboard',   'Electronics',  129.00, 120, TRUE),
    (4,  'Vertex 27" Monitor',          'Electronics',  349.00,  60, TRUE),
    (5,  'Echo Bluetooth Speaker',      'Audio',         89.50, 150, TRUE),
    (6,  'Studio Over-Ear Headphones',  'Audio',        199.00,  80, TRUE),
    (7,  'Trail Runner Backpack',       'Accessories',   74.99, 200, TRUE),
    (8,  'Insulated Water Bottle',      'Accessories',   24.50, 400, TRUE),
    (9,  'Merino Wool Socks (3-pack)',  'Apparel',       29.00, 300, TRUE),
    (10, 'Rain Shell Jacket',           'Apparel',      149.00,  90, TRUE),
    (11, 'Desk Lamp Pro',               'Home Office',   59.00, 110, TRUE),
    (12, 'Ergo Office Chair',           'Home Office',  429.00,  35, TRUE),
    (13, 'Legacy USB-C Hub',            'Electronics',   49.00,   0, FALSE);

-- ------------------------------------------------------------
-- Orders (employee_id = sales rep who handled it)
-- ------------------------------------------------------------
INSERT INTO orders (order_id, customer_id, employee_id, order_date, status) VALUES
    (1,  1,  4, '2026-09-12 14:23+00', 'delivered'),
    (2,  2,  5, '2026-09-18 09:47+00', 'delivered'),
    (3,  3,  4, '2026-09-25 16:02+00', 'delivered'),
    (4,  4,  1, '2026-10-01 11:15+00', 'delivered'),
    (5,  5,  5, '2026-10-06 18:38+00', 'delivered'),
    (6,  6,  4, '2026-10-11 08:55+00', 'cancelled'),
    (7,  7,  1, '2026-10-15 13:27+00', 'delivered'),
    (8,  8,  5, '2026-10-19 10:04+00', 'delivered'),
    (9,  9,  4, '2026-10-24 15:41+00', 'shipped'),
    (10, 10, 1, '2026-10-29 12:19+00', 'delivered'),
    (11, 1,  5, '2026-11-03 09:33+00', 'delivered'),
    (12, 3,  4, '2026-11-08 17:06+00', 'processing'),
    (13, 5,  1, '2026-11-12 11:52+00', 'shipped'),
    (14, 2,  5, '2026-11-17 14:14+00', 'delivered'),
    (15, 6,  4, '2026-11-21 16:48+00', 'cancelled'),
    (16, 8,  1, '2026-11-27 10:26+00', 'delivered'),
    (17, 9,  5, '2026-12-02 13:05+00', 'delivered'),
    (18, 10, 4, '2026-12-07 09:58+00', 'pending'),
    (19, 4,  1, '2026-12-12 15:37+00', 'processing'),
    (20, 7,  5, '2026-12-18 12:44+00', 'pending');

-- ------------------------------------------------------------
-- Order items (unit_price taken from the product catalogue)
-- ------------------------------------------------------------
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
SELECT v.order_id, v.product_id, v.quantity, p.price
FROM (VALUES
    (1, 1, 1), (1, 2, 2), (1, 3, 1),
    (2, 5, 1), (2, 6, 1),
    (3, 4, 2), (3, 11, 1), (3, 2, 1),
    (4, 12, 3), (4, 11, 3),
    (5, 8, 10), (5, 9, 5),
    (6, 1, 1),
    (7, 10, 2), (7, 7, 1), (7, 9, 3),
    (8, 6, 4), (8, 5, 2),
    (9, 2, 5), (9, 3, 5), (9, 8, 5),
    (10, 1, 2), (10, 4, 2), (10, 12, 2),
    (11, 3, 1), (11, 2, 1),
    (12, 7, 4), (12, 8, 4),
    (13, 4, 1), (13, 11, 2),
    (14, 12, 1), (14, 9, 2), (14, 8, 2),
    (15, 6, 1),
    (16, 1, 3), (16, 3, 3), (16, 2, 3),
    (17, 5, 6), (17, 8, 6),
    (18, 10, 5), (18, 7, 5),
    (19, 12, 4), (19, 4, 4), (19, 11, 4),
    (20, 6, 2), (20, 9, 2)
) AS v(order_id, product_id, quantity)
JOIN products p ON p.product_id = v.product_id;

-- ------------------------------------------------------------
-- Payments (amount = that order's line-item total)
-- ------------------------------------------------------------
INSERT INTO payments (order_id, amount, payment_method, payment_status, payment_date)
SELECT o.order_id,
       COALESCE(SUM(oi.quantity * oi.unit_price), 0),
       v.method,
       v.status,
       o.order_date + INTERVAL '1 hour'
FROM (VALUES
    (1,  'card',          'completed'),
    (2,  'paypal',        'completed'),
    (3,  'bank_transfer', 'completed'),
    (4,  'card',          'completed'),
    (5,  'card',          'completed'),
    (6,  'card',          'refunded'),
    (7,  'upi',           'completed'),
    (8,  'paypal',        'completed'),
    (9,  'card',          'completed'),
    (10, 'bank_transfer', 'completed'),
    (11, 'card',          'completed'),
    (12, 'paypal',        'pending'),
    (13, 'card',          'completed'),
    (14, 'card',          'completed'),
    (15, 'paypal',        'refunded'),
    (16, 'bank_transfer', 'completed'),
    (17, 'card',          'completed'),
    (18, 'upi',           'pending'),
    (19, 'card',          'completed'),
    (20, 'card',          'pending')
) AS v(order_id, method, status)
JOIN orders o ON o.order_id = v.order_id
LEFT JOIN order_items oi ON oi.order_id = o.order_id
GROUP BY o.order_id, o.order_date, v.method, v.status
ORDER BY o.order_id;

-- ------------------------------------------------------------
-- Support tickets
-- ------------------------------------------------------------
INSERT INTO support_tickets (customer_id, assigned_employee_id, subject, description,
                             priority, status, created_at, resolved_at) VALUES
    (1,  8, 'Missing power adapter in box',
        'Order #1 arrived without the power adapter for the Aurora Laptop.',
        'high',     'resolved', '2026-09-15 10:12+00', '2026-09-16 09:40+00'),
    (3,  9, 'Invoice address mismatch',
        'Invoice shows the old London address; please reissue with the new one.',
        'medium',   'resolved', '2026-09-28 14:05+00', '2026-09-30 11:20+00'),
    (4,  8, 'Bulk pricing for chairs',
        'Looking for a quote on 25 more Ergo Office Chairs.',
        'low',      'open',     '2026-10-03 09:33+00', NULL),
    (6,  9, 'Order cancelled but charged',
        'Order #6 was cancelled yet the card was charged. Need a refund.',
        'critical', 'resolved', '2026-10-12 08:47+00', '2026-10-12 15:10+00'),
    (8,  8, 'Monitor flickering on arrival',
        'One of the three monitors from order #8 flickers at 60Hz.',
        'high',     'open',     '2026-10-22 16:58+00', NULL),
    (2,  9, 'Request for VAT receipt',
        'Please send a VAT receipt for order #14.',
        'low',      'open',     '2026-11-18 11:02+00', NULL),
    (10, 8, 'Delivery window change',
        'Can order #18 be delivered after 3pm instead?',
        'medium',   'open',     '2026-12-08 10:25+00', NULL),
    (9,  9, 'Damaged speaker grille',
        'One Echo speaker arrived with a dented grille.',
        'medium',   'resolved', '2026-12-04 13:41+00', '2026-12-06 09:15+00');

-- ------------------------------------------------------------
-- Resync sequences after inserting explicit IDs
-- ------------------------------------------------------------
SELECT setval(pg_get_serial_sequence('departments', 'department_id'), (SELECT MAX(department_id) FROM departments));
SELECT setval(pg_get_serial_sequence('employees', 'employee_id'),     (SELECT MAX(employee_id) FROM employees));
SELECT setval(pg_get_serial_sequence('customers', 'customer_id'),     (SELECT MAX(customer_id) FROM customers));
SELECT setval(pg_get_serial_sequence('products', 'product_id'),       (SELECT MAX(product_id) FROM products));
SELECT setval(pg_get_serial_sequence('orders', 'order_id'),           (SELECT MAX(order_id) FROM orders));
SELECT setval(pg_get_serial_sequence('order_items', 'order_item_id'), (SELECT MAX(order_item_id) FROM order_items));
SELECT setval(pg_get_serial_sequence('payments', 'payment_id'),       (SELECT MAX(payment_id) FROM payments));
SELECT setval(pg_get_serial_sequence('support_tickets', 'ticket_id'), (SELECT MAX(ticket_id) FROM support_tickets));
