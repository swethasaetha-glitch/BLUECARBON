#!/usr/bin/env python3
"""
Test file upload and API response
"""

import requests
import json
import sys
import io

# Fix encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Test image
image_path = "uploads/1 mangrove.jpg"
wallet = "0x1234567890123456789012345678901234567890"

print("=" * 80)
print("TESTING /analyze ENDPOINT")
print("=" * 80)

try:
    with open(image_path, 'rb') as f:
        files = {'file': f}
        data = {'wallet': wallet}
        
        print(f"\nUploading: {image_path}")
        print(f"Wallet: {wallet}")
        print("\nPosting to http://localhost:5000/analyze...")
        
        response = requests.post(
            'http://localhost:5000/analyze',
            files=files,
            data=data,
            timeout=30
        )
        
        print(f"\nStatus Code: {response.status_code}")
        print(f"Content-Type: {response.headers.get('content-type')}")
        
        result = response.json()
        print("\n✅ RESPONSE:")
        print(json.dumps(result, indent=2))
        
        # Check key fields
        print("\n📊 KEY FIELDS:")
        print(f"  vegetation_detected: {result.get('vegetation_detected')}")
        print(f"  trees_detected: {result.get('trees_detected')}")
        print(f"  estimated_co2_kg: {result.get('estimated_co2_kg')}")
        print(f"  carbon_credits: {result.get('carbon_credits')}")
        
except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
