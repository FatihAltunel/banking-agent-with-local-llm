BEGIN;

-- şifre bilerek yok, sonradan \password ile verilecek
CREATE ROLE agent_reader LOGIN;

-- varsayılan olarak herkese (PUBLIC) açık olan veritabanı yetkilerini kapat
REVOKE ALL ON DATABASE bank_agent FROM PUBLIC;

GRANT CONNECT ON DATABASE bank_agent TO agent_reader;
GRANT USAGE ON SCHEMA public TO agent_reader;
GRANT SELECT ON cards, transactions TO agent_reader;

-- ek önlem: bu kullanıcının işlemleri salt okunur başlar
ALTER ROLE agent_reader SET default_transaction_read_only = on;

COMMIT;