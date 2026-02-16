DROP VIEW IF EXISTS v_salary_by_city;
CREATE VIEW v_salary_by_city AS SELECT city,
    AVG(CASE WHEN salary_from_rub IS NOT NULL AND
    salary_to_rub IS NOT NULL THEN (salary_from_rub + salary_to_rub) / 2
    WHEN salary_from_rub IS NOT NULL THEN salary_from_rub ELSE salary_to_rub END)
    AS avg_salary, COUNT(city) AS vacancy_count
FROM vacancies
WHERE (salary_from_rub IS NOT NULL OR salary_to_rub IS NOT NULL) AND city IS NOT NULL
GROUP BY city;
