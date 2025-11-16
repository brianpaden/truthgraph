"""Custom Configuration Example.

This example demonstrates various configuration patterns for TruthGraph:
- Environment variable configuration
- YAML/JSON file configuration
- Programmatic configuration
- Multiple environment setups (dev, staging, prod)

Requirements:
    pip install httpx pyyaml python-dotenv

Usage:
    python custom_config.py

Author: TruthGraph Team
License: MIT
"""

import os
import json
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any
import httpx
try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False
    print("Note: PyYAML not installed. YAML config disabled.")

try:
    from dotenv import load_dotenv
    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False
    print("Note: python-dotenv not installed. .env loading disabled.")


@dataclass
class TruthGraphConfig:
    """TruthGraph configuration."""

    # API settings
    base_url: str = "http://localhost:8000"
    timeout: float = 30.0
    max_retries: int = 3

    # Verification defaults
    max_evidence: int = 10
    confidence_threshold: float = 0.7
    search_mode: str = "hybrid"

    # Caching
    cache_enabled: bool = False
    cache_ttl: int = 3600

    # Performance
    max_concurrent_requests: int = 3
    rate_limit_per_minute: int = 5

    # Environment
    environment: str = "development"

    @classmethod
    def from_env(cls) -> 'TruthGraphConfig':
        """
        Create configuration from environment variables.

        Environment Variables:
            TRUTHGRAPH_BASE_URL: API base URL
            TRUTHGRAPH_TIMEOUT: Request timeout
            TRUTHGRAPH_MAX_RETRIES: Max retry attempts
            TRUTHGRAPH_MAX_EVIDENCE: Default max evidence
            TRUTHGRAPH_CONFIDENCE_THRESHOLD: Default confidence
            TRUTHGRAPH_SEARCH_MODE: Default search mode
            TRUTHGRAPH_CACHE_ENABLED: Enable caching (true/false)
            TRUTHGRAPH_CACHE_TTL: Cache TTL in seconds
            TRUTHGRAPH_ENVIRONMENT: Environment name
        """
        return cls(
            base_url=os.getenv('TRUTHGRAPH_BASE_URL', 'http://localhost:8000'),
            timeout=float(os.getenv('TRUTHGRAPH_TIMEOUT', '30.0')),
            max_retries=int(os.getenv('TRUTHGRAPH_MAX_RETRIES', '3')),
            max_evidence=int(os.getenv('TRUTHGRAPH_MAX_EVIDENCE', '10')),
            confidence_threshold=float(os.getenv('TRUTHGRAPH_CONFIDENCE_THRESHOLD', '0.7')),
            search_mode=os.getenv('TRUTHGRAPH_SEARCH_MODE', 'hybrid'),
            cache_enabled=os.getenv('TRUTHGRAPH_CACHE_ENABLED', 'false').lower() == 'true',
            cache_ttl=int(os.getenv('TRUTHGRAPH_CACHE_TTL', '3600')),
            max_concurrent_requests=int(os.getenv('TRUTHGRAPH_MAX_CONCURRENT', '3')),
            rate_limit_per_minute=int(os.getenv('TRUTHGRAPH_RATE_LIMIT', '5')),
            environment=os.getenv('TRUTHGRAPH_ENVIRONMENT', 'development')
        )

    @classmethod
    def from_yaml(cls, path: str) -> 'TruthGraphConfig':
        """Load configuration from YAML file."""
        if not YAML_AVAILABLE:
            raise ImportError("PyYAML is required for YAML config. Install: pip install pyyaml")

        with open(path, 'r') as f:
            data = yaml.safe_load(f)

        # Extract truthgraph section
        config_data = data.get('truthgraph', data)

        return cls(**config_data)

    @classmethod
    def from_json(cls, path: str) -> 'TruthGraphConfig':
        """Load configuration from JSON file."""
        with open(path, 'r') as f:
            data = json.load(f)

        # Extract truthgraph section
        config_data = data.get('truthgraph', data)

        return cls(**config_data)

    def to_yaml(self, path: str):
        """Save configuration to YAML file."""
        if not YAML_AVAILABLE:
            raise ImportError("PyYAML is required. Install: pip install pyyaml")

        data = {'truthgraph': asdict(self)}

        with open(path, 'w') as f:
            yaml.dump(data, f, default_flow_style=False)

    def to_json(self, path: str):
        """Save configuration to JSON file."""
        data = {'truthgraph': asdict(self)}

        with open(path, 'w') as f:
            json.dump(data, f, indent=2)

    def __str__(self) -> str:
        """String representation."""
        lines = [
            "TruthGraph Configuration:",
            f"  Environment: {self.environment}",
            f"  Base URL: {self.base_url}",
            f"  Timeout: {self.timeout}s",
            f"  Max Evidence: {self.max_evidence}",
            f"  Confidence Threshold: {self.confidence_threshold}",
            f"  Search Mode: {self.search_mode}",
            f"  Cache Enabled: {self.cache_enabled}",
        ]
        return "\n".join(lines)


