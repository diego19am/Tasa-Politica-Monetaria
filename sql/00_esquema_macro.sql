-- ============================================================
-- Esquema de db/macro.db (Hito 2)
-- Tres tablas relacionadas + log de cargas.
-- Lo ejecuta src/carga_db.py antes de cargar los datos.
-- Las vistas se crean aparte con sql/01_vistas.sql.
-- ============================================================

-- Bloques temáticos (política monetaria, precios, expectativas, ...)
CREATE TABLE IF NOT EXISTS bloques (
    bloque_id INTEGER PRIMARY KEY, bloque TEXT NOT NULL UNIQUE);

-- Catálogo: una fila por serie. 'tipo' indica cómo transformarla en
-- v_transformaciones (nivel, índice -> var. 12m, o ya es variación).
CREATE TABLE IF NOT EXISTS series_catalogo (
    codigo TEXT PRIMARY KEY, alias TEXT NOT NULL UNIQUE, nombre TEXT NOT NULL,
    fuente TEXT NOT NULL CHECK (fuente IN ('BDE','FRED')),
    frecuencia TEXT NOT NULL CHECK (frecuencia IN ('Diaria','Mensual')),
    unidad TEXT,
    tipo TEXT NOT NULL CHECK (tipo IN ('nivel','indice','variacion')),
    bloque_id INTEGER NOT NULL REFERENCES bloques(bloque_id), notas TEXT);

-- Observaciones tal como las entrega la API (fecha AAAA-MM-DD).
-- Un dato faltante queda como NULL; no se rellena.
CREATE TABLE IF NOT EXISTS observaciones (
    codigo TEXT NOT NULL REFERENCES series_catalogo(codigo),
    fecha TEXT NOT NULL, valor REAL,
    PRIMARY KEY (codigo, fecha));

-- Registro de cada descarga: cuándo, qué serie, resultado y faltantes.
CREATE TABLE IF NOT EXISTS log_carga (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL DEFAULT (datetime('now')),
    codigo TEXT NOT NULL, estado TEXT NOT NULL, n_obs INTEGER, detalle TEXT);
