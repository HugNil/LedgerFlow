from alembic import context

from app.config import database_url, test_database_url
from app.db import create_database_engine
from app.models import Base

section = context.config.config_ini_section
if section == "test":
    url = test_database_url()
elif section == "alembic":
    url = database_url()
else:
    raise ValueError(f"Unknown migration target: {section}")

engine = create_database_engine(url)
try:
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()
finally:
    engine.dispose()
