-- Lo aplica `app.cli init-db` al arrancar la API. __EMBED_DIM__ sale de EMBED_DIM.
-- Ninguna tabla guarda tokens de usuario.

CREATE EXTENSION IF NOT EXISTS vector;

-- Contenido

CREATE TABLE IF NOT EXISTS proyecto (
    id          SERIAL PRIMARY KEY,
    gitlab_id   INTEGER UNIQUE,
    ruta        TEXT NOT NULL UNIQUE,
    nombre      TEXT NOT NULL,
    lider       TEXT
);

CREATE TABLE IF NOT EXISTS documento (
    id                  SERIAL PRIMARY KEY,
    proyecto_id         INTEGER NOT NULL REFERENCES proyecto(id) ON DELETE CASCADE,
    ruta                TEXT NOT NULL,
    titulo              TEXT,
    tipo                TEXT CHECK (tipo IN ('guia', 'estado-proyecto', 'referencia', 'glosario', 'otro')),
    tema                TEXT,
    idioma              TEXT,
    rama                TEXT NOT NULL DEFAULT 'main',
    commit_sha          TEXT,
    fecha_creacion      DATE,
    fecha_modificacion  DATE,
    autor_original      TEXT,
    ultimo_editor       TEXT,
    responsable         TEXT,
    estado              TEXT NOT NULL DEFAULT 'vigente'
                        CHECK (estado IN ('vigente', 'archivado', 'reemplazado')),
    reemplazado_por     TEXT,
    proxima_revision    DATE,
    -- Los documentos antiguos no tienen encabezado YAML: se tratan como vigentes
    tiene_encabezado    BOOLEAN NOT NULL DEFAULT TRUE,
    hash_contenido      TEXT NOT NULL,
    indexado_en         TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (proyecto_id, ruta)
);

CREATE TABLE IF NOT EXISTS fragmento (
    id              BIGSERIAL PRIMARY KEY,
    documento_id    INTEGER NOT NULL REFERENCES documento(id) ON DELETE CASCADE,
    -- Copia del proyecto del documento: el filtro de permisos va antes de la similitud
    proyecto_id     INTEGER NOT NULL REFERENCES proyecto(id) ON DELETE CASCADE,
    orden           INTEGER NOT NULL,
    seccion         TEXT,
    -- Ya enmascarado: el secreto nunca llega al embedding ni al LLM
    texto           TEXT NOT NULL,
    idioma          TEXT,
    hash_contenido  TEXT NOT NULL,
    estado_secreto  TEXT NOT NULL DEFAULT 'limpio' CHECK (estado_secreto IN ('limpio', 'enmascarado')),
    embedding       vector(__EMBED_DIM__),
    tsv             tsvector GENERATED ALWAYS AS (
                        to_tsvector('simple', coalesce(seccion, '') || ' ' || texto)
                    ) STORED,
    UNIQUE (documento_id, orden)
);

