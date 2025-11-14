"""Configuration module - loads all config from ROFL-injected environment variables"""
import os
from typing import Optional

# Load .env.rofl for local testing only (optional - ignored if file doesn't exist)
try:
    from dotenv import load_dotenv
    load_dotenv('.env.rofl')
except (ImportError, FileNotFoundError):
    # In ROFL environment: dotenv not installed or file doesn't exist
    # Environment variables come from ROFL secrets - this is expected
    pass


class Config:
    """
    Configuration loaded from environment variables.
    All values are injected by ROFL runtime from secrets/environment.
    """

    # Contract configuration (ROFL secret)
    CONTRACT_ADDRESS: str = os.getenv('CONTRACT_ADDRESS', '')

    # Wallet configuration (ROFL secret)
    AGENT_PRIVATE_KEY: str = os.getenv('AGENT_PRIVATE_KEY', '')

    # API keys (ROFL secret)
    WEATHER_API_KEY: str = os.getenv('WEATHER_API_KEY', '')

    # RPC endpoints (ROFL secrets)
    WS_RPC_URL: str = os.getenv('WS_RPC_URL', '')
    HTTP_RPC_URL: str = os.getenv('HTTP_RPC_URL', '')

    # Logging
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'DEBUG')

    @classmethod
    def validate(cls) -> None:
        """
        Validate that all required configuration is present.
        Raises ValueError if any required config is missing.
        """
        required_vars = {
            'CONTRACT_ADDRESS': cls.CONTRACT_ADDRESS,
            'AGENT_PRIVATE_KEY': cls.AGENT_PRIVATE_KEY,
            'WEATHER_API_KEY': cls.WEATHER_API_KEY,
            'WS_RPC_URL': cls.WS_RPC_URL,
            'HTTP_RPC_URL': cls.HTTP_RPC_URL,
        }

        missing = [key for key, value in required_vars.items() if not value]

        if missing:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing)}\n"
                f"Ensure all secrets are set in rofl.yaml and environment variables in compose.yaml"
            )

    @classmethod
    def log_config(cls, logger) -> None:
        """
        Log configuration for debugging (masks sensitive values).

        Args:
            logger: Logger instance to use for logging
        """
        logger.info("=" * 60)
        logger.info("ROFL AGENT CONFIGURATION")
        logger.info("=" * 60)
        logger.info(f"CONTRACT_ADDRESS:   {cls.CONTRACT_ADDRESS}")
        logger.info(f"AGENT_PRIVATE_KEY:  {'*' * 10}{cls.AGENT_PRIVATE_KEY[-4:] if cls.AGENT_PRIVATE_KEY else 'NOT SET'}")
        logger.info(f"WEATHER_API_KEY:    {'*' * 10}{cls.WEATHER_API_KEY[-4:] if cls.WEATHER_API_KEY else 'NOT SET'}")
        logger.info(f"WS_RPC_URL:         {cls.WS_RPC_URL}")
        logger.info(f"HTTP_RPC_URL:       {cls.HTTP_RPC_URL}")
        logger.info(f"LOG_LEVEL:          {cls.LOG_LEVEL}")
        logger.info("=" * 60)
