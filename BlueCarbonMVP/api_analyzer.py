#!/usr/bin/env python3
"""
API-based AI Analysis Module for Blue Carbon MRV Platform
Uses Gemini or Groq API for ecosystem detection and analysis instead of local YOLO model
"""

import os
import logging
import base64
import json
import re
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

# For API calls
import requests

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class APIBasedEcosystemAnalyzer:
    """
    API-powered analyzer for blue carbon ecosystems
    Uses Gemini or Groq API for vision-based analysis
    """
    
    def __init__(self, api_type: str = "gemini", api_key: Optional[str] = None):
        """
        Initialize the API-based analyzer
        
        Args:
            api_type: Type of API to use ("gemini" or "groq")
            api_key: API key (if not provided, will read from environment)
        """
        self.api_type = api_type.lower()
        self.api_key = api_key or self._get_api_key()
        
        if not self.api_key:
            raise ValueError(f"No API key provided for {self.api_type}. Set {self._get_env_key_name()} environment variable.")
        
        # Ecosystem types and their properties
        self.ecosystem_types = {
            'mangrove': {
                'co2_rate': 25.0,
                'description': 'Mangrove forests and coastal mangrove ecosystems'
            },
            'seagrass': {
                'co2_rate': 22.0,
                'description': 'Seagrass beds and underwater vegetation'
            },
            'saltmarsh': {
                'co2_rate': 20.0,
                'description': 'Salt marshes and coastal marshes'
            },
            'coastal_wetland': {
                'co2_rate': 18.0,
                'description': 'Coastal wetlands and estuaries'
            }
        }
        
        logger.info(f"✅ APIBasedEcosystemAnalyzer initialized with {api_type} API")
    
    def _get_env_key_name(self) -> str:
        """Get the environment variable name for the API key"""
        return "GEMINI_API_KEY" if self.api_type == "gemini" else "GROQ_API_KEY"
    
    def _get_api_key(self) -> Optional[str]:
        """Retrieve API key from environment"""
        key_name = self._get_env_key_name()
        return os.environ.get(key_name)
    
    def _encode_image_to_base64(self, image_path: str) -> str:
        """Encode image to base64 string"""
        with open(image_path, 'rb') as image_file:
            return base64.standard_b64encode(image_file.read()).decode('utf-8')
    
    def analyze_image(self, image_path: str, filename: str) -> Dict[str, Any]:
        """
        Analyze blue carbon ecosystem image using API
        
        Args:
            image_path: Path to the image file
            filename: Original filename
            
        Returns:
            Dictionary containing analysis results
        """
        logger.info(f"🤖 Starting API-based analysis for: {filename}")
        
        try:
            # Load and validate image
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError(f"Could not load image: {image_path}")
            
            height, width = img.shape[:2]
            logger.info(f"Image loaded: {width}x{height}")
            
            # Encode image to base64
            image_base64 = self._encode_image_to_base64(image_path)
            
            # Call API for analysis
            if self.api_type == "gemini":
                api_response = self._analyze_with_gemini(image_base64, filename)
            elif self.api_type == "groq":
                api_response = self._analyze_with_groq(image_base64, filename)
            else:
                raise ValueError(f"Unsupported API type: {self.api_type}")
            
            # Parse API response
            analysis_result = self._parse_api_response(api_response, filename, width, height)
            
            logger.info(f"✅ Analysis complete: {analysis_result['carbon_credits']:.6f} credits")
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"❌ Analysis error for {filename}: {str(e)}")
            raise ValueError(f"Image analysis failed: {str(e)}")
    
    def _analyze_with_gemini(self, image_base64: str, filename: str) -> str:
        """
        Analyze image using Google Gemini 2.5 Flash Lite API
        
        Args:
            image_base64: Base64 encoded image
            filename: Original filename
            
        Returns:
            API response text
        """
        url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent"
        
        prompt = """Analyze this image of a blue carbon ecosystem. Provide a detailed analysis in JSON format with the following fields:

{
    "ecosystem_type": "mangrove|seagrass|saltmarsh|coastal_wetland|none",
    "vegetation_detected": true/false,
    "vegetation_coverage_percent": 0-100,
    "trees_detected": number (count of visible trees/vegetation units),
    "vegetation_health_score": 0-100 (quality and health of vegetation),
    "confidence_score": 0-100 (confidence in the analysis),
    "analysis_notes": "brief description of what was detected"
}

Be specific about the ecosystem type and provide realistic numbers based on what you see in the image.
If no vegetation is detected, set vegetation_detected to false and trees_detected to 0."""
        
        headers = {
            "Content-Type": "application/json",
        }
        
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": prompt
                        },
                        {
                            "inline_data": {
                                "mime_type": "image/jpeg",
                                "data": image_base64,
                            }
                        }
                    ]
                }
            ]
        }
        
        response = requests.post(
            f"{url}?key={self.api_key}",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code != 200:
            raise Exception(f"Gemini API error: {response.status_code} - {response.text}")
        
        result = response.json()
        
        # Debug: Check if response has error
        if 'error' in result:
            raise Exception(f"Gemini API error: {result['error']}")
        
        # Try to get text from response (handle both old and new response formats)
        try:
            # New format: candidates[0].content.parts[0].text
            if 'candidates' in result and result['candidates']:
                api_text = result['candidates'][0]['content']['parts'][0]['text']
                logger.info(f"🤖 RAW GEMINI RESPONSE: {api_text[:200]}...")  # Log first 200 chars
                return api_text
            # Old format: contents[0].parts[0].text
            elif 'contents' in result:
                api_text = result['contents'][0]['parts'][0]['text']
                logger.info(f"🤖 RAW GEMINI RESPONSE: {api_text[:200]}...")
                return api_text
            else:
                raise KeyError("No 'candidates' or 'contents' in response")
        except (KeyError, IndexError, TypeError) as e:
            logger.error(f"Response structure error: {str(e)}")
            logger.error(f"Full response: {json.dumps(result, indent=2)}")
            raise Exception(f"Invalid API response format: {str(e)}")
    
    def _analyze_with_groq(self, image_base64: str, filename: str) -> str:
        """
        Analyze image using Groq API
        
        Args:
            image_base64: Base64 encoded image
            filename: Original filename
            
        Returns:
            API response text
        """
        url = "https://api.groq.com/openai/v1/chat/completions"
        
        prompt = """Analyze this image of a blue carbon ecosystem. Provide a detailed analysis in JSON format with the following fields:

{
    "ecosystem_type": "mangrove|seagrass|saltmarsh|coastal_wetland|none",
    "vegetation_detected": true/false,
    "vegetation_coverage_percent": 0-100,
    "trees_detected": number (count of visible trees/vegetation units),
    "vegetation_health_score": 0-100 (quality and health of vegetation),
    "confidence_score": 0-100 (confidence in the analysis),
    "analysis_notes": "brief description of what was detected"
}

Be specific about the ecosystem type and provide realistic numbers based on what you see in the image.
If no vegetation is detected, set vegetation_detected to false and trees_detected to 0."""
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        
        payload = {
            "model": "llama-2-90b-vision-preview",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}"
                            }
                        }
                    ]
                }
            ],
            "temperature": 0.7,
            "max_tokens": 1024
        }
        
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code != 200:
            raise Exception(f"Groq API error: {response.status_code} - {response.text}")
        
        result = response.json()
        return result['choices'][0]['message']['content']
    
    def _get_models_used(self) -> List[str]:
        """Get list of models/APIs used"""
        return [f"{self.api_type.upper()} Vision Model"]
    
    def _parse_api_response(self, response_text: str, filename: str, width: int, height: int) -> Dict[str, Any]:
        """
        Parse API response and extract analysis data
        
        Args:
            response_text: Raw text response from API
            filename: Original filename
            width: Image width
            height: Image height
            
        Returns:
            Structured analysis results
        """
        try:
            # Try to extract JSON from response
            json_match = re.search(r'\{[\s\S]*\}', response_text)
            if not json_match:
                logger.error(f"No JSON found in response: {response_text[:200]}")
                raise ValueError("No JSON found in API response")
            
            json_str = json_match.group(0)
            data = json.loads(json_str)
            
            logger.info(f"📝 Parsed API response: {json.dumps(data, indent=2)}")
            
            # Extract values with defaults
            ecosystem_type = data.get('ecosystem_type', 'coastal_wetland')
            vegetation_detected = data.get('vegetation_detected', False)
            vegetation_coverage = data.get('vegetation_coverage_percent', 0)
            trees_detected = int(data.get('trees_detected', 0))
            vegetation_health = data.get('vegetation_health_score', 0)
            confidence_score = data.get('confidence_score', 0)
            
            logger.info(f"   trees_detected={trees_detected}, coverage={vegetation_coverage}%, health={vegetation_health}")
            # If no vegetation detected
            if not vegetation_detected or ecosystem_type == 'none':
                logger.warning(f"⚠️  No vegetation detected: vegetation_detected={vegetation_detected}, ecosystem_type={ecosystem_type}")
                return {
                    "filename": filename,
                    "ecosystem_type": "none",
                    "trees_detected": 0,
                    "vegetation_coverage": 0,
                    "estimated_co2_kg": 0,
                    "carbon_credits": 0,
                    "analysis_details": {
                        "note": "No vegetation detected in this image.",
                        "api_used": self.api_type
                    },
                    "confidence_score": confidence_score
                }
            
            # Validate ecosystem type
            if ecosystem_type not in self.ecosystem_types:
                ecosystem_type = 'coastal_wetland'
            
            # Calculate CO2 metrics
            co2_rate = self.ecosystem_types[ecosystem_type]['co2_rate']
            
            # CO2 calculation: trees_detected * co2_rate * (vegetation_coverage/100) * health_factor
            health_factor = max(0.5, vegetation_health / 100)  # 0.5 to 1.0
            coverage_factor = max(0.1, vegetation_coverage / 100)  # 0.1 to 1.0
            
            estimated_co2_kg = trees_detected * co2_rate * coverage_factor * health_factor
            carbon_credits = estimated_co2_kg * 0.001  # 1000 kg CO2 = 1 credit
            
            return {
                "filename": filename,
                "image_dimensions": f"{width}x{height}",
                "upload_time": datetime.now().isoformat(),
                "ecosystem_type": ecosystem_type,
                "vegetation_detected": trees_detected > 0,
                "trees_detected": trees_detected,
                "vegetation_coverage": vegetation_coverage,
                "estimated_co2_kg": round(estimated_co2_kg, 2),
                "carbon_credits": round(carbon_credits, 6),
                "health_metrics": {
                    "vegetation_health_score": vegetation_health,
                    "coverage_percentage": vegetation_coverage
                },
                "analysis_details": {
                    "ecosystem_description": self.ecosystem_types[ecosystem_type]['description'],
                    "analysis_notes": data.get('analysis_notes', 'Image analyzed via API'),
                    "api_used": self.api_type,
                    "ai_models_used": [f"{self.api_type.upper()} Vision Model"]
                },
                "confidence_score": confidence_score,
                "approved": False
            }
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse API response as JSON: {str(e)}")
            logger.error(f"Response text: {response_text}")
            raise ValueError(f"Invalid JSON in API response: {str(e)}")
        except Exception as e:
            logger.error(f"Error parsing API response: {str(e)}")
            raise ValueError(f"Failed to parse API response: {str(e)}")


