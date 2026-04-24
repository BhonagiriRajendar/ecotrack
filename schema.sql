-- ============================================
-- EcoTrack Garbage Monitoring System
-- Database Schema for MySQL
-- ============================================

CREATE DATABASE IF NOT EXISTS garbage_db;
USE garbage_db;

DROP TABLE IF EXISTS bins;

CREATE TABLE bins (
    bin_id      VARCHAR(20)  PRIMARY KEY,
    fill_level  INT          NOT NULL DEFAULT 0,
    status      VARCHAR(20)  NOT NULL DEFAULT 'OK',
    latitude    DOUBLE       NOT NULL,
    longitude   DOUBLE       NOT NULL,
    filled_at   VARCHAR(30)  DEFAULT 'Cleared',
    last_seen   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Seed data: 5 sample bins across Hyderabad
INSERT INTO bins (bin_id, fill_level, status, latitude, longitude, filled_at, last_seen) VALUES
('BIN_001', 25, 'OK',   17.3850, 78.4867, 'Cleared', NOW()),
('BIN_002', 72, 'OK',   17.4400, 78.3489, 'Cleared', NOW()),
('BIN_003', 95, 'Full', 17.3616, 78.4747, NOW(),      NOW()),
('BIN_004', 40, 'OK',   17.4156, 78.4347, 'Cleared', NOW()),
('BIN_005', 88, 'Full', 17.3950, 78.5400, NOW(),      NOW());
