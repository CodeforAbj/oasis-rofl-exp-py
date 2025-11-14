"""Test script to verify weather API is working"""
import os
from dotenv import load_dotenv
from src.evaluator import fetch_weather, compute_sum, compute_score

# Load environment variables from .env.rofl
load_dotenv('.env.rofl')

def test_weather_api():
    """Test the weather API functionality"""

    print("=" * 60)
    print("TESTING WEATHER API")
    print("=" * 60)

    # Get API key from environment
    api_key = os.getenv('WEATHER_API_KEY')

    if not api_key:
        print("[ERROR] WEATHER_API_KEY not found in .env file")
        print("   Please add your API key to .env:")
        print("   WEATHER_API_KEY=your_api_key_here")
        return False

    print(f"[OK] API Key loaded: ***{api_key[-4:]}")
    print()

    # Test cities
    test_cities = ["London", "Tokyo", "New York"]

    for city in test_cities:
        print(f"Testing city: {city}")
        print("-" * 40)

        try:
            temperature = fetch_weather(city, api_key)

            if temperature is not None:
                print(f"[OK] Success!")
                print(f"   Temperature: {temperature} C")
                print()
            else:
                print(f"[ERROR] Failed to fetch weather for {city}")
                print()
                return False

        except Exception as e:
            print(f"[ERROR] Error: {str(e)}")
            print()
            return False

    print("=" * 60)
    print("[OK] ALL WEATHER API TESTS PASSED!")
    print("=" * 60)
    return True


def test_computation():
    """Test the computation functions"""

    print()
    print("=" * 60)
    print("TESTING COMPUTATION FUNCTIONS")
    print("=" * 60)

    # Test data
    a = 10
    b = 20
    temperature = 15.7

    print(f"Test inputs: a={a}, b={b}, temperature={temperature} C")
    print()

    # Test sum
    sum_value = compute_sum(a, b)
    print(f"[OK] compute_sum({a}, {b}) = {sum_value}")
    assert sum_value == 30, f"Expected 30, got {sum_value}"

    # Test score
    score = compute_score(temperature, sum_value)
    print(f"[OK] compute_score({temperature}, {sum_value}) = {score}")
    expected_score = round(temperature) + sum_value  # 16 + 30 = 46
    assert score == expected_score, f"Expected {expected_score}, got {score}"

    print()
    print("=" * 60)
    print("[OK] ALL COMPUTATION TESTS PASSED!")
    print("=" * 60)
    return True


def main():
    """Run all tests"""
    print()
    print("STARTING EVALUATOR TESTS")
    print()

    # Test weather API
    weather_ok = test_weather_api()

    if not weather_ok:
        print()
        print("[ERROR] Weather API tests failed. Please check:")
        print("   1. WEATHER_API_KEY is set in .env")
        print("   2. API key is valid")
        print("   3. You have internet connection")
        print("   4. API quota is not exceeded")
        return

    # Test computation
    comp_ok = test_computation()

    if weather_ok and comp_ok:
        print()
        print("=" * 60)
        print("[SUCCESS] ALL TESTS PASSED!")
        print("=" * 60)
        print("Your evaluator module is ready to use!")
        print()


if __name__ == "__main__":
    main()
