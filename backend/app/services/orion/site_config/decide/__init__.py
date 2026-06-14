from .service import decide_site_config_route

# Compatibility alias during site_config normalization.
decide_site_route = decide_site_config_route

__all__ = ["decide_site_config_route", "decide_site_route"]
