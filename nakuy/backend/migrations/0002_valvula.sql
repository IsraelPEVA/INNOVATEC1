CREATE TABLE IF NOT EXISTS alertas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dispositivo_id INTEGER,
    tipo TEXT,
    mensaje TEXT,
    timestamp TEXT,
    FOREIGN KEY(dispositivo_id) REFERENCES dispositivos(id)
);

CREATE TABLE IF NOT EXISTS config (
    clave TEXT PRIMARY KEY,
    valor TEXT
);

-- Estado inicial de la válvula: cerrada
INSERT OR IGNORE INTO config (clave, valor) VALUES ('valvula_abierta', '0');
