-- =====================================================================
--  Support Ticket Management API - MySQL Schema
--  ---------------------------------------------------------------------
--  Import this file once before running the app:
--      mysql -u root -p < schema.sql
--
--  It creates the database, the `users` and `tickets` tables, and a small
--  set of sample rows so you can test the API immediately.
--
--  All seed users share the password:  Password123
--  (stored as a Werkzeug pbkdf2:sha256 hash, so /api/login works as-is)
-- =====================================================================

CREATE DATABASE IF NOT EXISTS support_ticket_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE support_ticket_db;

-- Drop in dependency order (tickets references users)
DROP TABLE IF EXISTS tickets;
DROP TABLE IF EXISTS users;

-- ---------------------------------------------------------------------
-- Users
-- ---------------------------------------------------------------------
CREATE TABLE users (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    name     VARCHAR(100)  NOT NULL,
    email    VARCHAR(120)  NOT NULL UNIQUE,
    password VARCHAR(255)  NOT NULL,
    role     VARCHAR(20)   NOT NULL DEFAULT 'user'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- Tickets
-- ---------------------------------------------------------------------
CREATE TABLE tickets (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    title       VARCHAR(200) NOT NULL,
    description TEXT         NOT NULL,
    priority    VARCHAR(20)  NOT NULL DEFAULT 'medium',
    status      VARCHAR(20)  NOT NULL DEFAULT 'open',
    created_by  INT          NOT NULL,
    assigned_to INT          NULL,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_tickets_created_by
        FOREIGN KEY (created_by)  REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_tickets_assigned_to
        FOREIGN KEY (assigned_to) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_tickets_status   (status),
    INDEX idx_tickets_priority (priority)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- Seed data
-- ---------------------------------------------------------------------
-- Password for all three users below is:  Password123
INSERT INTO users (name, email, password, role) VALUES
('Alice Admin', 'alice@example.com', 'pbkdf2:sha256:1000000$5y5j3ynHj5l0oQmF$74ba778f0988353001513f733a6fa57fcee160b415ab089bdae675002bf0d766', 'admin'),
('Bob User',    'bob@example.com',   'pbkdf2:sha256:1000000$yoSsyvpFBvGT5FHA$c3d10b71a9bc55deb71bbbfb2d4250c420bb6364f1e6062e23111ec26835f2a7', 'user'),
('Carol Agent', 'carol@example.com', 'pbkdf2:sha256:1000000$XoCCfkTUzqZbLIeP$eb619c376409a74d4e4ac5b51917f128a9d16aa75b5e1083776e3a136b0117b5', 'agent');

INSERT INTO tickets (title, description, priority, status, created_by, assigned_to) VALUES
('Login page returns 500',  'Users get a 500 error after submitting the login form.', 'high',   'in_progress', 2, 3),
('Typo in website footer',  'The copyright year in the footer is outdated.',          'low',    'open',        2, NULL),
('Payment gateway is down', 'No payments are going through on checkout.',              'urgent', 'open',        1, 3),
('Add dark mode',           'Feature request: support a dark theme across the app.',   'medium', 'open',        2, NULL);
