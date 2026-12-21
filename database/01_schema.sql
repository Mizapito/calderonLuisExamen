CREATE DATABASE IF NOT EXISTS vuelos_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE vuelos_db;

CREATE TABLE IF NOT EXISTS vuelos (
  id INT AUTO_INCREMENT PRIMARY KEY,
  numero_vuelo CHAR(6) NOT NULL UNIQUE,
  aerolinea VARCHAR(60) NOT NULL,
  origen CHAR(3) NOT NULL,
  destino CHAR(3) NOT NULL,
  fecha_salida DATETIME NOT NULL,
  fecha_llegada DATETIME NOT NULL,
  estado ENUM('programado', 'en_vuelo', 'aterrizado', 'cancelado') NOT NULL DEFAULT 'programado',
  capacidad INT NOT NULL,
  precio_base DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT chk_origen_destino CHECK (origen <> destino),
  CONSTRAINT chk_fechas CHECK (fecha_llegada > fecha_salida),
  CONSTRAINT chk_capacidad CHECK (capacidad > 0),
  CONSTRAINT chk_precio CHECK (precio_base >= 0)
);