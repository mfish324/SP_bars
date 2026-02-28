"""
Setup Verification Script

Run this script to verify that:
1. All required packages are installed
2. Your Polygon.io API key is configured correctly
3. The API key has the necessary permissions

Usage:
    python test_setup.py
"""

import sys
import os


def check_imports():
    """Check that all required packages are installed."""
    print("Checking required packages...")

    required_packages = [
        ('requests', 'requests'),
        ('pandas', 'pandas'),
        ('numpy', 'numpy'),
        ('matplotlib', 'matplotlib.pyplot'),
        ('seaborn', 'seaborn'),
        ('tqdm', 'tqdm'),
        ('dotenv', 'dotenv'),
        ('openpyxl', 'openpyxl'),
        ('scipy', 'scipy.stats')
    ]

    missing = []
    for display_name, import_name in required_packages:
        try:
            __import__(import_name)
            print(f"  [OK] {display_name}")
        except ImportError:
            print(f"  [X] {display_name} - MISSING")
            missing.append(display_name)

    if missing:
        print(f"\n[ERROR] Missing packages: {', '.join(missing)}")
        print("Install with: pip install -r requirements.txt")
        return False
    else:
        print("\n[OK] All required packages are installed!")
        return True


def check_env_file():
    """Check that .env file exists."""
    print("\nChecking .env file...")

    if not os.path.exists('.env'):
        print("  [X] .env file not found")
        print("\nCreate .env file with:")
        print("  cp .env.example .env")
        print("  Then edit .env and add your Polygon.io API key")
        return False
    else:
        print("  [OK] .env file exists")
        return True


def check_api_key():
    """Check that API key is configured."""
    print("\nChecking API key configuration...")

    from dotenv import load_dotenv
    load_dotenv()

    api_key = os.getenv('POLYGON_API_KEY')

    if not api_key:
        print("  [X] POLYGON_API_KEY not set in .env file")
        print("\nEdit .env and add your API key:")
        print("  POLYGON_API_KEY=your_actual_key_here")
        return False

    if api_key == 'your_api_key_here':
        print("  [X] POLYGON_API_KEY is still set to placeholder value")
        print("\nEdit .env and replace with your actual API key")
        return False

    print(f"  [OK] API key configured (length: {len(api_key)} characters)")
    return True


def test_api_connection():
    """Test connection to Polygon.io API."""
    print("\nTesting Polygon.io API connection...")

    try:
        import requests
        from dotenv import load_dotenv
        load_dotenv()

        api_key = os.getenv('POLYGON_API_KEY')

        # Test with a simple API call
        url = "https://api.polygon.io/v2/aggs/ticker/SPY/range/1/day/2024-01-01/2024-01-02"
        headers = {'Authorization': f'Bearer {api_key}'}

        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 200:
            data = response.json()
            if 'results' in data:
                print("  [OK] API connection successful!")
                print(f"  [OK] API returned {len(data['results'])} data points")
                return True
            else:
                print("  [X] Unexpected API response format")
                return False
        elif response.status_code == 401:
            print("  [X] Authentication failed - check your API key")
            return False
        elif response.status_code == 403:
            print("  [X] Access forbidden - your subscription may not include this data")
            return False
        else:
            print(f"  [X] API error: {response.status_code}")
            print(f"  Response: {response.text}")
            return False

    except requests.exceptions.RequestException as e:
        print(f"  [X] Connection error: {e}")
        return False
    except Exception as e:
        print(f"  [X] Unexpected error: {e}")
        return False


def check_directories():
    """Check/create necessary directories."""
    print("\nChecking project directories...")

    dirs = ['data', 'output', 'src']

    for dir_name in dirs:
        if os.path.exists(dir_name):
            print(f"  [OK] {dir_name}/ exists")
        else:
            os.makedirs(dir_name)
            print(f"  [OK] {dir_name}/ created")

    return True


def main():
    """Run all verification checks."""
    print("\n" + "="*60)
    print("SP_BARS SETUP VERIFICATION")
    print("="*60 + "\n")

    checks = [
        ("Package Installation", check_imports),
        ("Environment File", check_env_file),
        ("API Key Configuration", check_api_key),
        ("API Connection", test_api_connection),
        ("Project Directories", check_directories)
    ]

    results = {}

    for check_name, check_func in checks:
        try:
            results[check_name] = check_func()
        except Exception as e:
            print(f"\n  [X] Error during {check_name}: {e}")
            results[check_name] = False

    # Summary
    print("\n" + "="*60)
    print("VERIFICATION SUMMARY")
    print("="*60 + "\n")

    for check_name, passed in results.items():
        status = "[OK] PASS" if passed else "[X] FAIL"
        print(f"  {status:8} {check_name}")

    all_passed = all(results.values())

    print("\n" + "="*60)
    if all_passed:
        print("[OK] ALL CHECKS PASSED!")
        print("\nYou're ready to run the analysis:")
        print("  python main.py")
    else:
        print("[X] SOME CHECKS FAILED")
        print("\nPlease fix the issues above before running the analysis.")
    print("="*60 + "\n")

    return 0 if all_passed else 1


if __name__ == '__main__':
    sys.exit(main())
