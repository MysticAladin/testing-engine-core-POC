# Test Suite Documentation

## Overview

Comprehensive test suite for the Event Enrollment System with **unit**, **integration**, and **E2E tests**. All tests use **environment-based configuration** (no hardcoded values).

## Test Structure

```
tests/
├── conftest.py              # Shared configuration loader
├── run_tests.py             # Test runner script
├── config.dev.json          # Dev environment config
├── config.qa.json           # QA environment config
├── config.staging.json      # Staging environment config
├── config.prod.json         # Production environment config
├── config.docker.json       # Docker environment config
├── unit/                    # Unit tests (isolated components)
│   ├── test_auth.py        # Authentication module tests
│   └── test_schemas.py     # Schema validation tests
├── integration/             # Integration tests (API endpoints)
│   └── test_api_endpoints.py
└── e2e/                     # End-to-end tests (full workflows)
    └── test_user_workflows.py
```

## Prerequisites

### 1. Install Testing Engine Core Library

```powershell
pip install "C:\Users\Dina\Tesvolt\testing engine POC\testing-engine-core\dist\testing_engine_core-0.3.0-py3-none-any.whl"
```

### 2. Install Test Dependencies

```powershell
pip install pytest requests
```

### 3. Start Services (for integration/e2e tests)

```powershell
docker-compose up -d
```

## Running Tests

### Quick Start

```powershell
# Run all tests with dev environment (default)
python tests/run_tests.py

# Run specific test type
python tests/run_tests.py --type unit
python tests/run_tests.py --type integration
python tests/run_tests.py --type e2e

# Run with different environment
python tests/run_tests.py --env qa
python tests/run_tests.py --env staging
python tests/run_tests.py --env docker

# Verbose output
python tests/run_tests.py --verbose
```

### Using pytest Directly

```powershell
# Set environment
$env:TEST_ENV="dev"

# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/unit/test_auth.py -v

# Run specific test
pytest tests/unit/test_auth.py::TestPasswordHashing::test_hash_password -v

# Run with markers
pytest tests/ -v -m "not slow"
```

### Environment-Specific Testing

```powershell
# Development (local)
python tests/run_tests.py --env dev --type all

# QA environment
python tests/run_tests.py --env qa --type integration

# Staging (pre-production)
python tests/run_tests.py --env staging --type e2e

# Docker containers
python tests/run_tests.py --env docker --type all
```

## Test Types

### Unit Tests (`tests/unit/`)

**Purpose**: Test individual components in isolation

**Characteristics**:
- No external dependencies
- Fast execution (< 1s per test)
- No network calls
- No database access

**Coverage**:
- `test_auth.py`: Password hashing, JWT token generation
- `test_schemas.py`: Pydantic model validation

**Example**:
```powershell
pytest tests/unit/ -v
```

**Expected Result**: ~20 tests, all passing in < 5 seconds

### Integration Tests (`tests/integration/`)

**Purpose**: Test API endpoints with real HTTP requests

**Characteristics**:
- Requires running API service
- Tests HTTP requests/responses
- Validates API contracts
- Uses real authentication

**Coverage**:
- `test_api_endpoints.py`: Auth, Events, Enrollments endpoints

**Example**:
```powershell
# Start services first
docker-compose up -d

# Run integration tests
pytest tests/integration/ -v
```

**Expected Result**: ~15 tests, depends on service availability

### E2E Tests (`tests/e2e/`)

**Purpose**: Test complete user workflows end-to-end

**Characteristics**:
- Uses testing-engine-core library
- Tests complete scenarios
- Validates business workflows
- Can test database state (optional)

**Coverage**:
- `test_user_workflows.py`: Complete enrollment flows, security, health checks

**Example**:
```powershell
# Start all services
docker-compose up -d

# Run E2E tests
pytest tests/e2e/ -v
```

**Expected Result**: ~10 scenarios, comprehensive workflow validation

## Configuration

### Environment Files

All tests read from environment-specific JSON files:

- `config.dev.json` - localhost (development)
- `config.qa.json` - QA environment
- `config.staging.json` - Staging environment
- `config.prod.json` - Production (read-only)
- `config.docker.json` - Docker compose services

### Configuration Loading Priority

1. **Environment variables** (highest priority)
2. **JSON config file** (default)

### Example: Override API URL

```powershell
$env:API_URL="http://custom-api:8000"
pytest tests/integration/ -v
```

### Configuration Structure

