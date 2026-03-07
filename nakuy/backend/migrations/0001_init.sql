CREATE TABLE IF NOT EXISTS dispositivos (
    id INTEGER PRIMARY KEY,
    tipo TEXT NOT NULL,
    nombre TEXT,
    capacidad_litros REAL
);

CREATE TABLE IF NOT EXISTS mediciones (
    id INTEGER PRIMARY KEY,
    dispositivo_id INTEGER,
    timestamp TEXT,
    nivel_litros REAL,
    temperatura_c REAL,
    flujo_lpm REAL,
    FOREIGN KEY(dispositivo_id) REFERENCES dispositivos(id)
);

-- Agrega las otras tablas según el ER