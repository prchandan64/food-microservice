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

        campus_fallback_stops = [
            {
                "stop_id": "99999999-9999-4999-b999-999999999999",
                "name": "Vidyashilp Campus Main Gate Shuttle Stop",
                "stop_name": "Vidyashilp Campus Main Gate Shuttle Stop",
                "code": "VU-GATE-01",
                "stop_code": "VU-GATE-01",
                "location": "Main Entrance Security Terminal, Bettenahalli",
                "latitude": 13.2201,
                "longitude": 77.5688,
            },
            {
                "stop_id": "88888888-8888-4888-b888-888888888888",
                "name": "North Academic Pavilion Bus Bay",
                "stop_name": "North Academic Pavilion Bus Bay",
                "code": "VU-NORTH-02",
                "stop_code": "VU-NORTH-02",
                "location": "Academic Block 2 & Library Courtyard",
                "latitude": 13.2215,
                "longitude": 77.5702,
            },
            {
                "stop_id": "77777777-7777-4777-b777-777777777777",
                "name": "Central Dining Commons Transit Point",
                "stop_name": "Central Dining Commons Transit Point",
                "code": "VU-DINING-03",
                "stop_code": "VU-DINING-03",
                "location": "Student Activity Center & Food Court Hub",
                "latitude": 13.2198,
                "longitude": 77.5714,
            },
        ]

        async with httpx.AsyncClient(timeout=1.5) as client:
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
            "status": "FALLBACK_STANDALONE",
            "source_url": candidate_urls[0],
            "stops": campus_fallback_stops,
            "count": len(campus_fallback_stops),
            "error": "Transportation microservice is offline. Using official Vidyashilp campus transit stops.",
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
