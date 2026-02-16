#!/usr/bin/env python3
"""
Test script for Parts 2 & 3: Vision + Voice Implementation
Verifies that vision and speech services are properly configured.
"""
import asyncio
import sys


async def test_multimodal_services():
    """Test vision and speech services configuration."""
    print("=" * 70)
    print("PARTS 2 & 3: Vision + Voice - Configuration Test")
    print("=" * 70)
    
    try:
        # Test 1: Import services
        print("\n✅ Test 1: Importing multimodal services...")
        from app.services.vision_service import vision_service
        from app.services.speech_service import speech_service
        print("   Vision service imported successfully")
        print("   Speech service imported successfully")
        
        # Test 2: Check vision configuration
        print("\n✅ Test 2: Checking vision service configuration...")
        has_openai = bool(vision_service.openai_api_key)
        print(f"   OpenAI API Key (required for vision): {has_openai}")
        print(f"   Timeout: {vision_service.timeout}s")
        
        if not has_openai:
            print("   ⚠️  WARNING: OpenAI API key required for vision!")
            print("   Vision analysis will return fallback responses.")
        else:
            print("   ✅ Vision service is ready")
        
        # Test 3: Check speech configuration
        print("\n✅ Test 3: Checking speech service configuration...")
        has_groq = bool(speech_service.groq_api_key)
        has_openai_speech = bool(speech_service.openai_api_key)
        print(f"   Groq API Key (Whisper): {has_groq}")
        print(f"   OpenAI API Key (Whisper): {has_openai_speech}")
        print(f"   Timeout: {speech_service.timeout}s")
        
        if not has_groq and not has_openai_speech:
            print("   ⚠️  WARNING: No API keys for speech-to-text!")
            print("   Transcription will return fallback responses.")
        else:
            print("   ✅ Speech service is ready")
        
        # Test 4: Check vision prompt
        print("\n✅ Test 4: Checking medical vision prompt...")
        prompt = vision_service.MEDICAL_VISION_PROMPT
        safety_keywords = ["educational", "diagnosis", "dermatologist", "confidence"]
        found = [kw for kw in safety_keywords if kw.lower() in prompt.lower()]
        print(f"   Safety keywords found: {len(found)}/{len(safety_keywords)}")
        print(f"   Keywords: {', '.join(found)}")
        
        if len(found) >= 3:
            print("   ✅ Medical vision prompt is comprehensive")
        
        # Test 5: Check disclaimer
        print("\n✅ Test 5: Checking medical disclaimer...")
        disclaimer = vision_service.DISCLAIMER
        if "educational" in disclaimer.lower() and "not a medical diagnosis" in disclaimer.lower():
            print("   ✅ Disclaimer is comprehensive")
            print(f"   Preview: {disclaimer[:100]}...")
        
        # Test 6: Check routers
        print("\n✅ Test 6: Checking router integration...")
        from app.routers.vision import router as vision_router
        from app.routers.voice import router as voice_router
        
        vision_routes = [route.path for route in vision_router.routes]
        voice_routes = [route.path for route in voice_router.routes]
        
        print(f"   Vision routes: {vision_routes}")
        print(f"   Voice routes: {voice_routes}")
        
        if "/analyze" in vision_routes:
            print("   ✅ Vision /analyze endpoint exists")
        if "/transcribe" in voice_routes and "/input" in voice_routes:
            print("   ✅ Voice endpoints exist")
        
        # Test 7: Check database model
        print("\n✅ Test 7: Checking database model...")
        from app.models.image_analysis import ImageAnalysis
        
        required_fields = ['user_id', 'probable_condition', 'confidence', 'explanation']
        model_fields = [col.name for col in ImageAnalysis.__table__.columns]
        
        has_all = all(field in model_fields for field in required_fields)
        print(f"   Required fields present: {has_all}")
        print(f"   Model fields: {', '.join(model_fields)}")
        
        if has_all:
            print("   ✅ Database model is complete")
        
        print("\n" + "=" * 70)
        print("Configuration Test Complete")
        print("=" * 70)
        
        # Summary
        all_ready = has_openai and (has_groq or has_openai_speech)
        
        if all_ready:
            print("\n✅ All multimodal services are properly configured!")
            print("✅ Ready to test with real data")
            print("\nNext steps:")
            print("  1. Start server: python3 -m uvicorn app.main:app --reload")
            print("  2. Test vision: POST /api/v1/vision/analyze")
            print("  3. Test voice: POST /api/v1/voice/input")
            print("  4. Check Swagger UI: http://localhost:8000/docs")
        else:
            print("\n⚠️  Configuration incomplete")
            print("\nTo complete setup:")
            if not has_openai:
                print("  1. Add OPENAI_API_KEY to .env (required for vision)")
            if not has_groq and not has_openai_speech:
                print("  2. Add GROQ_API_KEY or OPENAI_API_KEY to .env (for speech)")
            print("  3. Restart server")
            print("  4. Test endpoints")
        
        print("\n📊 Feature Summary:")
        print("  ✅ Part 1: Hybrid RAG + LLM")
        print(f"  {'✅' if has_openai else '⚠️ '} Part 2: Vision/Image Analysis")
        print(f"  {'✅' if (has_groq or has_openai_speech) else '⚠️ '} Part 3: Voice/Speech-to-Text")
        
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
        asyncio.run(test_multimodal_services())
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Test failed: {e}")
        sys.exit(1)
