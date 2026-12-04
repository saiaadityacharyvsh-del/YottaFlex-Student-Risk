import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-for-production")
    # A local full database can be selected with DATABASE_PATH. The committed
    # gzip seed is expanded to /tmp at runtime for Render deployments.
    DATABASE_PATH = os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "data", "generated", "seed_data.db"))
    DATABASE_GZIP_PATH = os.path.join(BASE_DIR, "data", "dashboard_seed.db.gz")
    RUNTIME_DATABASE_PATH = os.environ.get("RUNTIME_DATABASE_PATH", "/tmp/yottaflex_dashboard.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
