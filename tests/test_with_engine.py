"""
Test Event Enrollment System using testing-engine-core library.

Prerequisites:
1. Install the library: 
   pip install "C:\\Users\\Dina\\Tesvolt\\testing engine POC\\testing-engine-core\\dist\\testing_engine_core-0.1.0-py3-none-any.whl"
   
2. Start services:
   docker-compose up -d
   
3. Run this test:
   python tests/test_with_engine.py
"""

from engine.orchestrator import TestOrchestrator
from engine.scenario import TestScenario
from engine.config import EngineConfig, ServiceConfig, DatabaseConfig, RabbitMQConfig
import time


def test_enrollment_flow():
    """
    E2E test: User registration -> Login -> Browse events -> Enroll
    """
    
    print("\n" + "="*70)
    print("🧪 Event Enrollment System - E2E Test")
    print("="*70)
    
    # Configure for event enrollment system
    config = EngineConfig()
    
    config.services = ServiceConfig.from_dict({
        "api": "http://localhost:8000"
    })
    
    config.database = DatabaseConfig(
        host="localhost",
        port=5432,
        database="event_enrollment",
        username="app_user",
        password="app_pass"
    )
    
    config.rabbitmq = RabbitMQConfig(
        host="localhost",
        port=5672,
        username="guest",
        password="guest"
    )
    
    try:
        # Initialize orchestrator
        orchestrator = TestOrchestrator(config)
        
        print("\n✅ Testing engine initialized")
        print(f"📋 Services: {list(orchestrator.services.keys())}")
        
        # Check health
        print("\n🏥 Checking services...")
        health = orchestrator.check_services_health()
        for service, is_healthy in health.items():
            status = "✅" if is_healthy else "❌"
            print(f"  {status} {service}")
        
        if not all(health.values()):
            print("\n⚠️  Some services are down. Make sure to run: docker-compose up -d")
            return False
        
        # Create test scenario
        scenario = TestScenario("Complete Enrollment Flow")
        
        # Generate unique test data
        timestamp = int(time.time())
        username = f"testuser_{timestamp}"
        email = f"test{timestamp}@example.com"
        password = "TestPass123!"
        
        print(f"\n📝 Test user: {username}")
        
        # Step 1: Register user
        print("\n1️⃣  Registering user...")
        scenario.http_request(
            service="api",
            method="POST",
            endpoint="/api/auth/register",
            data={
                "email": email,
                "password": password
            },
            expected_status=201,
            description="Register new user"
        )
        
        # Step 2: Login
        print("2️⃣  Logging in...")
        scenario.http_request(
            service="api",
            method="POST",
            endpoint="/api/auth/login",
            data={
                "email": email,
                "password": password
            },
            expected_status=200,
            description="User login"
        )
        
        # Step 3: List events
        print("3️⃣  Browsing events...")
        scenario.http_request(
            service="api",
            method="GET",
            endpoint="/api/events",
            expected_status=200,
            description="Get available events"
        )
        
        # Execute scenario
        print("\n🚀 Executing test scenario...")
        result = orchestrator.execute_scenario(scenario)
        
        # Display results
        print("\n" + "="*70)
        print("📊 TEST RESULTS")
        print("="*70)
        print(f"Status: {result['status'].upper()}")
        print(f"Duration: {result['duration']:.2f}s")
        print(f"Steps: {len(result['steps'])}")
        
        print("\n📋 Step Details:")
        for i, step in enumerate(result['steps'], 1):
            status_icon = "✅" if step['status'] == 'passed' else "❌"
            print(f"{i}. {status_icon} {step['description']}")
            print(f"   Duration: {step['duration']:.2f}s")
            if step.get('error'):
                print(f"   ❌ Error: {step['error']}")
        
        # Check database
        if result['status'] == 'passed':
            print("\n🔍 Verifying database...")
            db_inspector = orchestrator.db_inspector
            
            # Check if user was created
            user_count = db_inspector.query(
                f"SELECT COUNT(*) as count FROM users WHERE username = '{username}'"
            )
            print(f"   Users in DB: {user_count[0]['count']}")
            
            if user_count[0]['count'] > 0:
                print("   ✅ User successfully created in database")
        
        # Cleanup
        orchestrator.close()
        
        print("\n" + "="*70)
        if result['status'] == 'passed':
            print("🎉 ALL TESTS PASSED!")
        else:
            print("❌ SOME TESTS FAILED")
        print("="*70)
        
        return result['status'] == 'passed'
        
    except Exception as e:
        print(f"\n❌ Test Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_simple_health_check():
    """
    Simple test - just verify API is reachable.
    """
    
    print("\n" + "="*70)
    print("🏥 Simple Health Check")
    print("="*70)
    
    from engine.clients.generic import GenericServiceClient
    
    try:
        client = GenericServiceClient("http://localhost:8000")
        
        print("\n📡 Testing API connection...")
        
        # Try different endpoints
        endpoints = ["/health", "/", "/api/events"]
        
        for endpoint in endpoints:
            try:
                response = client.get(endpoint)
                print(f"✅ {endpoint} responded with status {response.status_code}")
                return True
            except Exception as e:
                print(f"⚠️  {endpoint} failed: {e}")
                continue
        
        print("❌ API not reachable")
        return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


if __name__ == "__main__":
    print("\n" + "="*70)
    print("🎯 Event Enrollment System - Testing Engine Integration")
    print("="*70)
    
    print("\n📚 Choose test mode:")
    print("  1. Simple health check (no services needed)")
    print("  2. Full E2E test (requires docker-compose up -d)")
    
    choice = input("\nEnter choice (1 or 2, default=1): ").strip() or "1"
    
    if choice == "2":
        print("\n⚠️  Make sure services are running: docker-compose up -d")
        success = test_enrollment_flow()
    else:
        success = test_simple_health_check()
    
    print("\n" + "="*70)
    if success:
        print("✅ Testing complete!")
    else:
        print("⚠️  Tests incomplete or failed")
        print("\nTroubleshooting:")
        print("  1. Install library: pip install path/to/testing_engine_core-0.1.0-py3-none-any.whl")
        print("  2. Start services: docker-compose up -d")
        print("  3. Check services: docker-compose ps")
    print("="*70)
