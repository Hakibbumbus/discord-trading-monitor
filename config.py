"""
Discord Trading Monitor Configuration
"""

import os
from typing import Set

# Try to load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not installed, will use environment variables directly

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY environment variable is required")

# API Configuration
PORTFOLIO_API_URL = os.getenv("PORTFOLIO_API_URL", "http://localhost:5000/api/discord_trade")

# Monitoring Configuration
TRADE_FUZZY_THRESHOLD = int(os.getenv("TRADE_FUZZY_THRESHOLD", "90"))
PRICE_CACHE_TTL = int(os.getenv("PRICE_CACHE_TTL", "30"))

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "discord_monitor.log")

# Discord Configuration
DISCORD_COOKIES_FILE = os.getenv("DISCORD_COOKIES_FILE", "discord_cookies.json")

# Verified Traders - Add your trusted trading sources here
VERIFIED_TRADERS: Set[str] = {
    "leebero",
    "reeks", 
    "neothedreamer2020",
    "*hariseldon*",
    "lilsgymdan",
    "izzygman", 
    "prophet",
    "Isidore",
    "admin",
    "hubba bubba",
    # Add your trusted traders here
    # "your_trader_username",
}

# Chrome Options for different environments
CHROME_OPTIONS = {
    "headless": os.getenv("CHROME_HEADLESS", "false").lower() == "true",
    "disable_gpu": os.getenv("CHROME_DISABLE_GPU", "true").lower() == "true",
    "no_sandbox": os.getenv("CHROME_NO_SANDBOX", "true").lower() == "true",
    "disable_dev_shm_usage": os.getenv("CHROME_DISABLE_DEV_SHM", "true").lower() == "true",
    "window_size": os.getenv("CHROME_WINDOW_SIZE", "1920,1080"),
}

# Rate Limiting
MAX_REQUESTS_PER_MINUTE = int(os.getenv("MAX_REQUESTS_PER_MINUTE", "60"))
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))

# Cache Settings
MAX_KNOWN_LINES = int(os.getenv("MAX_KNOWN_LINES", "1000"))
MAX_TRADE_SIGNATURES = int(os.getenv("MAX_TRADE_SIGNATURES", "5000"))

# Monitoring Settings
MONITORING_INTERVAL = int(os.getenv("MONITORING_INTERVAL", "5"))
HEARTBEAT_INTERVAL = int(os.getenv("HEARTBEAT_INTERVAL", "60"))

# Error Handling
MAX_CONSECUTIVE_ERRORS = int(os.getenv("MAX_CONSECUTIVE_ERRORS", "10"))
RETRY_DELAY = int(os.getenv("RETRY_DELAY", "5"))

def validate_config():
    """Validate configuration settings"""
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY is required")
    
    if TRADE_FUZZY_THRESHOLD < 0 or TRADE_FUZZY_THRESHOLD > 100:
        raise ValueError("TRADE_FUZZY_THRESHOLD must be between 0 and 100")
    
    if not VERIFIED_TRADERS:
        print("Warning: No verified traders configured. All messages will be ignored.")
    
    print(f"Configuration loaded successfully:")
    print(f"  - Verified traders: {len(VERIFIED_TRADERS)}")
    print(f"  - API endpoint: {PORTFOLIO_API_URL}")
    print(f"  - Fuzzy threshold: {TRADE_FUZZY_THRESHOLD}%")
    print(f"  - Cache TTL: {PRICE_CACHE_TTL}s")

if __name__ == "__main__":
    validate_config()