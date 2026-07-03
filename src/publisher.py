import logging

import httpx

from src.config import settings
from src.models import DemoBackendPayload
from src.utils import retry

logger = logging.getLogger(__name__)


@retry(max_attempts=3, delay=2.0)
def publish_company_data(payload: DemoBackendPayload) -> bool:
    if not settings.enable_webhook:
        return False
    url = settings.demo_backend_url
    data = payload.model_dump(exclude_none=True)

    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.post(url, json=data)

        if response.is_success:
            logger.info("Published data for %s: %s", payload.company_name, response.status_code)
            return True
        else:
            logger.error(
                "Failed to publish %s: HTTP %d - %s",
                payload.company_name, response.status_code, response.text,
            )
            return False
    except httpx.ConnectError:
        logger.warning(
            "Could not connect to %s. Is the backend server running? "
            "Data for %s was extracted but not published: %s",
            url, payload.company_name, data
        )
        # Return False instead of crashing so the pipeline continues
        return False
