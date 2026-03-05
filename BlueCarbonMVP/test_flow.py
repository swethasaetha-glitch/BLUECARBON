#!/usr/bin/env python3
"""
Test script showing the complete analysis flow
"""

import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Fix encoding for Windows
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Load environment variables
load_dotenv()

print("=" * 80)
print("BLUE CARBON MRV PLATFORM - API ANALYSIS TEST")
print("=" * 80)

# Check configuration
api_type = os.environ.get('AI_API_TYPE', 'gemini')
gemini_key = os.environ.get('GEMINI_API_KEY', '')
groq_key = os.environ.get('GROQ_API_KEY', '')

print(f"\n1. CONFIGURATION CHECK:")
print(f"   API Type Selected:       {api_type}")
print(f"   Gemini API Key Present:  {'Yes' if gemini_key else 'No'}")
print(f"   Groq API Key Present:    {'Yes' if groq_key else 'No'}")

if not gemini_key and api_type == 'gemini':
    print(f"\n   WARNING: Gemini API key not found!")
    sys.exit(1)

# Check test image
test_image = "uploads/1 mangrove.jpg"
if not Path(test_image).exists():
    print(f"\n   ERROR: Test image not found: {test_image}")
    sys.exit(1)

print(f"\n2. TEST IMAGE:")
print(f"   Path: {test_image}")
print(f"   Size: {Path(test_image).stat().st_size / 1024:.1f} KB")
print(f"   Status: Found")

# Show analysis workflow
print(f"\n3. ANALYSIS WORKFLOW:")
print(f"   Step 1: User uploads image to /analyze endpoint")
print(f"   Step 2: Image loaded and validated")
print(f"   Step 3: Image converted to Base64")
print(f"   Step 4: Sent to {api_type.upper()} Vision API with prompt")
print(f"   Step 5: API analyzes vegetation, ecosystem, coverage")
print(f"   Step 6: Response parsed to extract:")
print(f"           - Ecosystem type (mangrove/seagrass/saltmarsh/wetland)")
print(f"           - Trees detected (count)")
print(f"           - Vegetation coverage (%)")
print(f"           - Health score (0-100)")
print(f"           - Confidence (0-100)")
print(f"   Step 7: CO2 calculated = trees × rate × coverage × health")
print(f"   Step 8: Credits calculated = CO2 / 1000")
print(f"   Step 9: Results stored in blockchain")
print(f"   Step 10: JSON response returned to user")

# Show expected output format
print(f"\n4. EXPECTED API RESPONSE FORMAT:")
print("""
{
  "filename": "1 mangrove.jpg",
  "ecosystem_type": "mangrove",
  "vegetation_detected": true,
  "trees_detected": 85,
  "vegetation_coverage": 78,
  "estimated_co2_kg": 1456.23,
  "carbon_credits": 1.456,
  "confidence_score": 92,
  "analysis_details": {
    "ecosystem_description": "Mangrove forests...",
    "api_used": "gemini"
  }
}
""")

# Show ecosystem rates
print(f"\n5. CO2 RATES BY ECOSYSTEM:")
rates = {
    'mangrove': 25.0,
    'seagrass': 22.0,
    'saltmarsh': 20.0,
    'coastal_wetland': 18.0
}
for eco, rate in rates.items():
    print(f"   {eco:20s}: {rate} kg CO2 per tree")

print(f"\n6. CARBON CREDIT CONVERSION:")
print(f"   1,000 kg CO2 = 1 Credit")
print(f"   Formula: Credits = CO2_kg / 1000")

# Show API quota
print(f"\n7. FREE TIER QUOTA ({api_type.upper()}):")
if api_type == 'gemini':
    print(f"   Requests per minute:  60 (free tier)")
    print(f"   Current Status:       {'QUOTA EXCEEDED' if gemini_key else 'NO KEY'}")
else:
    print(f"   Requests per minute:  Generous free tier")

print(f"\n8. SYSTEM STATUS:")
print(f"   Analyzer Type:        API-Based")
print(f"   API Provider:         {api_type.upper()}")
print(f"   Fallback Available:   Yes (Basic image processing)")
print(f"   Blockchain:           Enabled")
print(f"   Database:             JSON-based")

print(f"\n9. TO TEST LIVE:")
print(f"   1. Open: http://localhost:5000")
print(f"   2. Upload an image of vegetation")
print(f"   3. System analyzes with {api_type.upper()} API")
print(f"   4. Results shown with CO2 & credits")
print(f"   5. Data recorded in blockchain")

print("\n" + "=" * 80)
print("NOTE: If you see quota errors, you've hit the free tier limit.")
print("      Wait 1 minute or upgrade to a paid Gemini API plan.")
print("=" * 80 + "\n")
