import logging
import httpx
from typing import List, Dict, Any, Optional
from app.core.config import settings

logger = logging.getLogger("food.transportation_integration")


class TransportationClient:
    """Decoupled REST client to communicate with Transportation Microservice.
    Enforces strict failure isolation and resilience:
    - Never blocks Food core checkout or dining operations.
    - Gracefully degrades when Transportation service is offline.
    """

    @classmethod
    async def get_transit_stops(cls) -> Dict[str, Any]:
        """Fetch active campus transit stops from Transportation microservice via REST."""
        # Standard endpoints: /api/v1/transport/stops or /api/v1/stops
        base_url = settings.TRANSPORTATION_SERVICE_URL.rstrip("/")
        candidate_urls = [
            f"{base_url}/api/v1/transport/stops",
            f"{base_url}/api/v1/stops",
        ]

        async with httpx.AsyncClient(timeout=settings.TRANSPORTATION_TIMEOUT_SECONDS) as client:
            for url in candidate_urls:
                try:
                    response = await client.get(url)
                    if response.status_code == 200:
                        stops = response.json()
                        return {
                            "status": "AVAILABLE",
                            "source_url": url,
                            "stops": stops,
                            "count": len(stops),
                            "error": None,
                        }
                except (httpx.RequestError, httpx.TimeoutException) as e:
                    logger.warning(f"Transportation service query to {url} failed: {str(e)}")
                    continue

        return {
            "status": "UNAVAILABLE",
            "source_url": candidate_urls[0],
            "stops": [],
            "count": 0,
            "error": "Transportation service is currently unreachable. Live stop lookup temporarily degraded.",
        }

    @classmethod
    def get_transit_stops_sync(cls) -> Dict[str, Any]:
        """Synchronous version for standard endpoints or background workers."""
        base_url = settings.TRANSPORTATION_SERVICE_URL.rstrip("/")
        candidate_urls = [
            f"{base_url}/api/v1/transport/stops",
            f"{base_url}/api/v1/stops",
        ]

        with httpx.Client(timeout=settings.TRANSPORTATION_TIMEOUT_SECONDS) as client:
            for url in candidate_urls:
                try:
                    response = client.get(url)
                    if response.status_code == 200:
                        stops = response.json()
                        return {
                            "status": "AVAILABLE",
                            "source_url": url,
                            "stops": stops,
                            "count": len(stops),
                            "error": None,
                        }
                except (httpx.RequestError, httpx.TimeoutException) as e:
                    logger.warning(f"Transportation service sync query to {url} failed: {str(e)}")
                    continue

        return {
            "status": "UNAVAILABLE",
            "source_url": candidate_urls[0],
            "stops": [],
            "count": 0,
            "error": "Transportation service is currently unreachable. Live stop lookup temporarily degraded.",
        }
