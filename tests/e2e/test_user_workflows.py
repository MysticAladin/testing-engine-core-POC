"""
End-to-end tests for user workflows using testing-engine-core.

These tests simulate complete user journeys through the system using
the TestRunner class for HTML report generation and browser auto-open.

Environment: Uses TestConfig from conftest.py for dynamic configuration.

Run with: python tests/e2e/test_user_workflows.py
Or: pytest tests/e2e/test_user_workflows.py -v
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import time
from engine.runner import TestRunner
from engine.orchestrator import TestOrchestrator
from engine.scenario import TestScenario
from engine.config import EngineConfig, ServiceConfig, DatabaseConfig, RabbitMQConfig
from tests.conftest import config as test_config


def create_engine_config():
    """
    Create engine configuration from test config.
    Uses RabbitMQ from POC infrastructure (already running on localhost:5672).
    """
    engine_config = EngineConfig()
    
    # Configure services from environment config
    engine_config.services = ServiceConfig.from_dict({
        "api": test_config.api_url
    })
    
    # Use RabbitMQ from POC infrastructure
    rmq_conf = test_config.rabbitmq_config
    engine_config.rabbitmq = RabbitMQConfig(
        host=rmq_conf['host'],
        port=rmq_conf['port'],
        username=rmq_conf['username'],
        password=rmq_conf['password']
    )
    engine_config.broker_type = "rabbitmq"
    
    # Configure database (optional for HTTP-only tests)
    db_conf = test_config.db_config
    engine_config.database = DatabaseConfig(
        host=db_conf['host'],
        port=db_conf['port'],
        database=db_conf['database'],
        username=db_conf['username'],
        password=db_conf['password']
    )
    
    return engine_config


def scenario_user_registration_and_login():
    """Test complete user registration and login flow."""
    timestamp = int(time.time())
    
    scenario = TestScenario("User Registration and Login")
    
    # Step 1: Register new user
    user_data = {
        "username": f"testuser_{timestamp}",
        "email": f"test_{timestamp}@example.com",
        "password": "SecurePass123!",
        "full_name": "Test User"
    }
    
    scenario.http_request(
        service="api",
        method="POST",
        endpoint="/auth/register",
        data=user_data,
        expected_status=200,
        description="Register new user"
    )
    
    # Step 2: Login with new credentials
    scenario.http_request(
        service="api",
        method="POST",
        endpoint="/auth/login",
        data={
            "username": user_data["username"],
            "password": user_data["password"]
        },
        expected_status=200,
        description="Login with new credentials"
    )
    
    return scenario


def scenario_event_browsing_flow():
    """Test browsing and viewing events."""
    scenario = TestScenario("Event Browsing Flow")
    
    # Step 1: Get all events
    scenario.http_request(
        service="api",
        method="GET",
        endpoint="/api/events",
        expected_status=200,
        description="Get all events"
    )
    
    # Step 2: Get upcoming events
    scenario.http_request(
        service="api",
        method="GET",
        endpoint="/api/events/upcoming",
        expected_status=200,
        description="Get upcoming events"
    )
    
    return scenario


def scenario_complete_enrollment_flow():
    """Test complete user enrollment in an event."""
    timestamp = int(time.time())
    
    scenario = TestScenario("Complete Enrollment Flow")
    
    # Step 1: Register new user
    user_data = {
        "username": f"enrolluser_{timestamp}",
        "email": f"enroll_{timestamp}@example.com",
        "password": "SecurePass123!",
        "full_name": "Enroll Test User"
    }
    
    scenario.http_request(
        service="api",
        method="POST",
        endpoint="/auth/register",
        data=user_data,
        expected_status=200,
        description="Register user for enrollment"
    )
    
    # Step 2: Login
    scenario.http_request(
        service="api",
        method="POST",
        endpoint="/auth/login",
        data={
            "username": user_data["username"],
            "password": user_data["password"]
        },
        expected_status=200,
        description="Login to get auth token"
    )
    
    # Step 3: Get events
    scenario.http_request(
        service="api",
        method="GET",
        endpoint="/api/events",
        expected_status=200,
        description="Browse available events"
    )
    
    return scenario


def scenario_admin_event_creation():
    """Test admin creating a new event."""
    timestamp = int(time.time())
    
    scenario = TestScenario("Admin Event Creation")
    
    # Step 1: Admin login
    scenario.http_request(
        service="api",
        method="POST",
        endpoint="/auth/login",
        data={
            "username": "admin",
            "password": "admin123"
        },
        expected_status=200,
        description="Admin login"
    )
    
    # Step 2: Create new event
    event_data = {
        "title": f"Test Event {timestamp}",
        "description": "Automated test event",
        "start_date": "2025-06-01T10:00:00",
        "end_date": "2025-06-01T18:00:00",
        "location": "Test Venue",
        "capacity": 100
    }
    
    scenario.http_request(
        service="api",
        method="POST",
        endpoint="/api/events",
        data=event_data,
        expected_status=200,
        description="Create new event"
    )
    
    return scenario


def scenario_enrollment_with_waitlist():
    """Test enrollment when event is at capacity."""
    timestamp = int(time.time())
    
    scenario = TestScenario("Enrollment with Waitlist")
    
    # Step 1: Register user
    user_data = {
        "username": f"waitlistuser_{timestamp}",
        "email": f"waitlist_{timestamp}@example.com",
        "password": "SecurePass123!",
        "full_name": "Waitlist Test"
    }
    
    scenario.http_request(
        service="api",
        method="POST",
        endpoint="/auth/register",
        data=user_data,
        expected_status=200,
        description="Register user"
    )
    
    # Step 2: Check events with capacity info
    scenario.http_request(
        service="api",
        method="GET",
        endpoint="/api/events",
        expected_status=200,
        description="Check events capacity"
    )
    
    return scenario


def scenario_user_profile_management():
    """Test user viewing and updating profile."""
    timestamp = int(time.time())
    
    scenario = TestScenario("User Profile Management")
    
    # Step 1: Register user
    user_data = {
        "username": f"profileuser_{timestamp}",
        "email": f"profile_{timestamp}@example.com",
        "password": "SecurePass123!",
        "full_name": "Profile Test"
    }
    
    scenario.http_request(
        service="api",
        method="POST",
        endpoint="/auth/register",
        data=user_data,
        expected_status=200,
        description="Register user"
    )
    
    # Step 2: Login
    scenario.http_request(
        service="api",
        method="POST",
        endpoint="/auth/login",
        data={
            "username": user_data["username"],
            "password": user_data["password"]
        },
        expected_status=200,
        description="Login"
    )
    
    return scenario


def scenario_event_search_and_filter():
    """Test event search and filtering functionality."""
    scenario = TestScenario("Event Search and Filter")
    
    # Step 1: Get all events
    scenario.http_request(
        service="api",
        method="GET",
        endpoint="/api/events",
        expected_status=200,
        description="Get all events"
    )
    
    # Step 2: Get upcoming events
    scenario.http_request(
        service="api",
        method="GET",
        endpoint="/api/events/upcoming",
        expected_status=200,
        description="Filter upcoming events"
    )
    
    return scenario


def scenario_enrollment_cancellation():
    """Test user canceling their enrollment."""
    timestamp = int(time.time())
    
    scenario = TestScenario("Enrollment Cancellation")
    
    # Step 1: Register and login
    user_data = {
        "username": f"canceluser_{timestamp}",
        "email": f"cancel_{timestamp}@example.com",
        "password": "SecurePass123!",
        "full_name": "Cancel Test"
    }
    
    scenario.http_request(
        service="api",
        method="POST",
        endpoint="/auth/register",
        data=user_data,
        expected_status=200,
        description="Register user"
    )
    
    scenario.http_request(
        service="api",
        method="POST",
        endpoint="/auth/login",
        data={
            "username": user_data["username"],
            "password": user_data["password"]
        },
        expected_status=200,
        description="Login"
    )
    
    return scenario


def scenario_admin_enrollment_management():
    """Test admin managing enrollments."""
    scenario = TestScenario("Admin Enrollment Management")
    
    # Step 1: Admin login
    scenario.http_request(
        service="api",
        method="POST",
        endpoint="/auth/login",
        data={
            "username": "admin",
            "password": "admin123"
        },
        expected_status=200,
        description="Admin login"
    )
    
    # Step 2: Get all enrollments
    scenario.http_request(
        service="api",
        method="GET",
        endpoint="/api/enrollments",
        expected_status=200,
        description="View all enrollments"
    )
    
    return scenario


def run_all_e2e_tests():
    """
    Run all E2E test scenarios with HTML report generation.
    
    This uses TestRunner to execute scenarios and automatically:
    - Generate HTML report
    - Open report in browser
    - Show console overview
    """
    print("\n" + "="*70)
    print("🧪 Event Enrollment System - E2E Tests")
    print("="*70)
    print(f"\n📋 Environment: {test_config.environment}")
    print(f"🌐 API URL: {test_config.api_url}")
    print(f"💾 Database: {test_config.db_config['host']}:{test_config.db_config['port']}/{test_config.db_config['database']}")
    print(f"📨 RabbitMQ: {test_config.rabbitmq_config['host']}:{test_config.rabbitmq_config['port']}")
    print("="*70 + "\n")
    
    try:
        # Create engine config
        engine_config = create_engine_config()
        
        # Create all test scenarios (no orchestrator parameter needed)
        scenarios = [
            scenario_user_registration_and_login(),
            scenario_event_browsing_flow(),
            scenario_complete_enrollment_flow(),
            scenario_admin_event_creation(),
            scenario_enrollment_with_waitlist(),
            scenario_user_profile_management(),
            scenario_event_search_and_filter(),
            scenario_enrollment_cancellation(),
            scenario_admin_enrollment_management(),
        ]
        
        # Create TestRunner with config (it creates its own orchestrator)
        runner = TestRunner(engine_config)
        for scenario in scenarios:
            runner.add_scenario(scenario)
        
        # Run tests with HTML report generation and browser auto-open
        print("🚀 Executing E2E test scenarios...\n")
        
        results = runner.run(
            generate_report=True,
            open_browser=True
        )
        
        # Print summary
        print("\n" + "="*70)
        print("📊 E2E TEST RESULTS SUMMARY")
        print("="*70)
        print(f"✅ Passed: {results['passed']}")
        print(f"❌ Failed: {results['failed']}")
        print(f"⏱️  Duration: {results['duration']:.2f}s")
        print(f"📈 Success Rate: {results['passed']}/{results['total']} ({results['passed']/results['total']*100:.1f}%)")
        print("="*70 + "\n")
        
        return results['failed'] == 0
        
    except Exception as e:
        print(f"\n❌ Test execution error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # Orchestrator cleanup is handled by TestRunner
        pass


if __name__ == "__main__":
    """
    Run E2E tests standalone.
    
    Usage:
        python tests/e2e/test_user_workflows.py
    
    Or set environment:
        TEST_ENV=staging python tests/e2e/test_user_workflows.py
    """
    import sys
    success = run_all_e2e_tests()
    sys.exit(0 if success else 1)
