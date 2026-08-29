PRAGMA foreign_keys = ON;

INSERT INTO tickets VALUES ('NOC-999999', 'North', 'Core Network', 'P1', 1.5, 10);

SELECT CASE WHEN COUNT(*) = 1 THEN 1 ELSE RAISE(FAIL, 'ticket insert failed') END
FROM tickets
WHERE ticket_id = 'NOC-999999';

