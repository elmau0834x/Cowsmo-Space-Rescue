USE cowsmo_game;

-- Initial catalog for Cowsmo: Space Rescue. Stable catalog IDs are retained.
INSERT INTO worlds (id,name,description,order_index,status) VALUES
('cowsmo-world-nebularis','Nébularis','Planeta afectado por la explotación de Malkor y Veyra.',1,'active')
ON DUPLICATE KEY UPDATE id=IF(id=VALUES(id),id,NULL);

INSERT INTO levels (id,world_id,name,description,order_index,status) VALUES
('cowsmo-level-laboratory','cowsmo-world-nebularis','Laboratorio destruido','Explora el laboratorio dañado y descubre el origen de la contaminación.',1,'active'),
('cowsmo-level-contaminated-lake','cowsmo-world-nebularis','Lago contaminado','Recupera el equilibrio del lago afectado por residuos.',2,'active'),
('cowsmo-level-central-base','cowsmo-world-nebularis','Base central','Enfrenta a Recon-X en la instalación principal.',3,'active'),
('cowsmo-level-cowsmo1','cowsmo-world-nebularis','Construcción del Cowsmo-1','Reúne materiales y construye la nave de rescate.',4,'active'),
('cowsmo-level-central-station','cowsmo-world-nebularis','Estación central','Llega a la estación y rescata a los amigos de Moo-ry.',5,'active'),
('cowsmo-level-build-cowsmo-1','cowsmo-world-nebularis','Construir','Utiliza los recursos y conocimientos para fabricar el Cowsmo-1.',6,'active'),
('cowsmo-level-rescue-nebularis','cowsmo-world-nebularis','Rescatar','Libera a sus amigos y a los habitantes de Nébularis.',7,'active')
ON DUPLICATE KEY UPDATE id=IF(id=VALUES(id),id,NULL);

INSERT INTO planets (id,name,description,environmental_state,status) VALUES
('cowsmo-planet-nebularis','Nébularis','Planeta donde ocurre la misión de Moo-ry.','Dañado por contaminación','active'),
('cowsmo-planet-verdalia','Verdalia','Zona natural que Moo-ry ayuda a recuperar.','En recuperación','active')
ON DUPLICATE KEY UPDATE id=IF(id=VALUES(id),id,NULL);

INSERT INTO characters (id,name,description,character_type,status) VALUES
('cowsmo-char-moory','Moo-ry','Vaca espacial ecologista protagonista de la aventura.','protagonista','active'),
('cowsmo-char-malkor','Malkor','Antagonista que participa en la explotación de Nébularis.','antagonista','active'),
('cowsmo-char-veyra','Veyra','Antagonista que participa en la explotación de Nébularis.','antagonista','active'),
('cowsmo-char-recon-x','Recon-X','Jefe que protege la Base Central.','jefe','active')
ON DUPLICATE KEY UPDATE id=IF(id=VALUES(id),id,NULL);

INSERT INTO game_items (id,name,description,item_type,status) VALUES
('cowsmo-item-recyclable','Material reciclable','Material recuperable para reparar y construir.','recurso','active'),
('cowsmo-item-cleanup-kit','Kit de limpieza','Herramientas para retirar residuos contaminantes.','herramienta','active'),
('cowsmo-item-energy-cell','Celda de energía','Componente para alimentar sistemas de la nave.','recurso','active')
ON DUPLICATE KEY UPDATE id=IF(id=VALUES(id),id,NULL);

INSERT INTO game_achievements (id,name,description,condition_type,condition_value,status) VALUES
('cowsmo-ach-first-step','Primeros pasos','Completa tu primer nivel.','levels_completed',1,'active'),
('cowsmo-ach-clean-planet','Planeta más limpio','Completa tres niveles de la aventura.','levels_completed',3,'active'),
('cowsmo-ach-rescuer','Rescatista espacial','Completa los cinco niveles principales.','levels_completed',5,'active'),
('cowsmo-ach-hidden-champion','Logro oculto','Descubre y completa el objetivo secreto de rescate.','secret_objective',1,'active')
ON DUPLICATE KEY UPDATE id=IF(id=VALUES(id),id,NULL);

INSERT INTO game_missions (id,level_id,title,description,reward_description,status) VALUES
('cowsmo-mission-lab','cowsmo-level-laboratory','Investigar el laboratorio','Encuentra pistas y asegura el área.','Acceso al siguiente sector','active'),
('cowsmo-mission-lake','cowsmo-level-contaminated-lake','Limpiar el lago','Retira los residuos y recupera el entorno.','Materiales reciclables','active'),
('cowsmo-mission-base','cowsmo-level-central-base','Derrotar a Recon-X','Supera el desafío de la Base Central.','Componentes tecnológicos','active'),
('cowsmo-mission-ship','cowsmo-level-cowsmo1','Construir el Cowsmo-1','Reúne los recursos necesarios para la nave.','Nave Cowsmo-1','active'),
('cowsmo-mission-rescue','cowsmo-level-central-station','Rescate en la estación','Encuentra y rescata a los amigos.','Misión completada','active')
ON DUPLICATE KEY UPDATE id=IF(id=VALUES(id),id,NULL);

INSERT INTO level_requirements (id,level_id,requirement_type,required_value) VALUES
('cowsmo-req-lab','cowsmo-level-laboratory','score',0),
('cowsmo-req-lake','cowsmo-level-contaminated-lake','score',0),
('cowsmo-req-base','cowsmo-level-central-base','score',0),
('cowsmo-req-ship','cowsmo-level-cowsmo1','score',0),
('cowsmo-req-rescue','cowsmo-level-central-station','score',0)
ON DUPLICATE KEY UPDATE id=IF(id=VALUES(id),id,NULL);

INSERT INTO world_planets (world_id,planet_id) VALUES
('cowsmo-world-nebularis','cowsmo-planet-nebularis'),('cowsmo-world-nebularis','cowsmo-planet-verdalia')
ON DUPLICATE KEY UPDATE world_id=VALUES(world_id);
INSERT INTO level_characters (level_id,character_id) VALUES
('cowsmo-level-laboratory','cowsmo-char-moory'),('cowsmo-level-central-base','cowsmo-char-recon-x'),('cowsmo-level-central-station','cowsmo-char-malkor'),('cowsmo-level-central-station','cowsmo-char-veyra')
ON DUPLICATE KEY UPDATE level_id=VALUES(level_id);
INSERT INTO level_items (level_id,item_id) VALUES
('cowsmo-level-contaminated-lake','cowsmo-item-cleanup-kit'),('cowsmo-level-cowsmo1','cowsmo-item-recyclable'),('cowsmo-level-cowsmo1','cowsmo-item-energy-cell')
ON DUPLICATE KEY UPDATE level_id=VALUES(level_id);

-- Temporada de desarrollo activa para permitir pruebas de envío de puntuaciones.
INSERT INTO seasons (id,name,description,start_date,end_date,status) VALUES
('cowsmo-season-development-2026','Temporada de desarrollo 2026','Temporada inicial para pruebas locales del ecosistema.', '2026-01-01 00:00:00','2027-01-01 00:00:00','active')
ON DUPLICATE KEY UPDATE id=IF(id=VALUES(id),id,NULL);
