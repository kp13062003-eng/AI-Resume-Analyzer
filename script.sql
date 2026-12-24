SHOW DATABASES;
CREATE DATABASE resume_analyzer;
USE resume_analyzer;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    resume_text TEXT,
    result TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

SHOW TABLES;

ALTER TABLE users
ADD COLUMN fullname VARCHAR(100);
SELECT * FROM users;

SELECT id, fullname, email
FROM users;

SELECT id, user_id, resume_text, result
FROM reports
ORDER BY id DESC;

USE resume_analyzer;

SELECT id, email
FROM users;

