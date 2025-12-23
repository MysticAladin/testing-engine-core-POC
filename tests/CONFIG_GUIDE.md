# Testing Engine Core v0.3.0 - Configuration Guide

## Overview

The new version (v0.3.0) of the testing-engine-core library is **environment-agnostic**. Tests now read configuration from external files rather than hardcoded values, making them portable across different environments (local, Docker, staging, production).

## Configuration Methods

The test configuration supports **three sources** with the following priority (highest to lowest):

1. **Environment Variables** (highest priority)
2. **.env file** 
3. **test_config.json** (lowest priority/default)

## Setup Instructions

### Method 1: Using JSON Configuration (Recommended for Development)

1. Edit `tests/test_config.json`:
   ```json
   {
     "environment": "local",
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
     "rabbitmq": {
       "host": "localhost",
       "port": 5672,
       "username": "guest",
       "password": "guest"
     },
     "test_data": {
       "admin_email": "admin@example.com",
       "admin_password": "admin123",
       "test_user_prefix": "testuser",
       "test_email_domain": "example.com"
     }
   }
   ```

### Method 2: Using .env File (Recommended for Production/CI)

1. Copy the example file:
   ```bash
   copy tests\.env.example tests\.env
   ```

2. Edit `tests/.env`:
   ```env
   TEST_ENVIRONMENT=production
   API_URL=https://api.example.com
   DB_HOST=prod-db-server
   DB_PASSWORD=secure_password
   # ... other settings
   ```

### Method 3: Using Environment Variables (CI/CD Pipelines)

Set environment variables directly:

```powershell
$env:API_URL="http://localhost:8000"
$env:DB_HOST="localhost"
$env:DB_PASSWORD="app_pass"
# ... run tests
```

## Running Tests

### Install the new library version:
```powershell
pip install "C:\Users\Dina\Tesvolt\testing engine POC\testing-engine-core\dist\testing_engine_core-0.3.0-py3-none-any.whl"
```

### Run tests:
```powershell
# Interactive mode (choose test type)
python tests/test_with_engine_v3.py

# Or with auto-selection:
echo "1" | python tests/test_with_engine_v3.py  # Health check
echo "2" | python tests/test_with_engine_v3.py  # Full E2E test
echo "3" | python tests/test_with_engine_v3.py  # Admin test
echo "4" | python tests/test_with_engine_v3.py  # All tests
```

## Test Modes

1. **Simple Health Check** - Verify API is reachable (no Docker needed)
2. **Full E2E Test** - User registration → Login → Browse events
3. **Admin Test** - Admin login and operations
4. **Run All Tests** - Execute all test modes sequentially

## Configuration for Different Environments

### Local Development (Default)
Use `test_config.json` with localhost settings.

### Docker Environment
Update database and RabbitMQ hosts:
```json
{
  "database": {
    "host": "postgres",  // Docker service name
    ...
  },
  "rabbitmq": {
    "host": "rabbitmq",  // Docker service name
    ...
  }
}
```

### Staging/Production
Use `.env` file or environment variables:
```env
TEST_ENVIRONMENT=staging
API_URL=https://staging-api.example.com
DB_HOST=staging-db.example.com
DB_PASSWORD=secure_staging_password
```

## What Changed in v0.3.0?

### Old Approach (v0.1.0 - v0.2.0)
```python
# Hardcoded values
config.services = ServiceConfig.from_dict({
    "api": "http://localhost:8000"  # ❌ Hardcoded
})
```

### New Approach (v0.3.0+)
```python
# Config-based values
config_loader = TestConfigLoader()
config_loader.load()

api_url = config_loader.get('services', 'api', 'url')
config.services = ServiceConfig.from_dict({
    "api": api_url  # ✅ From config
})
```

## Benefits

✅ **Environment Agnostic** - Same test code works across all environments  
✅ **No Code Changes** - Switch environments by changing config files  
✅ **CI/CD Friendly** - Use environment variables in pipelines  
✅ **Secure** - Keep credentials in .env (add to .gitignore)  
✅ **Flexible** - Override specific values without changing entire config  

## Troubleshooting

### Tests fail with connection errors
- Check `test_config.json` has correct host/port values
- Verify services are running: `docker-compose ps`
- For Docker environment, use service names not localhost

### Configuration not loading
- Ensure `test_config.json` exists in `tests/` directory
- Check JSON syntax is valid
- Verify file permissions

### Environment variables not working
- PowerShell: Use `$env:VARIABLE_NAME`
- Bash: Use `export VARIABLE_NAME`
- Check spelling matches expected names (see `.env.example`)

## Example: Multi-Environment Setup

```powershell
# Local development
python tests/test_with_engine_v3.py

# Test against Docker
$env:DB_HOST="postgres"; $env:RABBITMQ_HOST="rabbitmq"
python tests/test_with_engine_v3.py

# Test against staging
$env:API_URL="https://staging-api.example.com"
python tests/test_with_engine_v3.py
```

## Migration Guide (v0.2.0 → v0.3.0)

1. Install new library version
2. Create `test_config.json` with your current hardcoded values
3. Update test file to use `TestConfigLoader`
4. Test locally to verify it works
5. Create environment-specific configs as needed
6. Update CI/CD to use environment variables

---

For more information, see: `tests/test_with_engine_v3.py`
