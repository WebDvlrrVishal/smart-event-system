import os

class Config:
    SECRET_KEY = "your-secret-key-change-this"
    SQLALCHEMY_DATABASE_URI = "sqlite:///events.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    QR_CODE_FOLDER = os.path.join(os.getcwd(), "static", "qrcodes")
    CERTIFICATE_FOLDER = os.path.join(os.getcwd(), "certificates")
