from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from app.core.config import settings

url = URL.create(
    "mysql+pymysql",
    username=settings.mysql_user,
    password=settings.mysql_password,
    host=settings.mysql_host,
    port=settings.mysql_port,
    database=settings.mysql_database,
    query={"charset": "utf8mb4"},
)

engine = create_engine(
    url,
    pool_pre_ping=True,
    pool_recycle=1800,
    pool_timeout=5,
    connect_args={"connect_timeout": 5},
)


def check_mysql() -> bool:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return True
