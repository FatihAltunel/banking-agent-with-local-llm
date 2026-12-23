BEGIN;

CREATE TABLE customers (
    id         TEXT PRIMARY KEY CHECK (id ~ '^[0-9]{4}$'),  -- "10O1" gibi bozuk kimliği engeller
    full_name  TEXT NOT NULL CHECK (btrim(full_name) <> '') -- isimsiz veya boş isimli kayıt olmaz
);

CREATE TABLE cards (
    id          INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    -- REFERENCES: sahipsiz kart olmaz. UNIQUE: müşteriye ikinci kart eklenemez
    customer_id TEXT NOT NULL UNIQUE REFERENCES customers (id),
    last4       CHAR(4) NOT NULL CHECK (last4 ~ '^[0-9]{4}$'),  -- tam kart numarası sığmaz
    status      TEXT NOT NULL DEFAULT 'active'
                CHECK (status IN ('active', 'closed')),         -- 'aktif', 'Active' gibi yazımlar girmez
    limit_tl    NUMERIC(12,2) NOT NULL CHECK (limit_tl > 0),
    debt_tl     NUMERIC(12,2) NOT NULL DEFAULT 0 CHECK (debt_tl >= 0),
    CHECK (debt_tl <= limit_tl)                                 -- kullanılabilir limit eksiye düşmez
);

CREATE TABLE transactions (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    card_id     INTEGER NOT NULL REFERENCES cards (id),         -- kartsız işlem olmaz
    occurred_at TIMESTAMPTZ NOT NULL,                           -- tarihsiz işlem filtrelerden kaybolur
    merchant    TEXT NOT NULL CHECK (btrim(merchant) <> ''),
    type        TEXT NOT NULL CHECK (type IN ('purchase', 'refund', 'payment')),
    category    TEXT CHECK (category IN
                ('market', 'restoran', 'akaryakit', 'giyim', 'elektronik', 'fatura', 'diger')),
    amount_tl   NUMERIC(12,2) NOT NULL CHECK (amount_tl > 0),   -- yönü işaret değil type belirler
    -- ödemenin kategorisi olmaz, harcama ve iadenin olmak zorunda
    CHECK ((type = 'payment') = (category IS NULL))
);

-- "bu kartın son işlemleri" sorgusu tüm tabloyu taramasın
CREATE INDEX ix_transactions_card_date ON transactions (card_id, occurred_at DESC);

COMMIT;