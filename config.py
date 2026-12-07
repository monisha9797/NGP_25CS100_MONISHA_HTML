import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "hotel-management-development-key")

    database_url = os.getenv("DATABASE_URL")
    if database_url and database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)
    if database_url and database_url.startswith("postgresql://"):
        database_url = database_url.replace(
            "postgresql://",
            "postgresql+psycopg2://",
            1,
        )

    SQLALCHEMY_DATABASE_URI = database_url or os.getenv(
        "MYSQL_DATABASE_URL",
        "mysql+pymysql://root:@localhost/hotel_db",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False