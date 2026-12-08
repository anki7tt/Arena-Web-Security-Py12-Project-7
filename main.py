import logging
import os
import sys

from bot.bot_controller import BotController
from bot.config import ConfigError, load_config


def setup_logging(log_file: str) -> logging.Logger:
    directory = os.path.dirname(log_file)
    if directory:
        os.makedirs(directory, exist_ok=True)

    logger = logging.getLogger("ops_bot")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(threadName)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)
    return logger


def main() -> int:
    try:
        config = load_config()
    except ConfigError as exc:
        print(f"[Configuration Error] {exc}", file=sys.stderr)
        print(
            "Hint: Copy .env.example to .env and configure TELEGRAM_BOT_TOKEN and WHITELISTED_ADMINS.",
            file=sys.stderr,
        )
        return 1

    logger = setup_logging(config.app_log)
    controller = BotController(config=config, logger=logger)
    controller.run_polling()
    return 0


if __name__ == "__main__":
    sys.exit(main())
