#!/usr/bin/env python3
"""
Test script to verify Gemini API analysis is working
"""

import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Fix encoding for Windows
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Disable Flask debug mode
os.environ['FLASK_ENV'] = 'production'
os.environ['WERKZEUG_RUN_MAIN'] = 'true'

# Load environment variables
load_dotenv()

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from api_analyzer import APIBasedEcosystemAnalyzer

# Test with a sample image
test_image = "uploads/1 mangrove.jpg"

if not Path(test_image).exists():
    print(f"❌ Test image not found: {test_image}")
    sys.exit(1)

print(f"🔍 Testing Gemini API with image: {test_image}")
print("-" * 70)

try:
    # Initialize analyzer
    api_type = os.environ.get('AI_API_TYPE', 'gemini')
    print(f"Initializing analyzer with: {api_type}")
    
    analyzer = APIBasedEcosystemAnalyzer(api_type=api_type)
    print(f"✅ Analyzer initialized successfully")
    print("-" * 70)
    
    # Analyze the image
    print(f"\n🧠 Analyzing image with Gemini API...")
    result = analyzer.analyze_image(test_image, "test_mangrove.jpg")
    
    print(f"\n✅ Analysis completed!")
    print("-" * 70)
    print(f"\n📊 RESULTS:")
    print(f"  Ecosystem Type:      {result.get('ecosystem_type')}")
    print(f"  Trees Detected:      {result.get('trees_detected')}")
    print(f"  Vegetation Coverage: {result.get('vegetation_coverage')}%")
    print(f"  Estimated CO₂:       {result.get('estimated_co2_kg')} kg")
    print(f"  Carbon Credits:      {result.get('carbon_credits')}")
    print(f"  Confidence Score:    {result.get('confidence_score')}%")
    print(f"  API Used:            {result.get('analysis_details', {}).get('api_used')}")
    
    print("\n" + "-" * 70)
    print(f"\n🎉 API Analysis is working correctly!")
    
except Exception as e:
    print(f"\n❌ Error during analysis: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
