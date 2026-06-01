"""Application lifecycle: logging, UI, top-level errors."""

import logging

from debot.config.settings import Settings
from debot.core.logging_config import setup_logging
from debot.ui.main_window import MainWindow

logger = logging.getLogger(__name__)


class Application:
    def __init__(self, *, debug: bool = False) -> None:
        self._settings = Settings.from_env(debug=debug)

    def run(self) -> None:
        setup_logging(debug=self._settings.debug)
        logger.info("Starting %s", "debot")
        try:
            MainWindow(settings=self._settings).show()
        except Exception:
            logger.exception("Application failed")
            raise
