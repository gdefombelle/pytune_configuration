"""Origines du front applicatif. La vitrine et les callbacks des API restent distincts."""
import os
from urllib.parse import urlsplit

STUDIO = "https://studio.pytune.com"
LOCAL = "http://localhost:5174"


def studio_origin(is_dev=None):
    if os.getenv("PYTUNE_LOCAL") == "1":
        return LOCAL
    from .sync_config_singleton import config
    if is_dev is None:
        is_dev = not config.IS_PRODUCTION
    if is_dev:
        value = (getattr(config, "WEB_DEV_HOST_URL", "") or "").rstrip("/")
        return LOCAL if value in ("", "http://localhost:5173", "http://127.0.0.1:5173") else value
    value = (getattr(config, "WEB_PROD_HOST_URL", "") or "").rstrip("/")
    if value in ("", "https://pytune.com", "https://app.pytune.com", "https://www.pytune.com"):
        return STUDIO
    return value


def configure_studio(settings):
    # La liste en base reste la source des autres origines (www, anciens clients…).
    origins = getattr(settings, "ALLOWED_CORS_ORIGINS", None)
    if origins is None:
        return
    if isinstance(origins, str):
        origins = [value.strip() for value in origins.split(",") if value.strip()]
    allowed = list(origins)
    if STUDIO not in allowed:
        allowed.append(STUDIO)
    if os.getenv("PYTUNE_LOCAL") == "1" or getattr(settings, "IS_PRODUCTION", True) is False:
        for origin in (LOCAL, "http://127.0.0.1:5174"):
            if origin not in allowed:
                allowed.append(origin)
    settings.ALLOWED_CORS_ORIGINS = allowed


def oauth_return(target, is_dev):
    """Reconstruire la destination depuis une origine connue, y compris au retour du fournisseur."""
    origin = studio_origin(is_dev)
    try:
        path = urlsplit(target).path if isinstance(target, str) else ""
    except ValueError:
        path = ""
    if path not in {"/login", "/piano-identify"}:
        path = "/login"
    return origin + path
