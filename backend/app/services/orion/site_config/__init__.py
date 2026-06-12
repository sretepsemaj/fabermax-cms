from .page_context import get_page_context as get_site_config_context
from .decide import decide_site_route as decide_site_config_route
from .setup import (
    apply_site_config_proposal,
    apply_site_proposal,
    propose_site_config_from_summary,
    propose_site_config_post,
)

# Compatibility aliases during site_config normalization.
get_page_context = get_site_config_context
decide_site_route = decide_site_config_route

__all__ = [
    "apply_site_config_proposal",
    "apply_site_proposal",
    "decide_site_config_route",
    "get_site_config_context",
    "propose_site_config_post",
    "propose_site_config_from_summary",
    "decide_site_route",
    "get_page_context",
]