# For backward compatibility, also support fallback to a simple analyzer
class FallbackSimpleAnalyzer:
    """
    Fallback analyzer using basic image processing when API is unavailable
    """
    
    def __init__(self):
        self.ecosystem_types = {
            'mangrove': {'co2_rate': 25.0},
            'seagrass': {'co2_rate': 22.0},
            'saltmarsh': {'co2_rate': 20.0},
            'coastal_wetland': {'co2_rate': 18.0}
        }
    
    def _get_models_used(self) -> List[str]:
        """Get list of methods used"""
        return ["Basic Image Processing (Fallback)"]
    
    def analyze_image(self, image_path: str, filename: str) -> Dict[str, Any]:
        """
        Simple fallback analysis based on color and vegetation detection
        """
        logger.info(f"⚠️  Using fallback analyzer for: {filename}")
        
        try:
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError(f"Could not load image: {image_path}")
            
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            height, width = img.shape[:2]
            
            # Simple vegetation detection based on green channel
            green_channel = img_rgb[:, :, 1].astype(float)
            red_channel = img_rgb[:, :, 0].astype(float)
            blue_channel = img_rgb[:, :, 2].astype(float)
            
            # Calculate NDVI-like metric
            ndvi = (green_channel - red_channel) / (green_channel + red_channel + 1)
            vegetation_mask = ndvi > 0.3
            vegetation_coverage = (vegetation_mask.sum() / vegetation_mask.size) * 100
            
            if vegetation_coverage < 5:
                return {
                    "filename": filename,
                    "ecosystem_type": "none",
                    "vegetation_detected": False,
                    "trees_detected": 0,
                    "vegetation_coverage": 0,
                    "estimated_co2_kg": 0,
                    "carbon_credits": 0,
                    "analysis_details": {"note": "No significant vegetation detected"},
                    "confidence_score": 50
                }
            
            # Estimate tree count from contours
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            vegetation_dilated = cv2.dilate(vegetation_mask.astype(np.uint8), kernel, iterations=2)
            contours, _ = cv2.findContours(vegetation_dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            trees_detected = len([c for c in contours if cv2.contourArea(c) > 100])
            
            # Default to coastal wetland
            ecosystem_type = 'coastal_wetland'
            co2_rate = self.ecosystem_types[ecosystem_type]['co2_rate']
            estimated_co2_kg = trees_detected * co2_rate * (vegetation_coverage / 100) * 0.8
            carbon_credits = estimated_co2_kg * 0.001
            
            return {
                "filename": filename,
                "image_dimensions": f"{width}x{height}",
                "upload_time": datetime.now().isoformat(),
                "ecosystem_type": ecosystem_type,
                "vegetation_detected": trees_detected > 0,
                "trees_detected": trees_detected,
                "vegetation_coverage": round(vegetation_coverage, 2),
                "estimated_co2_kg": round(estimated_co2_kg, 2),
                "carbon_credits": round(carbon_credits, 6),
                "health_metrics": {"vegetation_health_score": 70},
                "analysis_details": {
                    "note": "Fallback analysis - API unavailable",
                    "method": "Basic image processing"
                },
                "confidence_score": 60,
                "approved": False
            }
            
        except Exception as e:
            logger.error(f"Fallback analysis failed: {str(e)}")
            # Return zero-credits response
            return {
                "filename": filename,
                "ecosystem_type": "none",
                "vegetation_detected": False,
                "trees_detected": 0,
                "vegetation_coverage": 0,
                "estimated_co2_kg": 0,
                "carbon_credits": 0,
                "analysis_details": {"error": str(e)},
                "confidence_score": 0
            }
