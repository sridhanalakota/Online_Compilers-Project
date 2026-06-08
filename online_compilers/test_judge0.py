#!/usr/bin/env python
"""
Judge0 API Test Script
Tests your Judge0 RapidAPI credentials before running Django

Usage:
    python test_judge0.py YOUR_API_KEY
    
Example:
    python test_judge0.py abc123xyz789abc123xyz789abc123
"""

import sys
import json
import requests
from pathlib import Path

def test_judge0_api(api_key):
    """Test Judge0 API with provided credentials"""
    
    if not api_key or len(api_key) < 10:
        print("\n❌ Invalid API key. Must be at least 10 characters.")
        return False
    
    host = "judge0-ce.p.rapidapi.com"
    url = "https://judge0-ce.p.rapidapi.com/submissions?base64_encoded=false&wait=true"
    
    headers = {
        "content-type": "application/json",
        "x-rapidapi-key": api_key,
        "x-rapidapi-host": host,
    }
    
    payload = {
        "language_id": 71,  # Python
        "source_code": 'print("Hello from Judge0!")',
    }
    
    print("\n" + "="*50)
    print("📋 Judge0 API Test")
    print("="*50)
    print(f"🔑 API Key: {api_key[:10]}... (hidden)")
    print(f"🖥️  Host: {host}")
    print(f"📝 Code: {payload['source_code']}")
    print(f"🌐 Language: Python (ID: 71)")
    print("\n⏳ Sending request...")
    
    try:
        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=30
        )
        
        print(f"\n📊 Response Status: {response.status_code}\n")
        
        # Check status codes
        if response.status_code == 403:
            print("❌ 403 Forbidden - Authentication Failed!")
            print("   ⚠️  Your API key is invalid or subscription is inactive")
            print("   💡 Check: https://rapidapi.com/judge0-official/api/judge0-ce")
            return False
        
        elif response.status_code == 401:
            print("❌ 401 Unauthorized!")
            print("   ⚠️  Credentials not accepted")
            return False
        
        elif response.status_code >= 400:
            print(f"❌ HTTP Error {response.status_code}")
            print(f"   Response: {response.text}")
            return False
        
        elif response.status_code == 200:
            data = response.json()
            
            print("✅ SUCCESS! API is working!\n")
            print("📤 Response:")
            print(json.dumps(data, indent=2))
            
            if data.get('stdout'):
                print(f"\n🎉 Output: {data['stdout'].strip()}")
            
            status_desc = data.get('status', {}).get('description', 'Unknown')
            print(f"📌 Status: {status_desc}")
            
            return True
        
    except requests.exceptions.Timeout:
        print("❌ Request Timeout")
        print("   ⚠️  Judge0 server is not responding")
        print("   💡 Try again in a moment")
        return False
    
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error")
        print("   ⚠️  Cannot reach Judge0 server")
        print("   💡 Check your internet connection")
        return False
    
    except requests.exceptions.HTTPError as e:
        print(f"❌ HTTP Error: {e}")
        return False
    
    except requests.exceptions.RequestException as e:
        print(f"❌ Request Failed: {e}")
        return False
    
    except json.JSONDecodeError:
        print("❌ Invalid JSON response from server")
        print(f"   Response: {response.text}")
        return False
    
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        return False


def main():
    """Main entry point"""
    
    if len(sys.argv) < 2:
        print("\n" + "="*50)
        print("Judge0 API Test Script")
        print("="*50)
        print("\n📚 Usage:")
        print("   python test_judge0.py YOUR_API_KEY\n")
        print("📍 Steps to get API key:")
        print("   1. Go to: https://rapidapi.com/judge0-official/api/judge0-ce")
        print("   2. Click 'Subscribe' (free tier available)")
        print("   3. Copy your API Key")
        print("   4. Run this script\n")
        print("💡 Example:")
        print("   python test_judge0.py abc123xyz789abc123xyz789abc\n")
        print("ℹ️  After testing, update your .env file:")
        print("   JUDGE0_API_KEY=your-api-key-here\n")
        return 1
    
    api_key = sys.argv[1].strip()
    
    # Check if requests is installed
    try:
        import requests
    except ImportError:
        print("\n❌ Missing 'requests' module")
        print("   Install with: pip install requests\n")
        return 1
    
    success = test_judge0_api(api_key)
    
    print("\n" + "="*50)
    if success:
        print("✅ Your API key works! Update .env and try Django.")
    else:
        print("❌ API test failed. Check JUDGE0_API_SETUP.md")
    print("="*50 + "\n")
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
