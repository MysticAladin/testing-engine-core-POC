# Environment Configuration Quick Reference

## Available Environments

The test suite supports **5 pre-configured environments**:

| Environment | Config File | Description | Use Case |
|------------|-------------|-------------|----------|
| **dev** | `config.dev.json` | Local development (localhost) | Daily development work |
| **qa** | `config.qa.json` | QA testing environment | Quality assurance testing |
| **staging** | `config.staging.json` | Pre-production staging | Final testing before prod |
| **prod** | `config.prod.json` | Production environment | Production monitoring/smoke tests |
| **docker** | `config.docker.json` | Docker Compose services | Container-based testing |

## Configuration Details

### Development (config.dev.json)
```json
{
  "environment": "development",
  "services": { "api": { "url": "http://localhost:8000" } },
  "database": { "host": "localhost", "port": 5432, ... },
  "rabbitmq": { "host": "localhost", "port": 5672, ... }
}
```
- **Use for**: Local development on your machine
- **Requirements**: Services running locally or docker-compose

### QA (config.qa.json)
```json
{
  "environment": "qa",
  "services": { "api": { "url": "http://qa-api.tesvolt-events.internal:8000" } },
  "database": { "host": "qa-postgres.tesvolt-events.internal", ... },
  "test_data": { "admin_email": "qa-admin@tesvolt.com", ... }
}
```
- **Use for**: Automated QA testing
- **Requirements**: Access to QA network/VPN
- **Features**: Isolated test data, QA-specific credentials

### Staging (config.staging.json)
```json
{
  "environment": "staging",
  "services": { "api": { "url": "https://staging-api.tesvolt-events.com" } },
  "database": { "host": "staging-db.tesvolt-events.com", ... },
  "test_data": { "admin_email": "staging-admin@tesvolt.com", ... }
}
```
- **Use for**: Pre-production validation
- **Requirements**: HTTPS, production-like setup
- **Features**: Longer timeouts (60s), secure connections

### Production (config.prod.json)
```json
{
  "environment": "production",
  "services": { "api": { "url": "https://api.tesvolt-events.com" } },
  "database": { "host": "prod-db-primary.tesvolt-events.com", ... },
  "test_data": { "admin_email": "prod-admin@tesvolt.com", ... }
}
```
- **Use for**: Production smoke tests, monitoring
- **Requirements**: Read-only access, monitoring credentials
- **Features**: Longest timeouts (90s), production URLs
- ⚠️ **Warning**: Use read-only credentials, minimal test data

### Docker (config.docker.json)
```json
{
  "environment": "docker",
  "services": { "api": { "url": "http://api:8000" } },
  "database": { "host": "postgres", ... },
  "rabbitmq": { "host": "rabbitmq", ... }
}
```
- **Use for**: Testing within Docker network
- **Requirements**: All services in docker-compose
- **Features**: Uses Docker service names instead of localhost

## Running Tests

### Interactive Mode
```powershell
python tests/test_with_engine_v3.py
```
Then select:
1. Environment (1-5)
2. Test mode (1-4)

### Quick Commands
```powershell
# Dev environment, health check
echo "1`n1" | python tests/test_with_engine_v3.py

# QA environment, full E2E test
echo "2`n2" | python tests/test_with_engine_v3.py

# Staging environment, all tests
echo "3`n4" | python tests/test_with_engine_v3.py

# Production environment, health check only
echo "4`n1" | python tests/test_with_engine_v3.py

# Docker environment, full E2E test
echo "5`n2" | python tests/test_with_engine_v3.py
```

### Environment Variable Override
```powershell
# Override environment selection
$env:TEST_ENV="qa"
python tests/test_with_engine_v3.py

# Override specific config values
$env:API_URL="http://custom-api.example.com"
$env:DB_HOST="custom-db-host"
python tests/test_with_engine_v3.py
```

## Customizing Environments

### Creating a New Environment

1. Copy an existing config:
```powershell
copy tests\config.dev.json tests\config.myenv.json
```

2. Edit the values:
```json
{
  "environment": "myenv",
  "services": { "api": { "url": "http://my-custom-api.com" } },
  ...
}
```

3. Update the test file to include your environment in `env_map` (line ~435):
```python
env_map = {
    "1": "dev",
    "2": "qa",
    "3": "staging",
    "4": "prod",
    "5": "docker",
    "6": "myenv"  # Add your environment
}
```

### Modifying Existing Configs

Simply edit the JSON files directly:
```powershell
notepad tests\config.dev.json
```

## Security Best Practices

### For Dev/QA
- ✅ Config files can be committed (test credentials)
- ✅ Use dummy passwords
- ✅ Local-only access

### For Staging/Prod
- ❌ **DO NOT** commit real credentials
- ✅ Use environment variables instead
- ✅ Store secrets in secure vault (Azure KeyVault, AWS Secrets Manager, etc.)
- ✅ Use read-only database users
- ✅ Rotate credentials regularly

### Example: Secure Production Setup
```powershell
# Don't hardcode in config.prod.json
# Instead, use environment variables:
$env:DB_PASSWORD="ActualSecurePassword"
$env:RABBITMQ_PASSWORD="ActualRabbitPassword"
python tests/test_with_engine_v3.py
```

Or create a local `.env` file (add to `.gitignore`):
```env
# tests/.env (DO NOT COMMIT!)
DB_PASSWORD=ActualSecurePassword
RABBITMQ_PASSWORD=ActualRabbitPassword
```

## Troubleshooting

### "Configuration file not found"
- Check that the config file exists: `ls tests\config.*.json`
- Verify environment selection matches a config file
- Default is `dev` if not specified

### "Connection refused" or "Name resolution failed"
- Verify services are running for that environment
- Check network/VPN access for remote environments
- Confirm URLs and ports are correct in config

### Tests pass in dev but fail in other environments
- Check timeout values (increase for remote environments)
- Verify credentials are correct for that environment
- Ensure test data exists in target environment

### Environment variable overrides not working
- Check spelling matches expected names (see `.env.example`)
- PowerShell: Use `$env:VAR_NAME`, not `export`
- Restart terminal after setting variables

## CI/CD Integration

### GitHub Actions Example
```yaml
- name: Run QA Tests
  env:
    TEST_ENV: qa
    DB_PASSWORD: ${{ secrets.QA_DB_PASSWORD }}
  run: |
    echo "2\n2" | python tests/test_with_engine_v3.py
```

### Azure DevOps Example
```yaml
- script: |
    $env:TEST_ENV="staging"
    $env:DB_PASSWORD="$(STAGING_DB_PASSWORD)"
    echo "3`n4" | python tests/test_with_engine_v3.py
  displayName: 'Run Staging Tests'
```

## Summary

| Environment | When to Use | Command |
|------------|-------------|---------|
| **dev** | Daily development | `echo "1\n2" \| python tests/test_with_engine_v3.py` |
| **qa** | Automated QA tests | `echo "2\n4" \| python tests/test_with_engine_v3.py` |
| **staging** | Pre-prod validation | `echo "3\n2" \| python tests/test_with_engine_v3.py` |
| **prod** | Smoke tests only | `echo "4\n1" \| python tests/test_with_engine_v3.py` |
| **docker** | Container testing | `echo "5\n2" \| python tests/test_with_engine_v3.py` |

---

**Pro Tip**: For CI/CD, use environment variables to keep secrets secure!
