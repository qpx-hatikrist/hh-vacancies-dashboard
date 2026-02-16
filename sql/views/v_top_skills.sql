DROP VIEW IF EXISTS v_top_skills;
CREATE VIEW v_top_skills AS SELECT s.name_of_skill, COUNT(v.skill_id) AS vacancy_count
FROM skills AS s
JOIN vacancy_skills AS v ON s.id = v.skill_id
GROUP BY s.name_of_skill
ORDER BY COUNT(v.skill_id) DESC
LIMIT 20;
