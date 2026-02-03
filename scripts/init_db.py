"""
Script para inicializar o banco de dados
"""
import sys
from pathlib import Path

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from database.repositories import init_db
from config.settings import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """Inicializa o banco de dados"""
    logger.info("Initializing database...")
    logger.info(f"Database URL: {settings.DATABASE_URL}")
    
    try:
        init_db()
        logger.info("✓ Database initialized successfully!")
        logger.info(f"Database file: {settings.BASE_DIR / 'ironcore.db'}")
    except Exception as e:
        logger.error(f"✗ Failed to initialize database: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
