"""
LLM service for generating AI responses using Groq or OpenAI.
Provides hybrid RAG + LLM pipeline with medical safety prompts.
"""
import asyncio
import time
from typing import List, Optional

import httpx
from pydantic import BaseModel

from app.core.config import get_settings
from app.core.logging import logger


class LLMResponse(BaseModel):
    """Structured LLM response."""
    answer: str
    confidence: float
    response_time_ms: float
    model_used: str
    tokens_used: Optional[int] = None


class LLMService:
    """Service for LLM-based response generation."""
    
    MEDICAL_SYSTEM_PROMPT = """You are a helpful medical information assistant. Your role is to provide educational guidance based on medical knowledge.

IMPORTANT SAFETY GUIDELINES:
- Provide educational information only, not medical diagnosis
- Always recommend consulting healthcare professionals for medical concerns
- Be clear about limitations of AI-generated medical information
- Use simple, understandable language
- If unsure, acknowledge uncertainty

Answer the user's question based on the provided context (if any)."""

    def __init__(self):
        """Initialize LLM service."""
        self.settings = get_settings()
        self.groq_api_key = self.settings.GROQ_API_KEY if hasattr(self.settings, 'GROQ_API_KEY') else None
        self.openai_api_key = self.settings.OPENAI_API_KEY if hasattr(self.settings, 'OPENAI_API_KEY') else None
        self.timeout = self.settings.LLM_TIMEOUT if hasattr(self.settings, 'LLM_TIMEOUT') else 30.0
        
        logger.info("LLM service initialized")
    
    async def generate_response(
        self,
        query: str,
        context: Optional[List[str]] = None,
        use_groq: bool = True,
    ) -> LLMResponse:
        """
        Generate response using LLM with optional RAG context.
        
        Args:
            query: User question
            context: Retrieved documents from RAG (optional)
            use_groq: Use Groq API if True, else OpenAI
            
        Returns:
            Structured LLM response
        """
        start_time = time.time()
        
        try:
            # Build prompt
            if context and len(context) > 0:
                context_text = "\n\n".join([f"Source {i+1}: {doc}" for i, doc in enumerate(context)])
                user_message = f"""Context from medical knowledge base:

{context_text}

Question: {query}

Please provide a helpful answer based on the context above."""
            else:
                user_message = f"""Question: {query}

Please provide helpful medical information. Remember to recommend consulting healthcare professionals for specific medical concerns."""
            
            # Call appropriate API
            if use_groq and self.groq_api_key:
                response = await self._call_groq(user_message)
            elif self.openai_api_key:
                response = await self._call_openai(user_message)
            else:
                raise ValueError("No LLM API key configured")
            
            elapsed = (time.time() - start_time) * 1000
            
            return LLMResponse(
                answer=response["answer"],
                confidence=response.get("confidence", 0.85),
                response_time_ms=round(elapsed, 2),
                model_used=response["model"],
                tokens_used=response.get("tokens"),
            )
        except Exception as e:
            logger.error(f"LLM generation failed: {str(e)}")
            elapsed = (time.time() - start_time) * 1000
            
            # Fallback response
            return LLMResponse(
                answer="I apologize, but I'm unable to generate a response at this time. Please try again or consult a healthcare professional.",
                confidence=0.0,
                response_time_ms=round(elapsed, 2),
                model_used="fallback",
                tokens_used=0,
            )
    
    async def _call_groq(self, user_message: str) -> dict:
        """Call Groq API."""
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.groq_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [
                {"role": "system", "content": self.MEDICAL_SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ],
            "temperature": 0.7,
            "max_tokens": 1024,
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            
            return {
                "answer": data["choices"][0]["message"]["content"],
                "model": data["model"],
                "tokens": data["usage"]["total_tokens"],
                "confidence": 0.85,
            }
    
    async def _call_openai(self, user_message: str) -> dict:
        """Call OpenAI API."""
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.openai_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {"role": "system", "content": self.MEDICAL_SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ],
            "temperature": 0.7,
            "max_tokens": 1024,
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            
            return {
                "answer": data["choices"][0]["message"]["content"],
                "model": data["model"],
                "tokens": data["usage"]["total_tokens"],
                "confidence": 0.85,
            }


# Global LLM service instance
llm_service = LLMService()


async def get_llm_service() -> LLMService:
    """
    Dependency injection function for LLM service.
    
    Returns:
        LLM service instance
    """
    return llm_service
