"""Bootstrap module for the updatedquant trading system."""

from src.config.settings import get_settings
from src.utils.logger import configure_logging


def main() -> None:
    settings = get_settings()
    logger = configure_logging(log_level=settings.log_level, log_dir=f"{settings.data_dir}/logs")

    logger.info(
        "service_startup",
        extra={
            "environment": settings.environment,
            "database_url": settings.database_url,
        },
    )


if __name__ == "__main__":
    main()
