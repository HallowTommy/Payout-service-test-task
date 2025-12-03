from dotenv import load_dotenv
import os
import psycopg2

load_dotenv()

print("Before cleanup PG* env vars:")
for k, v in os.environ.items():
    if k.upper().startswith("PG"):
        print(k, "=", v)

# Жёстко выпилим всё PG* из окружения этого процесса
for k in list(os.environ.keys()):
    if k.upper().startswith("PG"):
        del os.environ[k]

print("\nAfter cleanup PG* env vars:")
for k, v in os.environ.items():
    if k.upper().startswith("PG"):
        print(k, "=", v)

# И давай локально попробуем host=localhost, а не 'db'
DB_NAME = os.getenv("POSTGRES_DB", "payout_db")
DB_USER = os.getenv("POSTGRES_USER", "payout_user")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "payout_pass")
DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")

print("\nUsing:")
print("DB:", DB_NAME)
print("USER:", DB_USER)
print("HOST:", DB_HOST)
print("PORT:", DB_PORT)

conn = psycopg2.connect(
    dbname=DB_NAME,
    user=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
)

print("CONNECTED:", conn)
conn.close()
