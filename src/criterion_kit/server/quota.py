"""quota: free-tier verification quota with a paid-upgrade path.

The free quota lets a developer run their first side-by-side verifications
(with criteria vs without) at zero cost. Once exhausted, the API returns a
clear upgrade hint instead of silently degrading. Quota size is configurable
via ``CRITERION_KIT_FREE_QUOTA`` (default 20).
"""

from __future__ import annotations

from .auth import ApiKeyStore, QuotaExceededError

__all__ = ["ApiKeyStore", "QuotaExceededError"]
