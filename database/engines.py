from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from conf import DATABASE_URL
from sqlalchemy import create_engine

async_engine = create_async_engine(DATABASE_URL, echo=False)
# engine = create_engine(DATABASE_URL,
#                        connect_args={'check_same_thread': False})


async_session = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)
