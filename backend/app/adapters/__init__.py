from typing import Dict, Type
from app.adapters.base import BaseSourceAdapter
from app.adapters.github import GitHubAdapter
from app.adapters.mock_fixtures import (
    FIXTURE_ALEX_VANCE,
    FIXTURE_ALEX_VANCE_AMBIGUOUS,
    PERSONA_DIRECTORY,
    FIXTURE_PERSONAS,
    get_investigation_dataset,
)

ADAPTER_REGISTRY: Dict[str, Type[BaseSourceAdapter]] = {
    "github": GitHubAdapter,
}

__all__ = [
    "BaseSourceAdapter",
    "GitHubAdapter",
    "ADAPTER_REGISTRY",
    "FIXTURE_ALEX_VANCE",
    "FIXTURE_ALEX_VANCE_AMBIGUOUS",
    "PERSONA_DIRECTORY",
    "FIXTURE_PERSONAS",
    "get_investigation_dataset",
]
