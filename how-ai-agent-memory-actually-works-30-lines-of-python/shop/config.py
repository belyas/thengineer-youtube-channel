import os

APP_ENV = os.environ["APP_ENV"]
DATABASE = {"test": ":memory:", "prod": "shop.db"}[APP_ENV]
