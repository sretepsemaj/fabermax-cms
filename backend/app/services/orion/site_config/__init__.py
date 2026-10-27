from .decide import decide_site_route as decide_site_config_route
from .page_context import get_page_context as get_site_config_context
from .setup import (
    propose_site_config_from_summary,
    propose_site_config_post,
)

# Compatibility aliases during site_config normalization.
get_page_context = get_site_config_context
decide_site_route = decide_site_config_route

__all__ = [
    "decide_site_config_route",
    "decide_site_route",
    "get_page_context",
    "get_site_config_context",
    "propose_site_config_from_summary",
    "propose_site_config_post",
]
