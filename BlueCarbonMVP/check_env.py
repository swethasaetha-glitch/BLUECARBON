#!/usr/bin/env python3
"""
Test  API with proper error handling
"""

import os
from dotenv import load_dotenv
import time

# Fix encoding
import io
import sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

load_dotenv()

api_key = os.environ.get('GEMINI_API_KEY')

print("=" * 80)
print("CHECKING ENVIRONMENT VARIABLES")
print("=" * 80)
print(f"\n.env File Location: {os.path.abspath('.env')}")
print(f"API_API_TYPE: {os.environ.get('AI_API_TYPE')}")
print(f"GEMINI_API_KEY: {'**' + api_key[-20:] if api_key else 'NOT FOUND'}")
print(f"\nKey Details:")
print(f"  Key Starts With: {api_key[:10] if api_key else 'N/A'}")
print(f"  Key Length: {len(api_key) if api_key else 0} characters")
print(f"  Key Format: {'Valid (AIza...)' if api_key and api_key.startswith('AIza') else 'INVALID'}")

if not api_key:
    print("\nERROR: GEMINI_API_KEY not found in .env!")
    print("Solution: Update .env file with your valid Gemini API key")
    sys.exit(1)

print(f"\n" + "=" * 80)
print("TESTING API INITIALIZATION")
print("=" * 80)

try:
    from api_analyzer import APIBasedEcosystemAnalyzer
    
    print("\nInitializing APIBasedEcosystemAnalyzer...")
    analyzer = APIBasedEcosystemAnalyzer(api_type="gemini")
    print("SUCCESS: Analyzer initialized with Gemini API")
    
    print("\n" + "=" * 80)
    print("SYSTEM READY")
    print("=" * 80)
    print("\nThe system is configured and ready to analyze images.")
    print("\nTo use:")
    print("  1. Start the app: python app.py")
    print("  2. Open browser: http://localhost:5000")
    print("  3. Upload an image")
    print("  4. System will use Gemini API for analysis")
    
except Exception as e:
    print(f"\nERROR: {str(e)}")
    if "API key" in str(e):
        print("\nThe API key is invalid or not found.")
        print("Please check your GEMINI_API_KEY in .env file")
    sys.exit(1)
