-- Физическая модель данных хаба обмена информацией
-- СУБД: PostgreSQL 15+

DROP TABLE IF EXISTS message_tags CASCADE;
DROP TABLE IF EXISTS messages CASCADE;
DROP TABLE IF EXISTS documents CASCADE;
DROP TABLE IF EXISTS batches CASCADE;
DROP TABLE IF EXISTS tags CASCADE;
DROP TABLE IF EXISTS cultures CASCADE;
DROP TABLE IF EXISTS users CASCADE;
DROP TYPE IF EXISTS user_role CASCADE;
DROP TYPE IF EXISTS batch_status CASCADE;
DROP TYPE IF EXISTS document_type CASCADE;

CREATE TYPE user_role AS ENUM ('agronomist', 'operator', 'manager',
                                'supplier', 'buyer',
                                'product_owner', 'scrum_master');

CREATE TYPE batch_status AS ENUM ('CREATED', 'DOCS_PENDING', 'READY',
                                   'SHIPPED', 'ACCEPTED', 'CLAIMED');

CREATE TYPE document_type AS ENUM ('INVOICE', 'QUALITY_CERT', 'PHYTOSANITARY',
                                    'ACCEPTANCE_ACT', 'CLAIM', 'AGRO_REPORT');

CREATE TABLE users (
    login         VARCHAR(50) PRIMARY KEY,
    full_name     VARCHAR(200) NOT NULL,
    role          user_role NOT NULL,
    registered_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE cultures (
    id               SERIAL PRIMARY KEY,
    name             VARCHAR(100) NOT NULL UNIQUE,
    optimal_temp     NUMERIC(5,2) NOT NULL CHECK (optimal_temp BETWEEN -10 AND 60),
    optimal_humidity NUMERIC(5,2) NOT NULL CHECK (optimal_humidity BETWEEN 0 AND 100),
    growth_days      INTEGER NOT NULL CHECK (growth_days > 0)
);

CREATE TABLE tags (
    id   SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE batches (
    id           SERIAL PRIMARY KEY,
    supplier     VARCHAR(50) NOT NULL REFERENCES users(login) ON DELETE RESTRICT,
    culture_id   INTEGER NOT NULL REFERENCES cultures(id) ON DELETE RESTRICT,
    volume_kg    NUMERIC(10,2) NOT NULL CHECK (volume_kg > 0),
    harvest_date DATE NOT NULL,
    status       batch_status NOT NULL DEFAULT 'CREATED',
    buyer        VARCHAR(50) REFERENCES users(login) ON DELETE SET NULL,
    created_at   TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE documents (
    id          SERIAL PRIMARY KEY,
    batch_id    INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
    type        document_type NOT NULL,
    number      VARCHAR(100) NOT NULL,
    uploader    VARCHAR(50) NOT NULL REFERENCES users(login) ON DELETE RESTRICT,
    file_path   TEXT,
    status      VARCHAR(20) NOT NULL DEFAULT 'UPLOADED',
    uploaded_at TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE (batch_id, type, number)
);

CREATE TABLE messages (
    id          SERIAL PRIMARY KEY,
    author      VARCHAR(50) NOT NULL REFERENCES users(login) ON DELETE RESTRICT,
    culture_id  INTEGER NOT NULL REFERENCES cultures(id) ON DELETE RESTRICT,
    tag_id      INTEGER NOT NULL REFERENCES tags(id) ON DELETE RESTRICT,
    batch_id    INTEGER REFERENCES batches(id) ON DELETE SET NULL,
    text        TEXT NOT NULL CHECK (char_length(text) >= 3),
    temperature NUMERIC(5,2) CHECK (temperature BETWEEN -10 AND 60),
    humidity    NUMERIC(5,2) CHECK (humidity BETWEEN 0 AND 100),
    created_at  TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE message_tags (
    message_id INTEGER NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
    tag_id     INTEGER NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (message_id, tag_id)
);

-- Индексы
CREATE INDEX idx_messages_culture ON messages(culture_id);
CREATE INDEX idx_messages_author  ON messages(author);
CREATE INDEX idx_messages_created ON messages(created_at);
CREATE INDEX idx_messages_batch   ON messages(batch_id);
CREATE INDEX idx_batches_supplier ON batches(supplier);
CREATE INDEX idx_batches_status   ON batches(status);
CREATE INDEX idx_batches_buyer    ON batches(buyer);
CREATE INDEX idx_documents_batch  ON documents(batch_id);
CREATE INDEX idx_documents_type   ON documents(type);