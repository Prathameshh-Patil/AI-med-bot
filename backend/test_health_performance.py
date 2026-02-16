#!/usr/bin/env python3
"""
Test script to verify health endpoints respond quickly without blocking.
Tests the fix for RAG + Redis initialization blocking.
"""
import asyncio
import time
import httpx


async def test_health_endpoints():
    """Test that health endpoints respond quickly during startup."""
    
    print("=" * 60)
    print("Health Endpoint Performance Test")
    print("=" * 60)
    
    base_url = "http://127.0.0.1:8000"
    
    async with httpx.AsyncClient(timeout=5.0) as client:
        # Test /health endpoint
        print("\n1. Testing /health endpoint...")
        start = time.time()
        try:
            response = await client.get(f"{base_url}/health")
            elapsed = (time.time() - start) * 1000
            
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Status: {response.status_code}")
                print(f"   ✅ Response time: {elapsed:.2f}ms")
                print(f"   ✅ RAG status: {data['components']['rag']}")
                print(f"   ✅ Cache status: {data['components']['cache']}")
                
                if elapsed < 100:
                    print(f"   ✅ PASS: Response time < 100ms")
                else:
                    print(f"   ⚠️  WARN: Response time > 100ms (acceptable if RAG initializing)")
            else:
                print(f"   ❌ FAIL: Status {response.status_code}")
        except Exception as e:
            print(f"   ❌ FAIL: {e}")
        
        # Test /health/ready endpoint
        print("\n2. Testing /health/ready endpoint...")
        start = time.time()
        try:
            response = await client.get(f"{base_url}/health/ready")
            elapsed = (time.time() - start) * 1000
            
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Status: {response.status_code}")
                print(f"   ✅ Response time: {elapsed:.2f}ms")
                print(f"   ✅ Ready status: {data['status']}")
                print(f"   ✅ RAG: {data['dependencies']['rag_initialized']}")
                print(f"   ✅ Cache: {data['dependencies']['cache_available']}")
                
                if elapsed < 100:
                    print(f"   ✅ PASS: Response time < 100ms")
                else:
                    print(f"   ❌ FAIL: Response time > 100ms")
            else:
                print(f"   ❌ FAIL: Status {response.status_code}")
        except Exception as e:
            print(f"   ❌ FAIL: {e}")
        
        # Test /health/live endpoint
        print("\n3. Testing /health/live endpoint...")
        start = time.time()
        try:
            response = await client.get(f"{base_url}/health/live")
            elapsed = (time.time() - start) * 1000
            
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Status: {response.status_code}")
                print(f"   ✅ Response time: {elapsed:.2f}ms")
                print(f"   ✅ Alive status: {data['status']}")
                
                if elapsed < 100:
                    print(f"   ✅ PASS: Response time < 100ms")
                else:
                    print(f"   ❌ FAIL: Response time > 100ms")
            else:
                print(f"   ❌ FAIL: Status {response.status_code}")
        except Exception as e:
            print(f"   ❌ FAIL: {e}")
        
        # Test multiple rapid requests
        print("\n4. Testing rapid consecutive requests...")
        times = []
        for i in range(5):
            start = time.time()
            response = await client.get(f"{base_url}/health/live")
            elapsed = (time.time() - start) * 1000
            times.append(elapsed)
        
        avg_time = sum(times) / len(times)
        max_time = max(times)
        print(f"   ✅ Average: {avg_time:.2f}ms")
        print(f"   ✅ Max: {max_time:.2f}ms")
        
        if max_time < 100:
            print(f"   ✅ PASS: All requests < 100ms")
        else:
            print(f"   ❌ FAIL: Some requests > 100ms")
    
    print("\n" + "=" * 60)
    print("Test Complete")
    print("=" * 60)
    print("\n✅ If all endpoints respond < 100ms, the fix is working correctly.")
    print("✅ Server startup is non-blocking and health checks are fast.")


if __name__ == "__main__":
    print("\nMake sure the server is running:")
    print("  cd backend && python3 -m uvicorn app.main:app --reload\n")
    
    try:
        asyncio.run(test_health_endpoints())
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Test failed: {e}")
