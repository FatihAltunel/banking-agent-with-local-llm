"""bank_agent veritabanını sentetik veriyle doldurur. Her çalıştırmada aynı veri oluşur."""
import random
import sys
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from getpass import getpass

import psycopg

SEED = 42
# now() kullanılmaz, yoksa tarihler her çalıştırmada değişir
REFERENCE_DATE = datetime(2026, 12, 20, 12, 0, tzinfo=timezone(timedelta(hours=3)))

# (id, ad, son 4 hane, durum, limit, borç, işlem sayısı)
CUSTOMERS = [
    ("1001", "Ayşe Örnek",    "4821", "active", "50000", "12500", 30),
    ("1002", "Mehmet Deneme", "7730", "active", "20000", "19000", 30),
    ("1003", "Zeynep Test",   "1596", "active", "30000", "30000", 25),  # limiti dolmuş
    ("1004", "Ali Örnek",     "3048", "closed", "25000", "3500",  10),  # kapalı kart
    ("1005", "Elif Deneme",   "9174", "active", "15000", "0",     0),   # işlemi yok
    ("1006", "Can Test",      "6205", "active", "40000", "8750",  20),
]

MERCHANTS = {
    "market": ["Yıldız Market", "Şirin Gıda"],
    "restoran": ["Çınar Lokantası", "Köşe Kahve"],
    "akaryakit": ["Işık Akaryakıt"],
    "giyim": ["İnci Giyim"],
    "elektronik": ["Doğa Elektronik"],
    "fatura": ["Örnek Elektrik", "Örnek İnternet"],
    "diger": ["Gül Kırtasiye"],
}


def build_transactions(rng: random.Random, card_id: int, count: int, status: str) -> list[tuple]:
    rows = []
    # kapalı kartta son 60 günde işlem olmaz
    newest_day = 60 if status == "closed" else 0

    for _ in range(count):
        occurred_at = REFERENCE_DATE - timedelta(
            days=rng.randint(newest_day, 180), minutes=rng.randint(0, 720)
        )
        kind = rng.choices(["purchase", "refund", "payment"], weights=[85, 5, 10])[0]
        # kuruş tam sayı üretilir, sonra Decimal'e bölünür. float hiç kullanılmaz
        amount = Decimal(rng.randint(5_000, 250_000)) / 100

        if kind == "payment":
            category, merchant = None, "Kart borcu ödemesi"
        else:
            category = rng.choice(list(MERCHANTS))
            merchant = rng.choice(MERCHANTS[category])

        rows.append((card_id, occurred_at, merchant, kind, category, amount))
    return rows


def main() -> None:
    reset = "--reset" in sys.argv
    rng = random.Random(SEED)

    with psycopg.connect(
        host="localhost", dbname="bank_agent", user="postgres",
        password=getpass("postgres şifresi: "), connect_timeout=5,
    ) as conn, conn.cursor() as cur:
        cur.execute("SELECT count(*) FROM customers")
        if cur.fetchone()[0] > 0:
            if not reset:
                print("Tablolarda veri var. Silip yeniden yüklemek için: python db\\seed.py --reset")
                return
            cur.execute("TRUNCATE transactions, cards, customers RESTART IDENTITY")

        for customer_id, name, last4, status, limit_tl, debt_tl, count in CUSTOMERS:
            cur.execute("INSERT INTO customers (id, full_name) VALUES (%s, %s)", (customer_id, name))
            cur.execute(
                "INSERT INTO cards (customer_id, last4, status, limit_tl, debt_tl) "
                "VALUES (%s, %s, %s, %s, %s) RETURNING id",
                (customer_id, last4, status, Decimal(limit_tl), Decimal(debt_tl)),
            )
            card_id = cur.fetchone()[0]
            cur.executemany(
                "INSERT INTO transactions (card_id, occurred_at, merchant, type, category, amount_tl) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                build_transactions(rng, card_id, count, status),
            )

        cur.execute(
            "SELECT c.customer_id, c.status, c.limit_tl, c.debt_tl, "
            "       count(t.id), coalesce(sum(t.amount_tl), 0) "
            "FROM cards c LEFT JOIN transactions t ON t.card_id = c.id "
            "GROUP BY c.id ORDER BY c.customer_id"
        )
        print("musteri | durum  |    limit |     borc | adet | islem toplami")
        for row in cur.fetchall():
            print("{:7} | {:6} | {:8} | {:8} | {:4} | {:13}".format(*row))


if __name__ == "__main__":
    main()