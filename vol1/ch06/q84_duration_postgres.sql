-- Vol. 1, Chapter 6, Question 84 (duration, postgres syntax)
-- Engine-specific.
SELECT EXTRACT(EPOCH FROM TIMESTAMP '2026-03-02 09:40:00' - TIMESTAMP '2026-03-02 09:00:00') / 60 AS minutes;
