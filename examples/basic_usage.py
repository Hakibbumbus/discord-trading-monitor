#!/usr/bin/env python3
"""
Basic usage example for Discord Trading Monitor
"""

import sys
import os

# Add the parent directory to the path so we can import discord_monitor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from discord_monitor import start_discord_monitor

def main():
    """Basic usage example"""
    print("🚀 Starting Discord Trading Monitor - Basic Example")
    print("This will:")
    print("  1. Open a Chrome browser window")
    print("  2. Navigate to Discord") 
    print("  3. Prompt you to log in (first time)")
    print("  4. Ask you to navigate to your trading channel")
    print("  5. Begin monitoring for trade messages")
    print()
    print("Press Ctrl+C to stop monitoring")
    print("Press 'c' + Enter to change channels while monitoring")
    print()
    
    try:
        # Start the monitor with default settings
        start_discord_monitor()
    except KeyboardInterrupt:
        print("\n✅ Monitor stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()