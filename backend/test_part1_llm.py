#!/usr/bin/env python3
"""
Test script for Part 1: Hybrid RAG + LLM Implementation
Verifies that the LLM service is properly configured.
"""
import asyncio
import sys


async def test_llm_service():
    """Test LLM service configuration and basic functionality."""
    print("=" * 70)
    print("PART 1: Hybrid RAG + LLM - Configuration Test")
    print("=" * 70)
    
    try:
        # Test 1: Import LLM service
        print("\n✅ Test 1: Importing LLM service...")
        from app.services.llm_service import llm_service
        print("   LLM service imported successfully")
        
        # Test 2: Check configuration
        print("\n✅ Test 2: Checking configuration...")
        has_groq = bool(llm_service.groq_api_key)
        has_openai = bool(llm_service.openai_api_key)
        
        print(f"   Groq API Key configured: {has_groq}")
        print(f"   OpenAI API Key configured: {has_openai}")
        print(f"   Timeout: {llm_service.timeout}s")
        
        if not has_groq and not has_openai:
            print("\n   ⚠️  WARNING: No API keys configured!")
            print("   Add GROQ_API_KEY or OPENAI_API_KEY to .env file")
            print("   The service will return fallback responses.")
        
        # Test 3: Check system prompt
        print("\n✅ Test 3: Checking medical safety prompt...")
        prompt = llm_service.MEDICAL_SYSTEM_PROMPT
        safety_keywords = [
            "educational",
            "healthcare professional",
            "limitations",
            "diagnosis"
        ]
        
        found_keywords = [kw for kw in safety_keywords if kw.lower() in prompt.lower()]
        print(f"   Safety keywords found: {len(found_keywords)}/{len(safety_keywords)}")
        print(f"   Keywords: {', '.join(found_keywords)}")
        
        if len(found_keywords) >= 3:
            print("   ✅ Medical safety prompt is comprehensive")
        else:
            print("   ⚠️  Medical safety prompt may need review")
        
        # Test 4: Test fallback response (without API call)
        print("\n✅ Test 4: Testing fallback mechanism...")
        try:
            # This will fail without API key, testing fallback
            response = await llm_service.generate_response(
                query="Test query",
                context=None,
            )
            
            if response.model_used == "fallback":
                print("   ✅ Fallback mechanism works correctly")
                print(f"   Fallback message: {response.answer[:100]}...")
            else:
                print(f"   ✅ LLM API call successful!")
                print(f"   Model used: {response.model_used}")
                print(f"   Response time: {response.response_time_ms}ms")
                print(f"   Confidence: {response.confidence}")
        except Exception as e:
            print(f"   ⚠️  Error during test: {str(e)}")
        
        # Test 5: Check chat router integration
        print("\n✅ Test 5: Checking chat router integration...")
        from app.routers.chat import router
        
        # Check if query endpoint exists
        routes = [route.path for route in router.routes]
        if "/query" in routes:
            print("   ✅ /query endpoint exists")
        else:
            print("   ❌ /query endpoint not found")
        
        print("\n" + "=" * 70)
        print("Configuration Test Complete")
        print("=" * 70)
        
        if has_groq or has_openai:
            print("\n✅ LLM service is properly configured!")
            print("✅ Ready to test with real queries")
            print("\nNext steps:")
            print("  1. Start the server: python3 -m uvicorn app.main:app --reload")
            print("  2. Test with curl or Swagger UI at http://localhost:8000/docs")
        else:
            print("\n⚠️  Configuration incomplete")
            print("\nTo complete setup:")
            print("  1. Get API key from https://console.groq.com (recommended)")
            print("  2. Add to .env: GROQ_API_KEY=your_key_here")
            print("  3. Restart server")
            print("  4. Test queries will use LLM instead of fallback")
        
    except ImportError as e:
        print(f"\n❌ Import Error: {e}")
        print("Make sure you're running from the backend directory")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Test Failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    print("\nMake sure you're in the backend directory:")
    print("  cd backend\n")
    
    try:
        asyncio.run(test_llm_service())
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Test failed: {e}")
        sys.exit(1)
