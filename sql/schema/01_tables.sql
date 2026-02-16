DROP TABLE IF EXISTS vacancy_skills;
DROP TABLE IF EXISTS skills;
DROP TABLE IF EXISTS vacancies;

CREATE TABLE IF NOT EXISTS vacancies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    external_id VARCHAR(50),
    title VARCHAR(100),
    salary_from INT,
    salary_to INT,
    description TEXT,
    url VARCHAR(255),
    published_at DATETIME,
    city VARCHAR(100),
    is_remote BOOL,
    name_of_company VARCHAR(255),
    experience VARCHAR(50),
    employment VARCHAR(30),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS skills (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name_of_skill VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS vacancy_skills (
    vacancy_id INT NOT NULL,
    skill_id INT NOT NULL,
    PRIMARY KEY (vacancy_id, skill_id),
    FOREIGN KEY (vacancy_id) REFERENCES vacancies(id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE
);

ALTER TABLE vacancies
  ADD COLUMN salary_currency VARCHAR(10) NULL AFTER salary_to,
  ADD COLUMN salary_from_rub INT NULL AFTER salary_currency,
  ADD COLUMN salary_to_rub INT NULL AFTER salary_from_rub;
