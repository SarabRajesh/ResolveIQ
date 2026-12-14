USE resolveiq;
-- 1. Open tickets
SELECT * FROM tickets WHERE status = 'Open';
-- 2. Category names with complaints
SELECT t.ticket_id, c.name, t.description FROM tickets t JOIN categories c ON t.category_id = c.category_id;
-- 3. Total by status
SELECT status, COUNT(*) AS total FROM tickets GROUP BY status;
-- 4. All categories, including those without tickets
SELECT c.name, COUNT(t.ticket_id) AS total FROM categories c LEFT JOIN tickets t ON c.category_id = t.category_id GROUP BY c.category_id,c.name;
-- 5. Categories with multiple incidents
SELECT category_id, COUNT(*) AS total FROM tickets GROUP BY category_id HAVING COUNT(*) > 1;
-- 6. Tickets in categories with above-average incident counts
WITH counts AS (SELECT category_id, COUNT(*) AS total FROM tickets GROUP BY category_id)
SELECT * FROM tickets WHERE category_id IN (SELECT category_id FROM counts WHERE total > (SELECT AVG(total) FROM counts));
-- 7. Conditional aggregation
SELECT COUNT(*) AS total, SUM(CASE WHEN status='Resolved' THEN 1 ELSE 0 END) AS resolved FROM tickets;
-- 8. Status history
SELECT t.ticket_id, h.old_status, h.new_status, h.changed_at FROM tickets t JOIN ticket_history h ON t.ticket_id=h.ticket_id;
-- 9. Most recent first within each category
SELECT ticket_id, category_id, ROW_NUMBER() OVER (PARTITION BY category_id ORDER BY created_at DESC,ticket_id DESC) AS recent_rank FROM tickets;
-- 10. Average resolution minutes (MySQL-specific date function)
SELECT AVG(TIMESTAMPDIFF(MINUTE,created_at,resolved_at)) AS avg_minutes FROM tickets WHERE status='Resolved';
