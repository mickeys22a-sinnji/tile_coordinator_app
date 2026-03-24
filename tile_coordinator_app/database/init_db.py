from database.db import init_database


def main() -> None:
    init_database()
    print("SQLite database initialized.")


if __name__ == "__main__":
    main()
