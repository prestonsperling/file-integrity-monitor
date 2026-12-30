import logging
from alerts import format_alert

logging.basicConfig(
    filename="security.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

LOG_LEVELS = {
    "LOW": logging.INFO,
    "MEDIUM": logging.WARNING,
    "HIGH": logging.ERROR,
    "CRITICAL": logging.CRITICAL
}

def log_changes(alerts):
    for alert in alerts:
        level = LOG_LEVELS[alert["severity"]]

        logging.log(
            level,
            "%s",
            format_alert(alert)
        )
    