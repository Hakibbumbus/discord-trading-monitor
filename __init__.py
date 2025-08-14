"""
Discord Trading Monitor

A sophisticated Discord automation tool that monitors trading channels, 
parses trade messages using AI, and integrates with external APIs for 
seamless trade tracking and analysis.
"""

__version__ = "1.0.0"
__author__ = "Discord Trading Monitor Contributors"
__email__ = "your-email@example.com"
__license__ = "MIT"

from .discord_monitor import (
    start_discord_monitor,
    start_discord_monitor_thread,
    parse_line_with_openai,
    monitor_discord_chat,
)

from .discord_monitor_extensions import (
    save_discord_cookies,
    load_discord_cookies,
    create_chrome_driver,
    get_enhanced_chrome_options,
)

from .config import (
    VERIFIED_TRADERS,
    PORTFOLIO_API_URL,
    TRADE_FUZZY_THRESHOLD,
    validate_config,
)

__all__ = [
    # Main functions
    "start_discord_monitor",
    "start_discord_monitor_thread",
    "parse_line_with_openai", 
    "monitor_discord_chat",
    
    # Browser utilities
    "save_discord_cookies",
    "load_discord_cookies",
    "create_chrome_driver",
    "get_enhanced_chrome_options",
    
    # Configuration
    "VERIFIED_TRADERS",
    "PORTFOLIO_API_URL", 
    "TRADE_FUZZY_THRESHOLD",
    "validate_config",
]