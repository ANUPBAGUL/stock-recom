#!/usr/bin/env python3
"""Test the predictions API endpoint."""

import requests
import json

def test_api():
    """Test the predictions API."""
    print("\nTesting Predictions API")
    print("="*70)
    
    try:
        # Test if server is running
        response = requests.get('http://localhost:8000/health', timeout=5)
        print(f"Health Check: {response.status_code}")
        print(f"Response: {response.json()}")
        
        # Test predictions endpoint
        print("\nTesting /api/dashboard/predictions endpoint...")
        response = requests.get('http://localhost:8000/api/dashboard/predictions', timeout=5)
        print(f"Status: {response.status_code}")
        
        data = response.json()
        print(f"Success: {data.get('success')}")
        print(f"Count: {data.get('count')}")
        
        if data.get('data'):
            print(f"\nFirst prediction:")
            pred = data['data'][0]
            print(json.dumps(pred, indent=2))
        else:
            print(f"Error: {data.get('error')}")
        
    except requests.exceptions.ConnectionError:
        print("ERROR: Cannot connect to server at http://localhost:8000")
        print("Make sure the application is running: python main.py")
    except Exception as e:
        print(f"ERROR: {str(e)}")
    
    print("\n" + "="*70)

if __name__ == '__main__':
    test_api()
