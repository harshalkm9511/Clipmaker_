import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text

DATABASE_URL = "postgresql://user:password@localhost:5432/videoclips"

def check_users():
    try:
        engine = create_engine(DATABASE_URL)
        with engine.connect() as connection:
            result = connection.execute(text("SELECT email FROM users"))
            users = result.fetchall()
            print(f"Users in database: {[u[0] for u in users]}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_users()
