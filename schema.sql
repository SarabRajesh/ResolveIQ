CREATE DATABASE IF NOT EXISTS resolveiq CHARACTER SET utf8mb4;
USE resolveiq;
CREATE TABLE IF NOT EXISTS categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(40) NOT NULL UNIQUE
);
INSERT IGNORE INTO categories (name) VALUES ('Network'), ('Hardware'), ('Software'), ('Access'), ('Other');
CREATE TABLE IF NOT EXISTS tickets (
    ticket_id INT AUTO_INCREMENT PRIMARY KEY,
    employee VARCHAR(100) NOT NULL,
    description VARCHAR(1000) NOT NULL,
    category_id INT NOT NULL,
    priority VARCHAR(10) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Open',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP NULL DEFAULT NULL,
    FOREIGN KEY (category_id) REFERENCES categories(category_id),
    CHECK (priority IN ('Low','Medium','High','Critical')),
    CHECK (status IN ('Open','In progress','Resolved')),
    INDEX idx_status (status)
);
CREATE TABLE IF NOT EXISTS ticket_history (
    history_id INT AUTO_INCREMENT PRIMARY KEY,
    ticket_id INT NOT NULL,
    old_status VARCHAR(20) NOT NULL,
    new_status VARCHAR(20) NOT NULL,
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ticket_id) REFERENCES tickets(ticket_id)
);
