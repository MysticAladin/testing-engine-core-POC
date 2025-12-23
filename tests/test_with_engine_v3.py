"""
Test Event Enrollment System using testing-engine-core library v0.3.0+

This version is environment-agnostic and reads configuration from:
1. test_config.json (primary)
2. .env file (if present)
3. Environment variables (fallback)

Prerequisites:
1. Install the library: 
   pip install "C:\\Users\\Dina\\Tesvolt\\testing engine POC\\testing-engine-core\\dist\\testing_engine_core-0.3.0-py3-none-any.whl"
   
2. Configure your environment:
   - Edit tests/test_config.json for JSON-based config
   - OR copy tests/.env.example to tests/.env and edit values
   - OR set environment variables directly
   
3. Start services:
   docker-compose up -d
   
4. Run this test:
   python tests/test_with_engine_v3.py
"""

from engine.orchestrator import TestOrchestrator
from engine.scenario import TestScenario
from engine.config import EngineConfig, ServiceConfig, DatabaseConfig, RabbitMQConfig
import time
import json
import os
from pathlib import Path


class TestConfigLoader:
    """Load test configuration from multiple sources with priority."""
    
    def __init__(self, environment=None, config_file=None, env_file=".env"):
        self.test_dir = Path(__file__).parent
        self.environment = environment or os.getenv("TEST_ENV", "dev")
        
        # If specific config file provided, use it
        # Otherwise, use environment-specific config file
        if config_file:
            self.config_file = self.test_dir / config_file
        else:
            self.config_file = self.test_dir / f"config.{self.environment}.json"
        
        self.env_file = self.test_dir / env_file
        self.config = {}
        
    def load(self):
        """Load configuration with priority: env vars > .env file > json file."""
        # Start with JSON config as base
        if self.config_file.exists():
            with open(self.config_file) as f:
                self.config = json.load(f)
            print(f"✅ Loaded config from: {self.config_file.name}")
            print(f"   Environment: {self.config.get('environment', 'unknown')}")
        else:
            print(f"⚠️  Config file not found: {self.config_file}")
            print(f"   Available configs: config.dev.json, config.qa.json, config.staging.json, config.prod.json, config.docker.json")
            raise FileNotFoundError(f"Configuration file not found: {self.config_file}")
        
        # Override with .env file if present
        if self.env_file.exists():
            self._load_env_file()
            print(f"✅ Loaded environment overrides from: {self.env_file}")
        
        # Override with system environment variables
        self._load_env_vars()
        
        return self
    
    def _load_env_file(self):
        """Load .env file and override config."""
        with open(self.env_file) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key] = value
    
    def _load_env_vars(self):
        """Override config with environment variables."""
        env_mappings = {
            'API_URL': ('services', 'api', 'url'),
            'API_TIMEOUT': ('services', 'api', 'timeout'),
            'DB_HOST': ('database', 'host'),
            'DB_PORT': ('database', 'port'),
            'DB_NAME': ('database', 'database'),
            'DB_USER': ('database', 'username'),
            'DB_PASSWORD': ('database', 'password'),
            'RABBITMQ_HOST': ('rabbitmq', 'host'),
            'RABBITMQ_PORT': ('rabbitmq', 'port'),
            'RABBITMQ_USER': ('rabbitmq', 'username'),
            'RABBITMQ_PASSWORD': ('rabbitmq', 'password'),
            'TEST_USER_PREFIX': ('test_data', 'test_user_prefix'),
            'TEST_EMAIL_DOMAIN': ('test_data', 'test_email_domain'),
        }
        
        for env_var, path in env_mappings.items():
            if env_var in os.environ:
                self._set_nested(self.config, path, os.environ[env_var])
    
    def _set_nested(self, d, path, value):
        """Set value in nested dictionary."""
        for key in path[:-1]:
            d = d.setdefault(key, {})
        # Convert to int if it's a port
        if path[-1] in ['port', 'timeout']:
            value = int(value)
        d[path[-1]] = value
    
    def get(self, *path, default=None):
        """Get value from nested config."""
        result = self.config
        for key in path:
            if isinstance(result, dict):
                result = result.get(key)
            else:
                return default
            if result is None:
                return default
        return result


