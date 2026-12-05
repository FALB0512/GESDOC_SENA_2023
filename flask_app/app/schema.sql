PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS ciudad (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dependencia (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tipo_documento (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS usuario (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    nombre TEXT NOT NULL DEFAULT '',
    apellido TEXT NOT NULL DEFAULT '',
    correo TEXT NOT NULL DEFAULT '',
    perfil TEXT NOT NULL DEFAULT 'radicador'
        CHECK (perfil IN ('radicador', 'administrador', 'auditor')),
    activo INTEGER NOT NULL DEFAULT 1,
    debe_cambiar_clave INTEGER NOT NULL DEFAULT 0
);

-- Contador de radicados por código y año: el consecutivo reinicia cada año.
-- Códigos: RE = documentos recibidos, EN = documentos enviados, OR = otros recibidos.
CREATE TABLE IF NOT EXISTS secuencia_radicado (
    prefijo TEXT NOT NULL,
    anio INTEGER NOT NULL,
    ultimo_numero INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (prefijo, anio)
);

CREATE TABLE IF NOT EXISTS documento_enviado (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_radicado TEXT NOT NULL UNIQUE,
    fecha_radicacion TEXT NOT NULL DEFAULT (date('now')),
    dependencia_id INTEGER REFERENCES dependencia(id) ON DELETE SET NULL,
    remitente_id INTEGER NOT NULL REFERENCES usuario(id) ON DELETE CASCADE,
    asunto TEXT NOT NULL,
    anexos INTEGER NOT NULL DEFAULT 0,
    nombre_destinatario TEXT NOT NULL,
    ciudad_id INTEGER REFERENCES ciudad(id) ON DELETE SET NULL,
    tipo_documento_id INTEGER REFERENCES tipo_documento(id) ON DELETE SET NULL,
    observaciones TEXT,
    archivo_pdf TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS documento_recibido (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_radicado TEXT NOT NULL UNIQUE,
    fecha_recibido TEXT NOT NULL DEFAULT (date('now')),
    nombre_entidad_persona TEXT NOT NULL,
    asunto TEXT NOT NULL,
    tipo_documento_id INTEGER REFERENCES tipo_documento(id) ON DELETE SET NULL,
    radicado_origen TEXT NOT NULL,
    contenido TEXT NOT NULL,
    fecha_creacion_documento TEXT NOT NULL,
    anexos INTEGER NOT NULL DEFAULT 0,
    ciudad_id INTEGER REFERENCES ciudad(id) ON DELETE SET NULL,
    dependencia_id INTEGER REFERENCES dependencia(id) ON DELETE SET NULL,
    destinatario_id INTEGER NOT NULL REFERENCES usuario(id) ON DELETE CASCADE,
    prioridad TEXT NOT NULL DEFAULT 'Media' CHECK (prioridad IN ('Alta', 'Media', 'Baja')),
    archivo_pdf TEXT NOT NULL,
    correo_destinatario TEXT NOT NULL,
    observaciones TEXT,
    archivado INTEGER NOT NULL DEFAULT 0,
    radicado_por_id INTEGER REFERENCES usuario(id) ON DELETE SET NULL,
    gestion TEXT CHECK (gestion IN ('revision', 'informativo', 'respuesta')),
    respuesta_enviado_id INTEGER REFERENCES documento_enviado(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS otros_radicados (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_radicado TEXT NOT NULL UNIQUE,
    fecha_recibido TEXT NOT NULL DEFAULT (date('now')),
    nombre_remitente TEXT NOT NULL,
    funcionario_destino_id INTEGER NOT NULL REFERENCES usuario(id) ON DELETE CASCADE,
    radicado_origen TEXT NOT NULL,
    tipo_documento_id INTEGER REFERENCES tipo_documento(id) ON DELETE SET NULL,
    prioridad TEXT NOT NULL DEFAULT 'Media' CHECK (prioridad IN ('Alta', 'Media', 'Baja')),
    ciudad_id INTEGER REFERENCES ciudad(id) ON DELETE SET NULL,
    anexos INTEGER NOT NULL DEFAULT 0,
    dependencia_id INTEGER REFERENCES dependencia(id) ON DELETE SET NULL,
    archivo_pdf TEXT NOT NULL,
    correo_destinatario TEXT NOT NULL,
    radicado_por_id INTEGER REFERENCES usuario(id) ON DELETE SET NULL,
    gestion TEXT CHECK (gestion IN ('revision', 'informativo', 'respuesta')),
    archivado INTEGER NOT NULL DEFAULT 0
);

-- Trazabilidad: cada gestión, traslado o finalización de un llegado u otro documento
CREATE TABLE IF NOT EXISTS movimiento (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo_documento TEXT NOT NULL CHECK (tipo_documento IN ('recibido', 'otros')),
    documento_id INTEGER NOT NULL,
    usuario_id INTEGER NOT NULL REFERENCES usuario(id) ON DELETE CASCADE,
    accion TEXT NOT NULL CHECK (accion IN ('revision', 'informativo', 'respuesta', 'traslado', 'finalizado')),
    destinatario_id INTEGER REFERENCES usuario(id) ON DELETE SET NULL,
    observacion TEXT,
    fecha TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE INDEX IF NOT EXISTS idx_movimiento_documento ON movimiento (tipo_documento, documento_id);
