class Config:
    SECRET_KEY = "hotel_management_secret"

    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:@localhost/hotel_db"

    SQLALCHEMY_TRACK_MODIFICATIONS = False