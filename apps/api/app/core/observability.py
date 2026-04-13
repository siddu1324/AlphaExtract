import logging

API_LOGGER_NAME = "alphaextract.api"
api_logger = logging.getLogger(API_LOGGER_NAME)


def configure_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    api_logger.setLevel(logging.INFO)
