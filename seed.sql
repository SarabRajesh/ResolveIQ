USE resolveiq;
-- Run once if you want demo records. Running again adds more examples.
INSERT INTO tickets (employee, description, category_id, priority, status, resolved_at)
SELECT 'Demo employee A', 'VPN connection fails every morning', category_id, 'High', 'Open', NULL FROM categories WHERE name='Network';
INSERT INTO tickets (employee, description, category_id, priority, status, resolved_at)
SELECT 'Demo employee B', 'Laptop battery does not charge', category_id, 'Medium', 'In progress', NULL FROM categories WHERE name='Hardware';
INSERT INTO tickets (employee, description, category_id, priority, status, resolved_at)
SELECT 'Demo employee C', 'Account is locked after login attempts', category_id, 'Low', 'Resolved', CURRENT_TIMESTAMP FROM categories WHERE name='Access';
