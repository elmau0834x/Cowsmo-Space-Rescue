-- Esquema para una instalacion nueva. No modifica las tablas que ya existen.
-- Para una base existente, revisar y aplicar una migracion controlada.
CREATE DATABASE IF NOT EXISTS cowsmo_game
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE cowsmo_game;

CREATE TABLE IF NOT EXISTS worlds (
    id CHAR(36) NOT NULL,
    name VARCHAR(100) NOT NULL,
    description TEXT DEFAULT NULL,
    order_index INT NOT NULL,
    status ENUM('active','inactive') NOT NULL DEFAULT 'active',
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_world_order (order_index)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS planets (
    id CHAR(36) NOT NULL,
    name VARCHAR(100) NOT NULL,
    description TEXT DEFAULT NULL,
    environmental_state VARCHAR(60) DEFAULT NULL,
    image_url TEXT DEFAULT NULL,
    status ENUM('active','inactive') NOT NULL DEFAULT 'active',
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS characters (
    id CHAR(36) NOT NULL,
    name VARCHAR(100) NOT NULL,
    description TEXT DEFAULT NULL,
    character_type VARCHAR(60) DEFAULT NULL,
    image_url TEXT DEFAULT NULL,
    status ENUM('active','inactive') NOT NULL DEFAULT 'active',
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS game_items (
    id CHAR(36) NOT NULL,
    name VARCHAR(100) NOT NULL,
    description TEXT DEFAULT NULL,
    item_type VARCHAR(60) DEFAULT NULL,
    image_url TEXT DEFAULT NULL,
    status ENUM('active','inactive') NOT NULL DEFAULT 'active',
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS game_achievements (
    id CHAR(36) NOT NULL,
    name VARCHAR(120) NOT NULL,
    description TEXT DEFAULT NULL,
    condition_type VARCHAR(60) NOT NULL,
    condition_value INT NOT NULL DEFAULT 1,
    image_url TEXT DEFAULT NULL,
    status ENUM('active','inactive') NOT NULL DEFAULT 'active',
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS seasons (
    id CHAR(36) NOT NULL,
    name VARCHAR(100) NOT NULL,
    description TEXT DEFAULT NULL,
    start_date DATETIME NOT NULL,
    end_date DATETIME NOT NULL,
    status ENUM('scheduled','active','closed') NOT NULL DEFAULT 'scheduled',
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_season_status_dates (status, start_date, end_date),
    CONSTRAINT chk_season_dates CHECK (end_date > start_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS levels (
    id CHAR(36) NOT NULL,
    world_id CHAR(36) NOT NULL,
    name VARCHAR(100) NOT NULL,
    description TEXT DEFAULT NULL,
    order_index INT NOT NULL,
    status ENUM('active','inactive') NOT NULL DEFAULT 'active',
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_level_order (world_id, order_index),
    CONSTRAINT fk_level_world FOREIGN KEY (world_id) REFERENCES worlds (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS game_missions (
    id CHAR(36) NOT NULL,
    level_id CHAR(36) NOT NULL,
    title VARCHAR(120) NOT NULL,
    description TEXT DEFAULT NULL,
    reward_description TEXT DEFAULT NULL,
    status ENUM('active','inactive') NOT NULL DEFAULT 'active',
    PRIMARY KEY (id),
    KEY fk_mission_level (level_id),
    CONSTRAINT fk_mission_level FOREIGN KEY (level_id) REFERENCES levels (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS level_requirements (
    id CHAR(36) NOT NULL,
    level_id CHAR(36) NOT NULL,
    requirement_type VARCHAR(60) NOT NULL,
    required_value INT NOT NULL,
    PRIMARY KEY (id),
    KEY fk_requirement_level (level_id),
    CONSTRAINT fk_requirement_level FOREIGN KEY (level_id) REFERENCES levels (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS world_planets (
    world_id CHAR(36) NOT NULL,
    planet_id CHAR(36) NOT NULL,
    PRIMARY KEY (world_id, planet_id),
    KEY planet_id (planet_id),
    CONSTRAINT world_planets_ibfk_1 FOREIGN KEY (world_id) REFERENCES worlds (id),
    CONSTRAINT world_planets_ibfk_2 FOREIGN KEY (planet_id) REFERENCES planets (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS level_characters (
    level_id CHAR(36) NOT NULL,
    character_id CHAR(36) NOT NULL,
    PRIMARY KEY (level_id, character_id),
    KEY character_id (character_id),
    CONSTRAINT level_characters_ibfk_1 FOREIGN KEY (level_id) REFERENCES levels (id),
    CONSTRAINT level_characters_ibfk_2 FOREIGN KEY (character_id) REFERENCES characters (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS level_items (
    level_id CHAR(36) NOT NULL,
    item_id CHAR(36) NOT NULL,
    PRIMARY KEY (level_id, item_id),
    KEY item_id (item_id),
    CONSTRAINT level_items_ibfk_1 FOREIGN KEY (level_id) REFERENCES levels (id),
    CONSTRAINT level_items_ibfk_2 FOREIGN KEY (item_id) REFERENCES game_items (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
