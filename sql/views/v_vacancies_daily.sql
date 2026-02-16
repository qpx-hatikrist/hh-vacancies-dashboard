DROP VIEW IF EXISTS v_vacancies_daily;
CREATE VIEW v_vacancies_daily AS SELECT DATE(published_at) AS `day`, COUNT(title) AS vacancy_count
FROM vacancies
WHERE published_at IS NOT NULL
GROUP BY DATE(published_at)
ORDER BY DATE(published_at) DESC;