CREATE INDEX IF NOT EXISTS fragmento_embedding_idx ON fragmento USING hnsw (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS fragmento_tsv_idx       ON fragmento USING gin (tsv);
CREATE INDEX IF NOT EXISTS fragmento_proyecto_idx  ON fragmento (proyecto_id);
CREATE INDEX IF NOT EXISTS documento_estado_idx    ON documento (estado);
CREATE INDEX IF NOT EXISTS documento_proyecto_idx  ON documento (proyecto_id);

CREATE TABLE IF NOT EXISTS termino_glosario (
    id          SERIAL PRIMARY KEY,
    termino_es  TEXT NOT NULL,
    termino_en  TEXT NOT NULL,
    definicion  TEXT,
    UNIQUE (termino_es, termino_en)
);

-- Usuarios y consultas

CREATE TABLE IF NOT EXISTS usuario (
    id                SERIAL PRIMARY KEY,
    gitlab_usuario    TEXT NOT NULL UNIQUE,
    nombre            TEXT,
    rol               TEXT,
    idioma_preferido  TEXT NOT NULL DEFAULT 'es'
);

CREATE TABLE IF NOT EXISTS consulta (
    id                        BIGSERIAL PRIMARY KEY,
    usuario_id                INTEGER REFERENCES usuario(id) ON DELETE SET NULL,
    texto                     TEXT NOT NULL,
    idioma                    TEXT,
    modo                      TEXT NOT NULL DEFAULT 'normal' CHECK (modo IN ('normal', 'estado-proyecto')),
    filtros                   JSONB,
    creado_en                 TIMESTAMPTZ NOT NULL DEFAULT now(),
    latencia_ms               INTEGER,
    latencia_primer_token_ms  INTEGER,
    latencia_permisos_ms      INTEGER,
    latencia_recuperacion_ms  INTEGER,
    latencia_llm_ms           INTEGER,
    modelo                    TEXT,
    tokens_entrada            INTEGER,
    tokens_salida             INTEGER
);

CREATE TABLE IF NOT EXISTS respuesta (
    id                      BIGSERIAL PRIMARY KEY,
    consulta_id             BIGINT NOT NULL UNIQUE REFERENCES consulta(id) ON DELETE CASCADE,
    texto                   TEXT NOT NULL,
    con_evidencia           BOOLEAN NOT NULL,
    aviso_restringido       BOOLEAN NOT NULL DEFAULT FALSE,
    -- Solo nombres, nunca contenido (S8)
    proyectos_restringidos  TEXT[] NOT NULL DEFAULT '{}',
    citas_invalidas         INTEGER NOT NULL DEFAULT 0,
    secretos_enmascarados   INTEGER NOT NULL DEFAULT 0,
    creado_en               TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS cita (
    respuesta_id   BIGINT NOT NULL REFERENCES respuesta(id) ON DELETE CASCADE,
    orden          INTEGER NOT NULL,
    fragmento_id   BIGINT REFERENCES fragmento(id) ON DELETE SET NULL,
    documento_id   INTEGER REFERENCES documento(id) ON DELETE SET NULL,
    -- Copia: reindexar borra el fragmento, pero la cita conserva qué se citó
    seccion        TEXT,
    PRIMARY KEY (respuesta_id, orden)
);

CREATE TABLE IF NOT EXISTS valoracion (
    id            BIGSERIAL PRIMARY KEY,
    respuesta_id  BIGINT NOT NULL REFERENCES respuesta(id) ON DELETE CASCADE,
    usuario_id    INTEGER REFERENCES usuario(id) ON DELETE SET NULL,
    puntaje       SMALLINT NOT NULL CHECK (puntaje BETWEEN 1 AND 5),
    comentario    TEXT,
    creado_en     TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (respuesta_id, usuario_id)
);

CREATE TABLE IF NOT EXISTS reporte_obsoleto (
    id            BIGSERIAL PRIMARY KEY,
    documento_id  INTEGER NOT NULL REFERENCES documento(id) ON DELETE CASCADE,
    usuario_id    INTEGER REFERENCES usuario(id) ON DELETE SET NULL,
    motivo        TEXT,
    estado        TEXT NOT NULL DEFAULT 'abierto' CHECK (estado IN ('abierto', 'atendido', 'descartado')),
    creado_en     TIMESTAMPTZ NOT NULL DEFAULT now(),
    atendido_en   TIMESTAMPTZ
);

-- Ciclo SECI

-- El vacío no tiene tabla: se calcula de las respuestas sin evidencia y se resuelve al publicar su borrador
CREATE TABLE IF NOT EXISTS borrador (
    id                    BIGSERIAL PRIMARY KEY,
    pregunta              TEXT NOT NULL,
    pregunta_normalizada  TEXT NOT NULL,
    proyecto_id           INTEGER NOT NULL REFERENCES proyecto(id) ON DELETE CASCADE,
    idioma                TEXT NOT NULL,
    contenido             TEXT NOT NULL,
    estado                TEXT NOT NULL DEFAULT 'borrador' CHECK (estado IN ('borrador', 'publicado')),
    documento_id          INTEGER REFERENCES documento(id) ON DELETE SET NULL,
    usuario_id            INTEGER REFERENCES usuario(id) ON DELETE SET NULL,
    creado_en             TIMESTAMPTZ NOT NULL DEFAULT now(),
    publicado_en          TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS borrador_pregunta_idx ON borrador (pregunta_normalizada);

-- Seguridad, auditoría y panel

CREATE TABLE IF NOT EXISTS hallazgo_secreto (
    id             BIGSERIAL PRIMARY KEY,
    documento_id   INTEGER NOT NULL REFERENCES documento(id) ON DELETE CASCADE,
    fragmento_id   BIGINT REFERENCES fragmento(id) ON DELETE SET NULL,
    tipo           TEXT NOT NULL,
    linea          INTEGER,
    notificado     BOOLEAN NOT NULL DEFAULT FALSE,
    notificado_a   TEXT,
    estado         TEXT NOT NULL DEFAULT 'abierto' CHECK (estado IN ('abierto', 'corregido')),
    creado_en      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS evento_auditoria (
    id           BIGSERIAL PRIMARY KEY,
    usuario_id   INTEGER REFERENCES usuario(id) ON DELETE SET NULL,
    consulta_id  BIGINT REFERENCES consulta(id) ON DELETE SET NULL,
    accion       TEXT NOT NULL,
    detalle      JSONB,
    creado_en    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS ejecucion_indexacion (
    id                     BIGSERIAL PRIMARY KEY,
    origen                 TEXT NOT NULL CHECK (origen IN ('manual', 'subida', 'publicacion')),
    inicio                 TIMESTAMPTZ NOT NULL DEFAULT now(),
    fin                    TIMESTAMPTZ,
    documentos_leidos      INTEGER NOT NULL DEFAULT 0,
    documentos_cambiados   INTEGER NOT NULL DEFAULT 0,
    documentos_excluidos   INTEGER NOT NULL DEFAULT 0,
    documentos_borrados    INTEGER NOT NULL DEFAULT 0,
    fragmentos_creados     INTEGER NOT NULL DEFAULT 0,
    hallazgos              INTEGER NOT NULL DEFAULT 0,
    duracion_ms            INTEGER,
    estado                 TEXT NOT NULL DEFAULT 'en-curso' CHECK (estado IN ('en-curso', 'ok', 'error')),
    error                  TEXT
);
