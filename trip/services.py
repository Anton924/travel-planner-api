import requests
from django.core.cache import cache

AIC_BASE_URL = "https://api.artic.edu/api/v1"


def get_artwork(external_id: int) -> dict | None:
    cache_key = f"artwork_{external_id}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    response = requests.get(
        f"{AIC_BASE_URL}/artworks/{external_id}",
        params={"fields": "id,title"}
    )
    if response.status_code != 200:
        return None

    data = response.json()["data"]
    cache.set(cache_key, data, timeout=300)
    return data