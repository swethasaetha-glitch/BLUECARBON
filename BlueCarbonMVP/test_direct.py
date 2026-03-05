#!/usr/bin/env python3
"""
Direct test of API analysis without Flask
"""

import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Fix encoding
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

load_dotenv()

from api_analyzer import APIBasedEcosystemAnalyzer

# Test image
test_image = "uploads/1 mangrove.jpg"

print("=" * 80)
print("TESTING GEMINI API ANALYSIS")
print("=" * 80)

try:
    # Initialize
    analyzer = APIBasedEcosystemAnalyzer(api_type="gemini")
    print("✓ Analyzer initialized")
    
    # Analyze
    print(f"\nAnalyzing: {test_image}")
    result = analyzer.analyze_image(test_image, "test.jpg")
    
    print("\n✓ Analysis successful!")
    print("\nRESULTS:")
    print(f"  Ecosystem: {result.get('ecosystem_type')}")
    print(f"  Vegetation Detected: {result.get('vegetation_detected')}")
    print(f"  Trees: {result.get('trees_detected')}")
    print(f"  Coverage: {result.get('vegetation_coverage')}%")
    print(f"  CO2: {result.get('estimated_co2_kg')} kg")
    print(f"  Credits: {result.get('carbon_credits')}")
    print(f"  Confidence: {result.get('confidence_score')}%")
    
except Exception as e:
    print(f"\n✗ ERROR: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 80)
