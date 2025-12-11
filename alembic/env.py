# alembic/env.py
import sys
import os
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool
from alembic import context

# add project root to PYTHONPATH so "app" can be imported
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# this line loads alembic.ini config
config = context.config

# Interpret the config file for Python logging.
fileConfig(config.config_file_name)

# import the app Base and ensure models are imported so metadata is populated
from app.database import Base
# import every module that defines models so Base.metadata is populated:
# adjust these imports to actual model filenames you have
import app.models.auth
import app.models.equipment
import app.models.employees
import app.models.qms
import app.models.orgchart
# if you have additional model modules add them here
# from app.models import other_model

target_metadata = Base.metadata

def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
