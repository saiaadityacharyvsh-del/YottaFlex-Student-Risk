from app import app
from models.database import db
from sqlalchemy import inspect

with app.app_context():

    inspector = inspect(db.engine)

    tables = inspector.get_table_names()

    print("\nDatabase tables:")

    for table in tables:
        print("-", table)

    print("\nTotal tables:", len(tables))