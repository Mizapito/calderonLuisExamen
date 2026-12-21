SET NAMES utf8mb4;
USE vuelos_db;

INSERT INTO vuelos (
  numero_vuelo, aerolinea, origen, destino,
  fecha_salida, fecha_llegada, estado, capacidad, precio_base
)
SELECT * FROM (
  SELECT 'LA1001' AS numero_vuelo, 'LATAM Airlines' AS aerolinea, 'UIO' AS origen, 'GYE' AS destino, '2026-12-22 08:00:00' AS fecha_salida, '2026-12-22 08:50:00' AS fecha_llegada, 'programado' AS estado, 174 AS capacidad, 65.50 AS precio_base
  UNION ALL SELECT 'AV2045', 'Avianca Ecuador', 'UIO', 'CUE', '2026-12-22 10:30:00', '2026-12-22 11:20:00', 'programado', 150, 58.00
  UNION ALL SELECT 'LA1002', 'LATAM Airlines', 'GYE', 'UIO', '2026-12-22 12:00:00', '2026-12-22 12:55:00', 'en_vuelo', 174, 70.00
  UNION ALL SELECT 'AV2046', 'Avianca Ecuador', 'UIO', 'GPS', '2026-12-22 14:15:00', '2026-12-22 16:45:00', 'programado', 180, 195.00
  UNION ALL SELECT 'EQ3010', 'Aeroregional', 'UIO', 'OCC', '2026-12-21 09:00:00', '2026-12-21 09:45:00', 'aterrizado', 120, 82.25
  UNION ALL SELECT 'EQ3011', 'Aeroregional', 'OCC', 'UIO', '2026-12-21 11:00:00', '2026-12-21 11:45:00', 'aterrizado', 120, 82.25
  UNION ALL SELECT 'LA1015', 'LATAM Airlines', 'GYE', 'SCY', '2026-12-23 07:30:00', '2026-12-23 09:20:00', 'programado', 160, 175.90
  UNION ALL SELECT 'AV2090', 'Avianca Ecuador', 'CUE', 'UIO', '2026-12-23 16:00:00', '2026-12-23 16:50:00', 'cancelado', 150, 55.00
  UNION ALL SELECT 'LA1020', 'LATAM Airlines', 'UIO', 'MEC', '2026-12-24 06:45:00', '2026-12-24 07:35:00', 'programado', 144, 62.00
  UNION ALL SELECT 'EQ3050', 'Aeroregional', 'GYE', 'LOH', '2026-12-24 18:10:00', '2026-12-24 19:00:00', 'programado', 110, 74.50
) AS semilla
WHERE NOT EXISTS (SELECT 1 FROM vuelos);