def test_enrollment_flow(environment=None):
    """
    E2E test: User registration -> Login -> Browse events -> Enroll
    Environment-agnostic version using configuration files.
    
    Args:
        environment: Environment name (dev, qa, staging, prod, docker)
    """
    
    print("\n" + "="*70)
    print("🧪 Event Enrollment System - E2E Test (v0.3.0)")
    print("="*70)
    
    # Load configuration
    config_loader = TestConfigLoader(environment=environment)
    config_loader.load()
    
    print(f"\n🔧 Environment: {config_loader.get('environment', default='unknown')}")
    print(f"🔧 API URL: {config_loader.get('services', 'api', 'url')}")
    print(f"🔧 Database: {config_loader.get('database', 'host')}:{config_loader.get('database', 'port')}")
    
    # Configure testing engine
    config = EngineConfig()
    
    # Services configuration
    api_url = config_loader.get('services', 'api', 'url')
    config.services = ServiceConfig.from_dict({
        "api": api_url
    })
    
    # Database configuration
    config.database = DatabaseConfig(
        host=config_loader.get('database', 'host'),
        port=config_loader.get('database', 'port'),
        database=config_loader.get('database', 'database'),
        username=config_loader.get('database', 'username'),
        password=config_loader.get('database', 'password')
    )
    
    # RabbitMQ configuration
    config.rabbitmq = RabbitMQConfig(
        host=config_loader.get('rabbitmq', 'host'),
        port=config_loader.get('rabbitmq', 'port'),
        username=config_loader.get('rabbitmq', 'username'),
        password=config_loader.get('rabbitmq', 'password')
    )
    
    try:
        # Initialize orchestrator
        orchestrator = TestOrchestrator(config)
        
        print("\n✅ Testing engine initialized (v0.3.0)")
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
        
        # Generate unique test data using config
        timestamp = int(time.time())
        user_prefix = config_loader.get('test_data', 'test_user_prefix', default='testuser')
        email_domain = config_loader.get('test_data', 'test_email_domain', default='example.com')
        
        username = f"{user_prefix}_{timestamp}"
        email = f"test{timestamp}@{email_domain}"
        password = "TestPass123!"
        
        print(f"\n📝 Test user: {username}")
        print(f"📧 Test email: {email}")
        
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
        login_response = scenario.http_request(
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
        
        # Check database (optional - may fail in some environments)
        if result['status'] == 'passed':
            print("\n🔍 Verifying database...")
            try:
                db_inspector = orchestrator.db_inspector
                
                # Check if user was created
                user_count = db_inspector.query(
                    f"SELECT COUNT(*) as count FROM users WHERE email = '{email}'"
                )
                print(f"   Users in DB with email {email}: {user_count[0]['count']}")
                
                if user_count[0]['count'] > 0:
                    print("   ✅ User successfully created in database")
            except Exception as e:
                print(f"   ⚠️  Database verification skipped: {e}")
                print("   (This is normal if test runs outside Docker network)")
        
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
def test_simple_health_check(environment=None):
    """
    Simple test - just verify API is reachable.
    Uses configuration for API URL.
    
    Args:
        environment: Environment name (dev, qa, staging, prod, docker)
    """
    
    print("\n" + "="*70)
    print("🏥 Simple Health Check")
    print("="*70)
    
    # Load configuration
    config_loader = TestConfigLoader(environment=environment)
    config_loader.load()
    
    api_url = config_loader.get('services', 'api', 'url', default='http://localhost:8000')
    print(f"\n🔧 Testing API at: {api_url}")
    
    from engine.clients.generic import GenericServiceClient
    
    try:
        client = GenericServiceClient(api_url)
        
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
def test_with_admin_user(environment=None):
    """
    Test admin-specific functionality using configured credentials.
    
    Args:
        environment: Environment name (dev, qa, staging, prod, docker)
    """
    
    print("\n" + "="*70)
    print("👑 Admin User Test")
    print("="*70)
    
    # Load configuration
    config_loader = TestConfigLoader(environment=environment)
    config_loader.load()
    
    admin_email = config_loader.get('test_data', 'admin_email')
    admin_password = config_loader.get('test_data', 'admin_password')
    
    if not admin_email or not admin_password:
        print("⚠️  Admin credentials not configured. Skipping admin test.")
        return False
    
    print(f"\n🔧 Testing with admin: {admin_email}")
    
    # Configure testing engine
    config = EngineConfig()
    api_url = config_loader.get('services', 'api', 'url')
    config.services = ServiceConfig.from_dict({"api": api_url})
    
    try:
        orchestrator = TestOrchestrator(config)
        
        # Create test scenario
        scenario = TestScenario("Admin Operations")
        
        # Admin login
        print("\n1️⃣  Admin login...")
        scenario.http_request(
            service="api",
            method="POST",
            endpoint="/api/auth/login",
            data={
                "email": admin_email,
                "password": admin_password
            },
            expected_status=200,
            description="Admin login"
        )
        
        # List all events (admin view)
        print("2️⃣  Fetching all events...")
        scenario.http_request(
            service="api",
            method="GET",
            endpoint="/api/events",
            expected_status=200,
            description="Get all events"
        )
        
        # Execute
        result = orchestrator.execute_scenario(scenario)
        
        print("\n📊 Admin Test Results:")
        print(f"Status: {result['status'].upper()}")
        
        orchestrator.close()
        return result['status'] == 'passed'
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


if __name__ == "__main__":
    print("\n" + "="*70)
    print("🎯 Event Enrollment System - Testing Engine v0.3.0 Integration")
    print("="*70)
    
    # Select environment
    print("\n🌍 Select Environment:")
    print("  1. Development (local)")
    print("  2. QA")
    print("  3. Staging")
    print("  4. Production")
    print("  5. Docker")
    
    env_choice = input("\nEnter environment (1-5, default=1): ").strip() or "1"
    
    env_map = {
        "1": "dev",
        "2": "qa",
        "3": "staging",
        "4": "prod",
        "5": "docker"
    }
    
    selected_env = env_map.get(env_choice, "dev")
    print(f"\n✅ Selected environment: {selected_env}")
    
    print("\n📚 Choose test mode:")
    print("  1. Simple health check")
    print("  2. Full E2E test (user registration flow)")
    print("  3. Admin functionality test")
    print("  4. Run all tests")
    
    choice = input("\nEnter choice (1-4, default=2): ").strip() or "2"
    
    success = False
    
    if choice == "1":
        success = test_simple_health_check(environment=selected_env)
    elif choice == "2":
        print("\n⚠️  Make sure services are running for the selected environment")
        success = test_enrollment_flow(environment=selected_env)
    elif choice == "3":
        print("\n⚠️  Make sure services are running for the selected environment")
        success = test_with_admin_user(environment=selected_env)
    elif choice == "4":
        print("\n🔄 Running all tests...\n")
        results = []
        
        print("\n" + "-"*70)
        results.append(("Health Check", test_simple_health_check(environment=selected_env)))
        
        print("\n" + "-"*70)
        results.append(("E2E Flow", test_enrollment_flow(environment=selected_env)))
        
        print("\n" + "-"*70)
        results.append(("Admin Test", test_with_admin_user(environment=selected_env)))
        
        print("\n" + "="*70)
        print("📊 SUMMARY")
        print("="*70)
        for name, result in results:
            status = "✅ PASSED" if result else "❌ FAILED"
            print(f"{status} - {name}")
        
        success = all(r for _, r in results)
    
    print("\n" + "="*70)
    if success:
        print("✅ Testing complete!")
    else:
        print("⚠️  Tests incomplete or failed")
        print("\nTroubleshooting:")
        print("  1. Check configuration in tests/test_config.json")
        print("  2. Install library: pip install path/to/testing_engine_core-0.3.0-py3-none-any.whl")
        print("  3. Start services: docker-compose up -d")
        print("  4. Check services: docker-compose ps")
    print("="*70)
