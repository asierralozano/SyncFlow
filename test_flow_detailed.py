#!/usr/bin/env python3
"""
Detailed test script to diagnose Flow/ShotGrid connection issues.
"""
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_detailed_connection():
    """Test connection with detailed debugging."""

    # Get credentials from environment
    flow_url = os.getenv('FLOW_URL')
    flow_script_name = os.getenv('FLOW_SCRIPT_NAME')
    flow_api_key = os.getenv('FLOW_API_KEY')

    print("=" * 60)
    print("Detailed Flow Connection Test")
    print("=" * 60)
    print(f"\nFlow URL: '{flow_url}'")
    print(f"Script Name: '{flow_script_name}'")
    print(f"API Key length: {len(flow_api_key) if flow_api_key else 0}")
    print(f"API Key (last 4): ...{flow_api_key[-4:] if flow_api_key else ''}")
    print()

    # Import shotgun_api3 and check version
    try:
        import shotgun_api3
        print(f"shotgun_api3 version: {shotgun_api3.__version__ if hasattr(shotgun_api3, '__version__') else 'Unknown'}")
        print(f"shotgun_api3 location: {shotgun_api3.__file__}")
    except ImportError as e:
        print(f"ERROR: Could not import shotgun_api3: {e}")
        return False
    print()

    # Try different connection methods
    print("Test 1: Basic connection attempt")
    print("-" * 60)
    try:
        from shotgun_api3 import Shotgun

        print(f"Creating Shotgun instance...")
        print(f"  URL: {flow_url}")
        print(f"  Script: {flow_script_name}")
        print(f"  API Key: {'*' * 10}...")

        # Enable detailed logging
        import logging
        logging.basicConfig()
        logger = logging.getLogger('shotgun_api3')
        logger.setLevel(logging.DEBUG)

        sg = Shotgun(
            flow_url,
            script_name=flow_script_name,
            api_key=flow_api_key
        )

        print("✓ Shotgun instance created")

        # Try to access the server info
        print("\nAttempting server_info call...")
        info = sg.server_info
        print(f"✓ Server info retrieved: {info}")

        return True

    except Exception as e:
        print(f"❌ ERROR: {type(e).__name__}")
        print(f"Message: {str(e)}")

        # Print full traceback
        import traceback
        print("\nFull traceback:")
        traceback.print_exc()

        return False

if __name__ == '__main__':
    success = test_detailed_connection()
    print()
    print("=" * 60)
    if success:
        print("✓ Connection test PASSED")
    else:
        print("❌ Connection test FAILED")
    print("=" * 60)
