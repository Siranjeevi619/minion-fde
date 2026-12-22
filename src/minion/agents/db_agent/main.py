from sqlalchemy import text

from src.config.db import engine


def main():
    with engine.connect() as connection:
        res = connection.execute(text("SELECT 1"))
        print(res.scalar())
        print("database connected successfully")


if __name__ == "__main__":
    main()