class ConfigurableTruthGraphClient:
    """TruthGraph client with configuration support."""

    def __init__(self, config: TruthGraphConfig):
        """Initialize with configuration."""
        self.config = config
        self.client = httpx.Client(timeout=config.timeout)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.client.close()

    def verify(self, claim: str, **overrides) -> Optional[Dict[str, Any]]:
        """
        Verify claim using configuration defaults.

        Args:
            claim: Claim to verify
            **overrides: Override default parameters

        Returns:
            Verification result
        """
        params = {
            "claim": claim,
            "max_evidence": overrides.get('max_evidence', self.config.max_evidence),
            "confidence_threshold": overrides.get('confidence_threshold', self.config.confidence_threshold),
            "search_mode": overrides.get('search_mode', self.config.search_mode)
        }

        try:
            response = self.client.post(
                f"{self.config.base_url}/api/v1/verify",
                json=params
            )

            return response.json() if response.status_code == 200 else None

        except Exception as e:
            print(f"Error: {e}")
            return None


def example_env_config():
    """Example: Environment variable configuration."""
    print("\n" + "=" * 80)
    print("Example 1: Environment Variable Configuration")
    print("=" * 80)

    # Load .env file if available
    if DOTENV_AVAILABLE:
        env_file = Path(".env.truthgraph")
        if env_file.exists():
            load_dotenv(env_file)
            print(f"\nLoaded environment from {env_file}")

    # Create config from environment
    config = TruthGraphConfig.from_env()
    print(f"\n{config}")

    # Use config
    with ConfigurableTruthGraphClient(config) as client:
        result = client.verify("The Earth is round")
        if result:
            print(f"\nVerification result:")
            print(f"  Verdict: {result['verdict']}")
            print(f"  Confidence: {result['confidence']:.2%}")


def example_file_config():
    """Example: File-based configuration."""
    print("\n" + "=" * 80)
    print("Example 2: File-Based Configuration")
    print("=" * 80)

    # Create example config
    config = TruthGraphConfig(
        base_url="http://localhost:8000",
        environment="development",
        max_evidence=15,
        confidence_threshold=0.75,
        cache_enabled=True
    )

    # Save to files
    config_dir = Path("./config")
    config_dir.mkdir(exist_ok=True)

    # Save as JSON
    json_path = config_dir / "truthgraph.json"
    config.to_json(str(json_path))
    print(f"\nSaved config to {json_path}")

    # Save as YAML (if available)
    if YAML_AVAILABLE:
        yaml_path = config_dir / "truthgraph.yaml"
        config.to_yaml(str(yaml_path))
        print(f"Saved config to {yaml_path}")

    # Load from JSON
    loaded_config = TruthGraphConfig.from_json(str(json_path))
    print(f"\n{loaded_config}")


def example_multi_environment():
    """Example: Multiple environment configurations."""
    print("\n" + "=" * 80)
    print("Example 3: Multi-Environment Configuration")
    print("=" * 80)

    # Development config
    dev_config = TruthGraphConfig(
        base_url="http://localhost:8000",
        environment="development",
        max_evidence=5,
        confidence_threshold=0.6,
        cache_enabled=False
    )

    # Staging config
    staging_config = TruthGraphConfig(
        base_url="https://staging-api.truthgraph.com",
        environment="staging",
        max_evidence=10,
        confidence_threshold=0.7,
        cache_enabled=True,
        cache_ttl=1800
    )

    # Production config
    prod_config = TruthGraphConfig(
        base_url="https://api.truthgraph.com",
        environment="production",
        max_evidence=15,
        confidence_threshold=0.75,
        cache_enabled=True,
        cache_ttl=3600
    )

    # Save all configs
    config_dir = Path("./config")
    config_dir.mkdir(exist_ok=True)

    for config in [dev_config, staging_config, prod_config]:
        filename = f"truthgraph.{config.environment}.json"
        path = config_dir / filename
        config.to_json(str(path))
        print(f"\nSaved {config.environment} config to {path}")

    # Load based on environment
    env = os.getenv('APP_ENV', 'development')
    config_path = config_dir / f"truthgraph.{env}.json"

    if config_path.exists():
        active_config = TruthGraphConfig.from_json(str(config_path))
        print(f"\nLoaded {env} configuration:")
        print(active_config)


def main():
    """Run configuration examples."""
    print("\n" + "=" * 80)
    print("TruthGraph - Custom Configuration Examples")
    print("=" * 80)

    # Example 1: Environment variables
    example_env_config()

    # Example 2: File-based config
    example_file_config()

    # Example 3: Multi-environment
    example_multi_environment()

    print("\n" + "=" * 80)
    print("Configuration examples completed!")
    print("=" * 80 + "\n")

    print("\nNOTE: Example config files created in ./config/")
    print("      Review and customize for your needs.\n")


if __name__ == "__main__":
    main()
