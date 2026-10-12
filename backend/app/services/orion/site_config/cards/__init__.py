from __future__ import annotations

from .registry import (
    get_next_site_card_key as get_next_site_config_card_key,
)
from .registry import (
    get_site_card_contract as get_site_config_card_contract,
)
from .registry import (
    get_site_card_contracts as get_site_config_card_contracts,
)
from .registry import (
    get_site_card_fallback_answer as get_site_config_card_fallback_answer,
)
from .registry import (
    get_site_card_item as get_site_config_card_item,
)
from .registry import (
    get_site_card_registry as get_site_config_card_registry,
)
from .registry import (
    summarize_site_card as summarize_site_config_card,
)

# Compatibility aliases during site_config normalization.
get_site_card_contract = get_site_config_card_contract
get_site_card_contracts = get_site_config_card_contracts
get_site_card_fallback_answer = get_site_config_card_fallback_answer
get_next_site_card_key = get_next_site_config_card_key
get_site_card_item = get_site_config_card_item
get_site_card_registry = get_site_config_card_registry
summarize_site_card = summarize_site_config_card

__all__ = [
    "get_next_site_card_key",
    "get_next_site_config_card_key",
    "get_site_card_contract",
    "get_site_card_contracts",
    "get_site_card_fallback_answer",
    "get_site_card_item",
    "get_site_card_registry",
    "get_site_config_card_contract",
    "get_site_config_card_contracts",
    "get_site_config_card_fallback_answer",
    "get_site_config_card_item",
    "get_site_config_card_registry",
    "summarize_site_card",
    "summarize_site_config_card",
]
