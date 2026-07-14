import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'tcm.db')}")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
SESSION_MAX_AGE = 3600 * 24  # 24 hours
APP_VERSION = "1.0.0"
APP_NAME = "TCM Decoction Chemistry Database"
