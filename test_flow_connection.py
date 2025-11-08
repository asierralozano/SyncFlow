#!/usr/bin/env python3
"""
Simple test script to diagnose Flow/ShotGrid connection issues.
"""
import os
from dotenv import load_dotenv
from shotgun_api3 import Shotgun

# Load environment variables
load_dotenv()

def test_connection():
    """Test connection to Flow Production Tracking."""

    # Get credentials from environment
    flow_url = os.getenv('FLOW_URL')
    flow_script_name = os.getenv('FLOW_SCRIPT_NAME')
    flow_api_key = os.getenv('FLOW_API_KEY')

    print("=" * 60)
    print("Flow Connection Test")
    print("=" * 60)
    print(f"\nFlow URL: {flow_url}")
    print(f"Script Name: {flow_script_name}")
    print(f"API Key: {'*' * (len(flow_api_key) - 4) + flow_api_key[-4:] if flow_api_key else 'MISSING'}")
    print()

    # Check if credentials are present
    if not all([flow_url, flow_script_name, flow_api_key]):
        print("❌ ERROR: Missing credentials in .env file")
        return False

    # Remove quotes from API key if present
    if flow_api_key.startswith('"') and flow_api_key.endswith('"'):
        flow_api_key = flow_api_key[1:-1]
        print(f"⚠️  Note: Removed quotes from API key")
        print()

    try:
        print("Attempting to connect to Flow...")
        sg = Shotgun(
            flow_url,
            script_name=flow_script_name,
            api_key=flow_api_key
        )

        print("✓ Connection object created successfully")

        # Try a simple query to verify the connection works
        print("\nTesting API access with a simple query...")
        result = sg.find_one('Project', [], ['name'])

        if result:
            print(f"✓ Successfully queried Flow!")
            print(f"  Found project: {result.get('name', 'Unknown')}")

            # Try to get all projects
            print("\nFetching all active projects...")
            projects = sg.find('Project', [['sg_status', 'is', 'Active']], ['id', 'code', 'name'])
            print(f"✓ Found {len(projects)} active projects:")
            for proj in projects[:5]:  # Show first 5
                print(f"  - {proj.get('code', 'N/A')}: {proj.get('name', 'N/A')}")
            if len(projects) > 5:
                print(f"  ... and {len(projects) - 5} more")

            return True
        else:
            print("⚠️  Connection succeeded but no projects found")
            print("  This might indicate:")
            print("  - The script user doesn't have access to any projects")
            print("  - There are no projects in the database")
            return True

    except Exception as e:
        print(f"❌ ERROR: Failed to connect to Flow")
        print(f"\nError type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        print()
        print("Common causes:")
        print("  1. Invalid API credentials")
        print("  2. Incorrect Flow URL")
        print("  3. Script name doesn't exist or is disabled")
        print("  4. Network/firewall issues")
        print("  5. Flow server is down")
        return False

if __name__ == '__main__':
    success = test_connection()
    print()
    print("=" * 60)
    if success:
        print("✓ Flow connection test PASSED")
    else:
        print("❌ Flow connection test FAILED")
    print("=" * 60)