```json
{
  "environment": "dev",
  "services": {
    "api": {
      "url": "http://localhost:8000",
      "timeout": 30
    }
  },
  "database": {
    "host": "localhost",
    "port": 5432,
    "database": "event_enrollment",
    "username": "app_user",
    "password": "app_pass"
  },
  "test_data": {
    "admin_email": "admin@example.com",
    "admin_password": "admin123",
    "test_email_domain": "example.com"
  }
}
```

## Test Examples

### Unit Test Example

```python
def test_hash_password(self):
    """Test password hashing."""
    password = "TestPassword123!"
    hashed = get_password_hash(password)
    
    assert hashed != password
    assert len(hashed) > 0
    assert verify_password(password, hashed) is True
```

### Integration Test Example

```python
def test_register_new_user(self):
    """Test user registration endpoint."""
    response = requests.post(
        f"{self.api_url}/api/auth/register",
        json={
            "email": self.test_email,
            "password": self.test_password
        }
    )
    
    assert response.status_code == 201
    assert response.json()["email"] == self.test_email
```

### E2E Test Example

```python
def test_complete_enrollment_flow(self):
    """E2E: Register -> Login -> Browse -> Enroll"""
    scenario = TestScenario("Complete Enrollment")
    
    scenario.http_request(
        service="api",
        method="POST",
        endpoint="/api/auth/register",
        data={"email": email, "password": password},
        expected_status=201
    )
    
    result = self.orchestrator.execute_scenario(scenario)
    assert result['status'] == 'passed'
```

## CI/CD Integration

### GitHub Actions

```yaml
- name: Run Tests
  env:
    TEST_ENV: staging
  run: |
    pip install pytest requests
    pip install testing_engine_core-0.3.0-py3-none-any.whl
    python tests/run_tests.py --type all --env staging
```

### Azure DevOps

```yaml
- script: |
    $env:TEST_ENV="qa"
    pip install pytest requests
    python tests/run_tests.py --type integration --env qa
  displayName: 'Run QA Tests'
```

## Troubleshooting

### Tests Can't Find Configuration

```
FileNotFoundError: Config file not found: config.dev.json
```

**Solution**: Ensure you're running tests from the correct directory or set `TEST_ENV` environment variable.

### API Connection Refused

```
ConnectionError: Connection refused
```

**Solution**: 
1. Start services: `docker-compose up -d`
2. Check services: `docker-compose ps`
3. Verify API URL in config matches running service

### Import Errors in Unit Tests

```
ModuleNotFoundError: No module named 'auth'
```

**Solution**: Unit tests add service paths dynamically. Ensure file structure is correct.

### Database Connection Failed (E2E tests)

```
psycopg2.OperationalError: connection failed
```

**Solution**: 
- For Docker environment, use `config.docker.json` (uses service names)
- For local tests with Docker services, use `config.dev.json` (uses localhost)

### RabbitMQ Tests Skipped

Some tests may skip RabbitMQ verification if connection fails. This is expected for environments without RabbitMQ access.

## Best Practices

### 1. Environment Isolation
- Use unique test data for each test run (timestamps)
- Don't rely on existing data
- Clean up after tests (where possible)

### 2. Configuration
- Never hardcode URLs or credentials
- Use environment-specific configs
- Override with environment variables for secrets

### 3. Test Independence
- Each test should be independent
- Don't assume test execution order
- Use fixtures for setup/teardown

### 4. Assertions
- Test one thing per test
- Use descriptive assertion messages
- Validate both success and failure cases

## Test Coverage

Run with coverage reporting:

```powershell
pip install pytest-cov
pytest tests/ --cov=services --cov-report=html
```

View coverage report: `htmlcov/index.html`

## Quick Reference

| Command | Description |
|---------|-------------|
| `python tests/run_tests.py` | Run all tests (dev env) |
| `python tests/run_tests.py -t unit` | Run unit tests only |
| `python tests/run_tests.py -t integration -e qa` | Integration tests on QA |
| `python tests/run_tests.py -t e2e -e docker` | E2E tests in Docker |
| `pytest tests/unit/test_auth.py -v` | Run specific file |
| `pytest tests/ -k "password"` | Run tests matching "password" |
| `pytest tests/ --collect-only` | List all tests |

## Support

For issues or questions:
1. Check configuration files are correct
2. Verify services are running (`docker-compose ps`)
3. Check environment variables (`echo $env:TEST_ENV`)
4. Review test output for specific errors

---

**Pro Tip**: Start with unit tests (fast, no dependencies), then integration tests, then E2E tests!
