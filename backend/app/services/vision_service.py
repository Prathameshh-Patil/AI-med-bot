"""
Vision service for image analysis using multimodal LLMs.
Provides skin disease detection and medical image analysis.
"""
import base64
import time
from typing import Optional

import httpx
from pydantic import BaseModel

from app.core.config import get_settings
from app.core.logging import logger


class VisionAnalysisResult(BaseModel):
    """Structured vision analysis result."""
    probable_condition: str
    confidence: float
    explanation: str
    disclaimer: str
    response_time_ms: float
    model_used: str


class VisionService:
    """Service for vision-based medical image analysis."""
    
    MEDICAL_VISION_PROMPT = """You are a medical image analysis assistant. Analyze this image for possible skin conditions.

IMPORTANT:
- Provide educational information only
- This is NOT a medical diagnosis
- List probable conditions based on visual characteristics
- Include confidence level
- Always recommend consulting a dermatologist

Analyze the image and provide:
1. Probable skin condition(s)
2. Visual characteristics observed
3. Confidence level (0-1)
4. Educational explanation

Remember: This is for educational purposes only."""

    DISCLAIMER = "⚠️ IMPORTANT: This analysis is for educational purposes only and is NOT a medical diagnosis. Please consult a qualified dermatologist or healthcare professional for proper diagnosis and treatment."

    def __init__(self):
        """Initialize vision service."""
        self.settings = get_settings()
        self.openai_api_key = self.settings.OPENAI_API_KEY if hasattr(self.settings, 'OPENAI_API_KEY') else None
        self.groq_api_key = self.settings.GROQ_API_KEY if hasattr(self.settings, 'GROQ_API_KEY') else None
        self.timeout = self.settings.LLM_TIMEOUT if hasattr(self.settings, 'LLM_TIMEOUT') else 30.0
        
        logger.info("Vision service initialized")
    
    async def analyze_image(
        self,
        image_data: bytes,
        use_openai: bool = True,
    ) -> VisionAnalysisResult:
        """
        Analyze medical image for skin conditions.
        
        Args:
            image_data: Image bytes
            use_openai: Use OpenAI Vision (Groq doesn't support vision yet)
            
        Returns:
            Structured vision analysis result
        """
        start_time = time.time()
        
        try:
            # Encode image to base64
            image_base64 = base64.b64encode(image_data).decode('utf-8')
            
            # Call vision API (OpenAI only for now)
            if self.openai_api_key:
                result = await self._call_openai_vision(image_base64)
            else:
                raise ValueError("No vision API key configured (OpenAI required)")
            
            elapsed = (time.time() - start_time) * 1000
            
            # Parse response
            analysis_text = result["analysis"]
            
            # Extract probable condition (first line or key phrase)
            lines = analysis_text.split('\n')
            probable_condition = "Unknown condition"
            for line in lines:
                if any(keyword in line.lower() for keyword in ['condition', 'appears', 'likely', 'possible']):
                    probable_condition = line.strip()
                    break
            
            # Extract confidence (look for percentage or decimal)
            confidence = 0.7  # Default
            for line in lines:
                if 'confidence' in line.lower():
                    # Try to extract number
                    import re
                    numbers = re.findall(r'0\.\d+|\d+%', line)
                    if numbers:
                        conf_str = numbers[0].replace('%', '')
                        confidence = float(conf_str) if '.' in conf_str else float(conf_str) / 100
                    break
            
            return VisionAnalysisResult(
                probable_condition=probable_condition,
                confidence=round(confidence, 2),
                explanation=analysis_text,
                disclaimer=self.DISCLAIMER,
                response_time_ms=round(elapsed, 2),
                model_used=result["model"],
            )
        except Exception as e:
            logger.error(f"Vision analysis failed: {str(e)}")
            elapsed = (time.time() - start_time) * 1000
            
            # Fallback response
            return VisionAnalysisResult(
                probable_condition="Analysis unavailable",
                confidence=0.0,
                explanation="Unable to analyze image at this time. Please try again or consult a healthcare professional.",
                disclaimer=self.DISCLAIMER,
                response_time_ms=round(elapsed, 2),
                model_used="fallback",
            )
    
    async def _call_openai_vision(self, image_base64: str) -> dict:
        """Call OpenAI Vision API."""
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.openai_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": "gpt-4o-mini",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": self.MEDICAL_VISION_PROMPT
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
            "max_tokens": 1024,
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            
            return {
                "analysis": data["choices"][0]["message"]["content"],
                "model": data["model"],
            }


# Global vision service instance
vision_service = VisionService()


async def get_vision_service() -> VisionService:
    """
    Dependency injection function for vision service.
    
    Returns:
        Vision service instance
    """
    return vision_service
