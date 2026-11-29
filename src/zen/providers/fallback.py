"""fallback/1: use the primary client; on a provider error use the fallback for that request only. Every fallback is counted and tagged."""
from __future__ import annotations


class FallbackClient:
    def __init__(self, primary, fallback):
        self.primary, self.fallback, self.used = primary, fallback, 0

    async def complete(self, req):
        from zen.providers.base import BudgetExhausted, ProviderConfigError, ProviderError
        try:
            return await self.primary.complete(req)
        except ProviderError as e:
            if isinstance(e, (BudgetExhausted, ProviderConfigError)):          # never spend round a cap
                raise
            self.used += 1
            req.metadata = {**(req.metadata or {}), "fallback_for": type(e).__name__}
            return await self.fallback.complete(req)

    def __getattr__(self, k):
        return getattr(self.primary, k)
