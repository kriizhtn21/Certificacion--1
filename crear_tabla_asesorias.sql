-- Script para crear/actualizar la tabla asesorias
USE viajes;

-- Verificar si la tabla existe, si no la creamos
CREATE TABLE IF NOT EXISTS asesorias (
    id INT AUTO_INCREMENT PRIMARY KEY,
    materia VARCHAR(255) NOT NULL,
    fecha DATE NOT NULL,
    solicitante VARCHAR(255),
    duracion INT NOT NULL,
    descripcion TEXT,
    tutor_id INT NOT NULL,
    usuario_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
    FOREIGN KEY (tutor_id) REFERENCES usuarios(id) ON DELETE CASCADE
);

-- Si la tabla ya existe pero no tiene tutor_id, la agregamos
SET @column_exists = (
    SELECT COUNT(*) 
    FROM INFORMATION_SCHEMA.COLUMNS 
    WHERE TABLE_SCHEMA = 'viajes' 
    AND TABLE_NAME = 'asesorias' 
    AND COLUMN_NAME = 'tutor_id'
);

SET @sql = IF(@column_exists = 0, 
    'ALTER TABLE asesorias ADD COLUMN tutor_id INT NOT NULL AFTER descripcion',
    'SELECT "Columna tutor_id ya existe" as mensaje'
);

PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- Verificar estructura final
DESCRIBE asesorias;
