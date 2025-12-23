"""
Shared test configuration and utilities.
Loads environment-specific settings for all test types.
"""
import json
import os
from pathlib import Path
from typing import Dict, Any, Optional


class TestConfig:
    """Centralized test configuration loader."""
    
    _instance = None
    _config = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._config is None:
            self.load()
    
    def load(self, environment: Optional[str] = None):
        """Load test configuration from environment-specific files."""
        test_dir = Path(__file__).parent
        
        # Determine environment
        env = environment or os.getenv("TEST_ENV", "dev")
        config_file = test_dir / f"config.{env}.json"
        
        if not config_file.exists():
            raise FileNotFoundError(
                f"Config file not found: {config_file}\n"
                f"Available: config.dev.json, config.qa.json, config.staging.json, "
                f"config.prod.json, config.docker.json"
            )
        
        # Load JSON config
        with open(config_file) as f:
            self._config = json.load(f)
        
        # Override with environment variables
        self._apply_env_overrides()
        
        return self
    
    def _apply_env_overrides(self):
        """Apply environment variable overrides."""
        overrides = {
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
        }
        
        for env_var, path in overrides.items():
            if env_var in os.environ:
                self._set_nested(self._config, path, os.environ[env_var])
    
    def _set_nested(self, d: Dict, path: tuple, value: Any):
        """Set value in nested dictionary."""
        for key in path[:-1]:
            d = d.setdefault(key, {})
        # Convert to int if it's a port/timeout
        if path[-1] in ['port', 'timeout']:
            value = int(value)
        d[path[-1]] = value
    
    def get(self, *path, default=None):
        """Get configuration value by path."""
        result = self._config
        for key in path:
            if isinstance(result, dict):
                result = result.get(key)
            else:
                return default
            if result is None:
                return default
        return result
    
    @property
    def api_url(self) -> str:
        """Get API base URL."""
        return self.get('services', 'api', 'url')
    
    @property
    def api_timeout(self) -> int:
        """Get API timeout."""
        return self.get('services', 'api', 'timeout', default=30)
    
    @property
    def db_config(self) -> Dict[str, Any]:
        """Get database configuration."""
        return {
            'host': self.get('database', 'host'),
            'port': self.get('database', 'port'),
            'database': self.get('database', 'database'),
            'username': self.get('database', 'username'),
            'password': self.get('database', 'password'),
        }
    
    @property
    def rabbitmq_config(self) -> Dict[str, Any]:
        """Get RabbitMQ configuration."""
        return {
            'host': self.get('rabbitmq', 'host'),
            'port': self.get('rabbitmq', 'port'),
            'username': self.get('rabbitmq', 'username'),
            'password': self.get('rabbitmq', 'password'),
        }
    
    @property
    def test_data(self) -> Dict[str, Any]:
        """Get test data configuration."""
        return self.get('test_data', default={})
    
    @property
    def environment(self) -> str:
        """Get current environment name."""
        return self.get('environment', default='unknown')


# Singleton instance
config = TestConfig()
