"""Business logic module - Weather API and computation"""
import requests
import logging
import time
from typing import Optional

logger = logging.getLogger(__name__)


def fetch_weather(city: str, api_key: str) -> Optional[float]:
    """
    Fetch current temperature for a city from OpenWeatherMap API.

    Args:
        city: City name (e.g., "London", "Tokyo")
        api_key: OpenWeatherMap API key

    Returns:
        Temperature in Celsius, or None if request fails

    Raises:
        requests.RequestException: If API request fails
    """
    api_url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        'q': city,
        'appid': api_key,
        'units': 'metric'  # Celsius
    }

    logger.debug(f"[Weather API] Fetching weather for city: {city}")
    logger.debug(f"[Weather API] Request URL: {api_url}")
    logger.debug(f"[Weather API] Params: q={city}, units=metric, appid=***{api_key[-4:]}")

    start_time = time.time()

    try:
        response = requests.get(api_url, params=params, timeout=10)
        response_time = (time.time() - start_time) * 1000  # Convert to ms

        logger.debug(f"[Weather API] Response status: {response.status_code}")
        logger.debug(f"[Weather API] Response time: {response_time:.2f}ms")

        if response.status_code == 200:
            data = response.json()
            temp = data['main']['temp']

            logger.info(f"[Weather API] ✅ Temperature in {city}: {temp}°C")
            logger.debug(f"[Weather API] Full response: {data}")

            return temp

        else:
            logger.error(f"[Weather API] ❌ Failed with status {response.status_code}")
            logger.error(f"[Weather API] Response: {response.text}")
            return None

    except requests.Timeout:
        logger.error(f"[Weather API] ❌ Request timeout after 10 seconds")
        return None

    except requests.RequestException as e:
        logger.error(f"[Weather API] ❌ Request failed: {str(e)}")
        return None

    except (KeyError, ValueError) as e:
        logger.error(f"[Weather API] ❌ Failed to parse response: {str(e)}")
        return None


def compute_sum(a: int, b: int) -> int:
    """
    Compute the sum of two integers.

    Args:
        a: First integer
        b: Second integer

    Returns:
        Sum of a and b
    """
    result = a + b
    logger.debug(f"[Compute] sum({a}, {b}) = {result}")
    return result


def compute_score(temperature: float, sum_value: int) -> int:
    """
    Compute final score from temperature and sum.
    Formula: round(temperature) + sum

    Args:
        temperature: Temperature in Celsius
        sum_value: Sum from compute_sum()

    Returns:
        Final score as integer
    """
    rounded_temp = round(temperature)
    score = rounded_temp + sum_value

    logger.debug(f"[Compute] Temperature: {temperature}°C → rounded: {rounded_temp}")
    logger.debug(f"[Compute] Sum value: {sum_value}")
    logger.debug(f"[Compute] Final score: {rounded_temp} + {sum_value} = {score}")

    logger.info(f"[Compute] ✅ Score calculated: {score}")

    return score
