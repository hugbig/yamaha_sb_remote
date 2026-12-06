"""Constants shared by the integration modules."""

DOMAIN = "yamaha_sb_remote"
DEVICE_MANUFACTURER = "YAMAHA"
DEFAULT_NAME = "Yamaha SR-C20A"
SUPPORTED_DOMAINS = ["media_player", "switch", "number", "select", "button"]
CONF_MODEL = "model"
CONF_POLLING_AUTO = "polling_auto"
CONF_POLLING_INTERVAL = "polling_interval"
DEFAULT_POLLING_INTERVAL = 30  # seconds
MIN_POLLING_INTERVAL = 10
MAX_POLLING_INTERVAL = 86400
