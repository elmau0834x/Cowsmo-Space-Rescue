-- MySQL dump 10.13  Distrib 8.0.44, for Win64 (x86_64)
--
-- Host: localhost    Database: cowsmo_game
-- ------------------------------------------------------
-- Server version	8.0.36

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `characters`
--

DROP TABLE IF EXISTS `characters`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `characters` (
  `id` char(36) NOT NULL,
  `name` varchar(100) NOT NULL,
  `description` text,
  `character_type` varchar(60) DEFAULT NULL,
  `image_url` text,
  `status` enum('active','inactive') NOT NULL DEFAULT 'active',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `characters`
--

LOCK TABLES `characters` WRITE;
/*!40000 ALTER TABLE `characters` DISABLE KEYS */;
INSERT INTO `characters` VALUES ('cowsmo-char-malkor','Malkor','Antagonista que participa en la explotación de Nébularis.','antagonista',NULL,'active'),('cowsmo-char-moory','Moo-ry','Vaca espacial ecologista protagonista de la aventura.','protagonista',NULL,'active'),('cowsmo-char-recon-x','Recon-X','Jefe que protege la Base Central.','jefe',NULL,'active'),('cowsmo-char-veyra','Veyra','Antagonista que participa en la explotación de Nébularis.','antagonista',NULL,'active');
/*!40000 ALTER TABLE `characters` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `game_achievements`
--

DROP TABLE IF EXISTS `game_achievements`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `game_achievements` (
  `id` char(36) NOT NULL,
  `name` varchar(120) NOT NULL,
  `description` text,
  `condition_type` varchar(60) NOT NULL,
  `condition_value` int NOT NULL DEFAULT '1',
  `image_url` text,
  `status` enum('active','inactive') NOT NULL DEFAULT 'active',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `game_achievements`
--

LOCK TABLES `game_achievements` WRITE;
/*!40000 ALTER TABLE `game_achievements` DISABLE KEYS */;
INSERT INTO `game_achievements` VALUES ('cowsmo-ach-clean-planet','Planeta más limpio','Completa tres niveles de la aventura.','levels_completed',3,NULL,'active'),('cowsmo-ach-first-step','Primeros pasos','Completa tu primer nivel.','levels_completed',1,NULL,'active'),('cowsmo-ach-rescuer','Rescatista espacial','Completa los cinco niveles principales.','levels_completed',5,NULL,'active');
/*!40000 ALTER TABLE `game_achievements` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `game_items`
--

DROP TABLE IF EXISTS `game_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `game_items` (
  `id` char(36) NOT NULL,
  `name` varchar(100) NOT NULL,
  `description` text,
  `item_type` varchar(60) DEFAULT NULL,
  `image_url` text,
  `status` enum('active','inactive') NOT NULL DEFAULT 'active',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `game_items`
--

LOCK TABLES `game_items` WRITE;
/*!40000 ALTER TABLE `game_items` DISABLE KEYS */;
INSERT INTO `game_items` VALUES ('cowsmo-item-cleanup-kit','Kit de limpieza','Herramientas para retirar residuos contaminantes.','herramienta',NULL,'active'),('cowsmo-item-energy-cell','Celda de energía','Componente para alimentar sistemas de la nave.','recurso',NULL,'active'),('cowsmo-item-recyclable','Material reciclable','Material recuperable para reparar y construir.','recurso',NULL,'active');
/*!40000 ALTER TABLE `game_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `game_missions`
--

DROP TABLE IF EXISTS `game_missions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `game_missions` (
  `id` char(36) NOT NULL,
  `level_id` char(36) NOT NULL,
  `title` varchar(120) NOT NULL,
  `description` text,
  `reward_description` text,
  `status` enum('active','inactive') NOT NULL DEFAULT 'active',
  PRIMARY KEY (`id`),
  KEY `fk_mission_level` (`level_id`),
  CONSTRAINT `fk_mission_level` FOREIGN KEY (`level_id`) REFERENCES `levels` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `game_missions`
--

LOCK TABLES `game_missions` WRITE;
/*!40000 ALTER TABLE `game_missions` DISABLE KEYS */;
INSERT INTO `game_missions` VALUES ('cowsmo-mission-base','cowsmo-level-central-base','Derrotar a Recon-X','Supera el desafío de la Base Central.','Componentes tecnológicos','active'),('cowsmo-mission-lab','cowsmo-level-laboratory','Investigar el laboratorio','Encuentra pistas y asegura el área.','Acceso al siguiente sector','active'),('cowsmo-mission-lake','cowsmo-level-contaminated-lake','Limpiar el lago','Retira los residuos y recupera el entorno.','Materiales reciclables','active'),('cowsmo-mission-rescue','cowsmo-level-central-station','Rescate en la estación','Encuentra y rescata a los amigos.','Misión completada','active'),('cowsmo-mission-ship','cowsmo-level-cowsmo1','Construir el Cowsmo-1','Reúne los recursos necesarios para la nave.','Nave Cowsmo-1','active');
/*!40000 ALTER TABLE `game_missions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `level_characters`
--

DROP TABLE IF EXISTS `level_characters`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `level_characters` (
  `level_id` char(36) NOT NULL,
  `character_id` char(36) NOT NULL,
  PRIMARY KEY (`level_id`,`character_id`),
  KEY `character_id` (`character_id`),
  CONSTRAINT `level_characters_ibfk_1` FOREIGN KEY (`level_id`) REFERENCES `levels` (`id`),
  CONSTRAINT `level_characters_ibfk_2` FOREIGN KEY (`character_id`) REFERENCES `characters` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `level_characters`
--

LOCK TABLES `level_characters` WRITE;
/*!40000 ALTER TABLE `level_characters` DISABLE KEYS */;
INSERT INTO `level_characters` VALUES ('cowsmo-level-central-station','cowsmo-char-malkor'),('cowsmo-level-laboratory','cowsmo-char-moory'),('cowsmo-level-central-base','cowsmo-char-recon-x'),('cowsmo-level-central-station','cowsmo-char-veyra');
/*!40000 ALTER TABLE `level_characters` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `level_items`
--

DROP TABLE IF EXISTS `level_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `level_items` (
  `level_id` char(36) NOT NULL,
  `item_id` char(36) NOT NULL,
  PRIMARY KEY (`level_id`,`item_id`),
  KEY `item_id` (`item_id`),
  CONSTRAINT `level_items_ibfk_1` FOREIGN KEY (`level_id`) REFERENCES `levels` (`id`),
  CONSTRAINT `level_items_ibfk_2` FOREIGN KEY (`item_id`) REFERENCES `game_items` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `level_items`
--

LOCK TABLES `level_items` WRITE;
/*!40000 ALTER TABLE `level_items` DISABLE KEYS */;
INSERT INTO `level_items` VALUES ('cowsmo-level-contaminated-lake','cowsmo-item-cleanup-kit'),('cowsmo-level-cowsmo1','cowsmo-item-energy-cell'),('cowsmo-level-cowsmo1','cowsmo-item-recyclable');
/*!40000 ALTER TABLE `level_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `level_requirements`
--

DROP TABLE IF EXISTS `level_requirements`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `level_requirements` (
  `id` char(36) NOT NULL,
  `level_id` char(36) NOT NULL,
  `requirement_type` varchar(60) NOT NULL,
  `required_value` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `fk_requirement_level` (`level_id`),
  CONSTRAINT `fk_requirement_level` FOREIGN KEY (`level_id`) REFERENCES `levels` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `level_requirements`
--

LOCK TABLES `level_requirements` WRITE;
/*!40000 ALTER TABLE `level_requirements` DISABLE KEYS */;
INSERT INTO `level_requirements` VALUES ('cowsmo-req-base','cowsmo-level-central-base','score',0),('cowsmo-req-lab','cowsmo-level-laboratory','score',0),('cowsmo-req-lake','cowsmo-level-contaminated-lake','score',0),('cowsmo-req-rescue','cowsmo-level-central-station','score',0),('cowsmo-req-ship','cowsmo-level-cowsmo1','score',0);
/*!40000 ALTER TABLE `level_requirements` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `levels`
--

DROP TABLE IF EXISTS `levels`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `levels` (
  `id` char(36) NOT NULL,
  `world_id` char(36) NOT NULL,
  `name` varchar(100) NOT NULL,
  `description` text,
  `order_index` int NOT NULL,
  `status` enum('active','inactive') NOT NULL DEFAULT 'active',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_level_order` (`world_id`,`order_index`),
  CONSTRAINT `fk_level_world` FOREIGN KEY (`world_id`) REFERENCES `worlds` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `levels`
--

LOCK TABLES `levels` WRITE;
/*!40000 ALTER TABLE `levels` DISABLE KEYS */;
INSERT INTO `levels` VALUES ('cowsmo-level-build-cowsmo-1','cowsmo-world-nebularis','Construir','Utiliza los recursos y conocimientos para fabricar el Cowsmo-1.',6,'active','2026-11-22 02:50:48'),('cowsmo-level-central-base','cowsmo-world-nebularis','Base central','Enfrenta a Recon-X en la instalación principal.',3,'active','2026-11-09 05:42:26'),('cowsmo-level-central-station','cowsmo-world-nebularis','Estación central','Llega a la estación y rescata a los amigos de Moo-ry.',5,'active','2026-11-09 05:42:26'),('cowsmo-level-contaminated-lake','cowsmo-world-nebularis','Lago contaminado','Recupera el equilibrio del lago afectado por residuos.',2,'active','2026-11-09 05:42:26'),('cowsmo-level-cowsmo1','cowsmo-world-nebularis','Construcción del Cowsmo-1','Reúne materiales y construye la nave de rescate.',4,'active','2026-11-09 05:42:26'),('cowsmo-level-laboratory','cowsmo-world-nebularis','Laboratorio destruido','Explora el laboratorio dañado y descubre el origen de la contaminación.',1,'active','2026-11-09 05:42:26'),('cowsmo-level-rescue-nebularis','cowsmo-world-nebularis','Rescatar','Libera a sus amigos y a los habitantes de Nébularis.',7,'active','2026-11-22 02:50:48');
/*!40000 ALTER TABLE `levels` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `planets`
--

DROP TABLE IF EXISTS `planets`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `planets` (
  `id` char(36) NOT NULL,
  `name` varchar(100) NOT NULL,
  `description` text,
  `environmental_state` varchar(60) DEFAULT NULL,
  `image_url` text,
  `status` enum('active','inactive') NOT NULL DEFAULT 'active',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `planets`
--

LOCK TABLES `planets` WRITE;
/*!40000 ALTER TABLE `planets` DISABLE KEYS */;
INSERT INTO `planets` VALUES ('cowsmo-planet-nebularis','Nébularis','Planeta donde ocurre la misión de Moo-ry.','Dañado por contaminación',NULL,'active'),('cowsmo-planet-verdalia','Verdalia','Zona natural que Moo-ry ayuda a recuperar.','En recuperación',NULL,'active');
/*!40000 ALTER TABLE `planets` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `seasons`
--

DROP TABLE IF EXISTS `seasons`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `seasons` (
  `id` char(36) NOT NULL,
  `name` varchar(100) NOT NULL,
  `description` text,
  `start_date` datetime NOT NULL,
  `end_date` datetime NOT NULL,
  `status` enum('scheduled','active','closed') NOT NULL DEFAULT 'scheduled',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_season_status_dates` (`status`,`start_date`,`end_date`),
  CONSTRAINT `chk_season_dates` CHECK ((`end_date` > `start_date`))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `seasons`
--

LOCK TABLES `seasons` WRITE;
/*!40000 ALTER TABLE `seasons` DISABLE KEYS */;
INSERT INTO `seasons` VALUES ('cowsmo-season-development-2026','Temporada de desarrollo 2026','Temporada inicial para pruebas locales del ecosistema.','2026-01-01 00:00:00','2027-01-01 00:00:00','active','2026-11-09 05:42:26');
/*!40000 ALTER TABLE `seasons` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `world_planets`
--

DROP TABLE IF EXISTS `world_planets`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `world_planets` (
  `world_id` char(36) NOT NULL,
  `planet_id` char(36) NOT NULL,
  PRIMARY KEY (`world_id`,`planet_id`),
  KEY `planet_id` (`planet_id`),
  CONSTRAINT `world_planets_ibfk_1` FOREIGN KEY (`world_id`) REFERENCES `worlds` (`id`),
  CONSTRAINT `world_planets_ibfk_2` FOREIGN KEY (`planet_id`) REFERENCES `planets` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `world_planets`
--

LOCK TABLES `world_planets` WRITE;
/*!40000 ALTER TABLE `world_planets` DISABLE KEYS */;
INSERT INTO `world_planets` VALUES ('cowsmo-world-nebularis','cowsmo-planet-nebularis'),('cowsmo-world-nebularis','cowsmo-planet-verdalia');
/*!40000 ALTER TABLE `world_planets` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `worlds`
--

DROP TABLE IF EXISTS `worlds`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `worlds` (
  `id` char(36) NOT NULL,
  `name` varchar(100) NOT NULL,
  `description` text,
  `order_index` int NOT NULL,
  `status` enum('active','inactive') NOT NULL DEFAULT 'active',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_world_order` (`order_index`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `worlds`
--

LOCK TABLES `worlds` WRITE;
/*!40000 ALTER TABLE `worlds` DISABLE KEYS */;
INSERT INTO `worlds` VALUES ('cowsmo-world-nebularis','Nébularis','Planeta afectado por la explotación de Malkor y Veyra.',1,'active','2026-11-09 05:42:26');
/*!40000 ALTER TABLE `worlds` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping events for database 'cowsmo_game'
--

--
-- Dumping routines for database 'cowsmo_game'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-10 20:09:50
