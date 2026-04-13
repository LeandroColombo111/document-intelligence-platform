import asyncio
import sys
from pathlib import Path

from sqlalchemy import text

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.config import get_settings  # noqa: E402
from app.database import get_engine, init_db  # noqa: E402
from app.models import Base  # noqa: E402


async def main() -> None:
    settings = get_settings()
    print(f"Conectando a PostgreSQL en {settings.postgres_hostport}...")
    await init_db()
    async with get_engine().connect() as conn:
        for table_name in Base.metadata.tables:
            await conn.execute(text(f"SELECT 1 FROM {table_name} LIMIT 1"))
            print(f"✓ Tabla {table_name:<14} creada")
    print("Base de datos inicializada correctamente.")


if __name__ == "__main__":
    asyncio.run(main())
