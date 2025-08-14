#!/usr/bin/env python3
"""
Discord Trading Monitor

A sophisticated Discord automation tool that monitors trading channels, 
parses trade messages using AI, and integrates with external APIs for 
seamless trade tracking and analysis.
"""

import time
import re
import os
import sys
import json
import threading
import hashlib
from datetime import datetime
from rapidfuzz import fuzz
import requests
from discord_monitor_extensions import (
    save_discord_cookies, 
    load_discord_cookies, 
    create_chrome_driver
)

# Selenium imports for browser automation
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException

# OpenAI client
from openai import OpenAI

# Load configuration
try:
    from config import (
        OPENAI_API_KEY, VERIFIED_TRADERS, PORTFOLIO_API_URL,
        TRADE_FUZZY_THRESHOLD, MONITORING_INTERVAL, MAX_CONSECUTIVE_ERRORS
    )
    config_loaded = True
except ImportError:
    # Fallback configuration if config.py not found
    print("Warning: config.py not found, using fallback configuration")
    from dotenv import load_dotenv
    load_dotenv()
    
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    PORTFOLIO_API_URL = os.getenv("PORTFOLIO_API_URL", "http://localhost:5000/api/discord_trade")
    TRADE_FUZZY_THRESHOLD = int(os.getenv("TRADE_FUZZY_THRESHOLD", "90"))
    MONITORING_INTERVAL = int(os.getenv("MONITORING_INTERVAL", "5"))
    MAX_CONSECUTIVE_ERRORS = int(os.getenv("MAX_CONSECUTIVE_ERRORS", "10"))
    
    VERIFIED_TRADERS = {
        "leebero", "reeks", "neothedreamer2020", "*hariseldon*",
        "lilsgymdan", "izzygman", "prophet", "Isidore", "admin", "hubba bubba"
    }
    config_loaded = False

# Global variables for tracking
current_channel = {
    "name": "Not connected",
    "guild": "",
    "last_updated": ""
}

# Duplicate Detection
known_lines = []                # Cache for seen message content
known_trade_signatures = set()  # Cache for trade signatures

# Validation
if not OPENAI_API_KEY:
    print("[Error] Missing OPENAI_API_KEY. Please set it in your environment or .env file.")
    sys.exit(1)

# Initialize OpenAI client
openai_client = OpenAI(api_key=OPENAI_API_KEY)

print(f"Monitoring for trades from VERIFIED_TRADERS: {', '.join(VERIFIED_TRADERS)}")


def extract_json(text):
    """Extracts JSON from the text response if present."""
    match = re.search(r"\\{.*\\}", text, re.DOTALL)
    return match.group(0) if match else text


def parse_line_with_openai(line):
    """
    Uses GPT to parse a potential trade message.
    Returns a dictionary with the trade structure.
    """
    prompt = f\"\"\"
You are a helpful AI that interprets day-trading messages. The user might post an options or shares trade.
Please detect if it's a trade and return a JSON with the following structure exactly:

- "is_trade": (true or false)
- If it's a trade:
  - "instrument": "shares" or "options"
  - "direction": "LONG" or "SHORT"
  - For options:
      "underlying": (e.g. "SPY")
      "strike": (float or 0.0)
      "optionType": "CALLS" or "PUTS"
      "expiry": (string if found, else "")
      "optionPrice": (float or 0.0)
      "contracts": (int or 0)
  - For shares:
      "ticker": (e.g. "AAPL")
      "shareSize": (int or 0)
      "sharePrice": (float or 0.0)

Be generous with trade detection. If there's any ticker symbol (like AAPL, TSLA, NVDA) with words like "buy", "sell", "long", "short" nearby, consider it a trade. Default to shares if not explicitly options.

Message: "{line}"

Respond in valid JSON only.
\"\"\"
    try:
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful AI."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            temperature=0
        )
        raw_content = response.choices[0].message.content.strip()
        json_content = extract_json(raw_content)
        return json.loads(json_content)
    except Exception as e:
        print(f"[OpenAI Error] {e}")
        return None


def normalize_line_for_dupe_check(line):
    """Normalize line for duplicate detection"""
    line = line.encode('ascii', errors='ignore').decode('ascii', errors='ignore')
    line = re.sub(r'[©@]\\s*\\S+', '', line)
    line = re.sub(r'\\s+', ' ', line)
    return line.strip().lower()


def fuzzy_line_already_seen(new_line):
    """Check if a line has been seen before using fuzzy matching"""
    new_line_norm = normalize_line_for_dupe_check(new_line)
    return any(
        fuzz.ratio(new_line_norm, normalize_line_for_dupe_check(old_line)) >= TRADE_FUZZY_THRESHOLD
        for old_line in known_lines
    )


def store_line_in_database(line):
    """Store line in local cache if not duplicate"""
    if not fuzzy_line_already_seen(line):
        known_lines.append(line)
        # Limit cache size to prevent memory issues
        if len(known_lines) > 1000:
            known_lines.pop(0)
        return True
    return False


def build_trade_signature(trade_info, user):
    """Build unique signature for trade deduplication"""
    if not trade_info or not trade_info.get("is_trade"):
        return None
    user_lower = user.lower()
    instrument = trade_info.get("instrument", "").lower()
    direction = trade_info.get("direction", "").lower()
    parts = [user_lower, instrument, direction]
    if instrument == "options":
        parts.extend([
            trade_info.get("underlying", "").lower(),
            str(trade_info.get("strike", 0.0)),
            trade_info.get("optionType", "").lower(),
            trade_info.get("expiry", "").lower(),
            str(trade_info.get("optionPrice", 0.0)),
            str(trade_info.get("contracts", 0))
        ])
    else:
        parts.extend([
            trade_info.get("ticker", "").lower(),
            str(trade_info.get("shareSize", 0)),
            str(trade_info.get("sharePrice", 0.0))
        ])
    return "|".join(parts)


def send_trade_to_portfolio_app(trade_info, raw_line, username):
    """Send the parsed trade to the portfolio app's API endpoint."""
    # Don't send if not a valid trade
    if not trade_info or not trade_info.get("is_trade"):
        return False
    
    # Check for duplicate
    signature = build_trade_signature(trade_info, username)
    if signature in known_trade_signatures:
        print(f"Duplicate trade signature detected: {signature}")
        return False
    
    # Add to known signatures
    known_trade_signatures.add(signature)
    
    # Prepare payload for portfolio app
    payload = {
        "username": username,
        "content": raw_line,
        "trade_info": trade_info,
        "timestamp_scraped": datetime.now().isoformat()
    }
    
    try:
        # Send the trade data to the portfolio app
        print(f"Sending trade to portfolio app: {json.dumps(payload, indent=2)}")
        response = requests.post(
            PORTFOLIO_API_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        
        if response.status_code == 200:
            print(f"Successfully sent trade from {username} to portfolio app")
            return True
        else:
            print(f"Error sending trade to portfolio app: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"Exception sending trade to portfolio app: {e}")
        return False


def get_discord_messages(driver):
    """Extract messages from the Discord UI using Selenium with enhanced error handling."""
    messages = []
    try:
        # Wait for messages to load
        try:
            WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.XPATH, "//main//ol/li"))
            )
        except Exception as e:
            print(f"Waiting for messages to load: {e}")
            # Try alternative selectors if the main one fails
            try:
                selectors = [
                    "//div[@role='log']/div",  # Newer Discord UI
                    "//div[contains(@class, 'message')]",  # Generic message class
                    "//div[contains(@class, 'chat')]/div"  # Chat container
                ]
                
                for selector in selectors:
                    try:
                        elements = driver.find_elements(By.XPATH, selector)
                        if elements:
                            print(f"Found alternative message elements using: {selector}")
                            break
                    except Exception:
                        continue
            except Exception:
                print("Could not find messages with alternative selectors")
                return []
        
        # First try the standard selector
        li_elements = []
        try:
            li_elements = driver.find_elements(By.XPATH, "//main//ol/li")
        except Exception as e:
            print(f"Error with standard selector: {e}")
        
        # If that doesn't work, try alternative approaches
        if not li_elements:
            print("Standard message selector didn't return results, trying alternatives...")
            try:
                li_elements = driver.find_elements(By.XPATH, "//div[contains(@class, 'message')]")
            except Exception as e:
                print(f"Error with alternative selector: {e}")
        
        print(f"Found {len(li_elements)} message elements in the DOM")
        
        # Process each message element with robust error handling
        for li in li_elements:
            try:
                # Try multiple methods to extract username
                username = ""
                username_selectors = [
                    ".//h3/span[1]/span",  # Standard
                    ".//div[contains(@class, 'username')]", # Alternative 1
                    ".//span[contains(@class, 'username')]", # Alternative 2
                    ".//h3/span"  # Simplified
                ]
                
                for selector in username_selectors:
                    try:
                        elem = li.find_element(By.XPATH, selector)
                        if elem and elem.text.strip():
                            username = elem.text.strip()
                            break
                    except StaleElementReferenceException:
                        print("Stale reference when getting username, skipping")
                        break
                    except Exception:
                        continue
                
                # If username extraction failed due to stale element, skip this message
                if not username:
                    continue
                
                # Try multiple methods to extract content with explicit stale element handling
                content = ""
                content_selectors = [
                    ".//div[contains(@class, 'markup')]",  # Standard
                    ".//div[contains(@class, 'content')]", # Alternative 1
                    ".//div[contains(@class, 'message-content')]", # Alternative 2
                    ".//div[last()]"  # Last div as fallback
                ]
                
                for selector in content_selectors:
                    try:
                        content_elems = li.find_elements(By.XPATH, selector)
                        parts = [elem.text.strip() for elem in content_elems if elem.text.strip()]
                        if parts:
                            content = "  |  ".join(parts)
                            break
                    except StaleElementReferenceException:
                        print("Stale reference when getting content, trying next selector")
                        continue
                    except Exception:
                        continue
                
                # Only append if we got both username and content
                if username and content:
                    messages.append({
                        "username": username,
                        "content": content,
                        "timestamp": datetime.now()
                    })
            except StaleElementReferenceException:
                print("Stale element reference for message, skipping")
                continue
            except Exception as e:
                print(f"Error processing message: {e}")
                continue
    except Exception as e:
        print(f"Error extracting messages: {e}")
    
    return messages


def key_pressed():
    """Returns a pressed key (lowercase) on Windows or Unix, or None if no key is pressed."""
    try:
        import msvcrt
        if msvcrt.kbhit():
            return msvcrt.getch().decode("utf-8").lower()
        return None
    except ImportError:
        import sys, select
        dr, _, _ = select.select([sys.stdin], [], [], 0)
        if dr:
            return sys.stdin.read(1).lower()
        return None


def get_current_discord_channel(driver):
    """Extract the current channel name from the Discord UI"""
    try:
        # Try to extract channel name from Discord UI
        channel_element = driver.find_element(By.XPATH, "//h1[contains(@class, 'title') or contains(@class, 'header')]")
        channel_name = "Not detected"
        guild_name = "Unknown Server"
        
        if channel_element:
            channel_name = channel_element.text.strip()
            
            # Try multiple selectors for guild/server name
            guild_selectors = [
                "//div[contains(@class, 'guild') and contains(@class, 'name')]",
                "//h2[contains(@class, 'name')]",
                "//nav//div[contains(@class, 'name')]",
                "//div[contains(@class, 'header')]/div[contains(@class, 'name')]",
                "//h1/parent::*/parent::*/div[contains(@class, 'name')]"
            ]
            
            for selector in guild_selectors:
                try:
                    guild_element = driver.find_element(By.XPATH, selector)
                    if guild_element and guild_element.text.strip():
                        guild_name = guild_element.text.strip()
                        print(f"Found guild name '{guild_name}' using selector: {selector}")
                        break
                except Exception:
                    continue
            
            # If no guild name found, try to extract from URL
            if guild_name == "Unknown Server":
                try:
                    current_url = driver.current_url
                    if "/channels/" in current_url:
                        parts = current_url.split("/channels/")
                        if len(parts) > 1 and parts[1]:
                            server_parts = parts[1].split("/")
                            if len(server_parts) > 0:
                                guild_name = f"Server ID: {server_parts[0]}"
                                print(f"Extracted guild ID from URL: {guild_name}")
                except Exception as e:
                    print(f"Error extracting guild from URL: {e}")
            
            # Update our local tracking
            current_channel["name"] = channel_name
            current_channel["guild"] = guild_name
            current_channel["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            return channel_name
    except Exception as e:
        print(f"Error getting current channel: {e}")
    
    return current_channel["name"]


def is_verified_trader(username):
    """
    Check if a trader is verified using fuzzy matching to account for
    slight variations in username formatting
    """
    if not username:
        return False
        
    username_lower = username.lower()
    
    # Direct match first (faster)
    if username_lower in VERIFIED_TRADERS:
        return True
        
    # Check for fuzzy matches with all verified traders
    for verified in VERIFIED_TRADERS:
        # Use a high threshold for username matching to avoid false positives
        if fuzz.ratio(username_lower, verified.lower()) > 90:
            print(f"Fuzzy match found: '{username}' matches verified trader '{verified}'")
            return True
            
    return False


def monitor_discord_chat(driver, interval=None):
    """
    Monitors Discord chat with improved channel management and error handling
    """
    if interval is None:
        interval = MONITORING_INTERVAL
        
    print("Monitoring Discord chat. Press 'c' then Enter at any time to change channel.")
    print(f"Will send trades to: {PORTFOLIO_API_URL}")
    
    # Initial channel detection
    get_current_discord_channel(driver)
    
    # Seed known messages so old messages are ignored.
    try:
        print("Loading initial messages...")
        initial_msgs = get_discord_messages(driver)
        print(f"Found {len(initial_msgs)} initial messages")
        
        for msg in initial_msgs:
            store_line_in_database(msg["content"])
    except Exception as e:
        print(f"Error seeding initial messages: {e}")
        known_lines.clear()
    
    # Main monitoring loop
    iteration = 0
    consecutive_errors = 0
    while True:
        try:
            # Print a periodic heartbeat message
            iteration += 1
            if iteration % 12 == 0:  # Every ~60 seconds (with 5 second interval)
                print(f"Discord monitor is running. Timestamp: {datetime.now().strftime('%H:%M:%S')}")
                get_current_discord_channel(driver)
            
            # Check for keyboard channel change request
            key = key_pressed()
            if key == 'c':
                input("Channel change: Navigate to the new channel and press Enter to continue...")
                known_lines.clear()
                known_trade_signatures.clear()
                get_current_discord_channel(driver)
                consecutive_errors = 0
                print("Channel changed. Monitoring chat...")
                continue

            # Get new messages with timing information
            start_time = time.time()
            print(f"Checking for new messages at {datetime.now().strftime('%H:%M:%S')}")
            new_messages = get_discord_messages(driver)
            elapsed = time.time() - start_time
            print(f"Found {len(new_messages)} message(s) in {elapsed:.2f} seconds")
            
            # Reset error counter on successful message check
            consecutive_errors = 0
            
            # Process messages
            for msg in new_messages:
                if not msg.get("content") or not store_line_in_database(msg["content"]):
                    continue  # Skip duplicate or empty messages
                
                current_time = datetime.now().strftime("%H:%M:%S")
                username = msg["username"] if msg["username"] else "Unknown User"
                print(f"{current_time} - {username}: {msg['content']}")

                # Process only messages from verified traders that appear to contain stock symbols
                if is_verified_trader(username):
                    if ("$" in msg["content"] or re.search(r'\\b[A-Z]{2,5}\\b', msg["content"])):
                        print(f"Potential trade detected from verified trader: {username}")
                        parsed = parse_line_with_openai(msg["content"])
                        
                        if parsed and parsed.get("is_trade"):
                            # Send to portfolio app API
                            success = send_trade_to_portfolio_app(parsed, msg["content"], username)
                            if success:
                                print(f"Trade detected and sent to portfolio app: {username} - {msg['content']}")
                            else:
                                print(f"Failed to send trade to portfolio app")
                    else:
                        print(f"Message from verified trader {username} doesn't appear to contain stock symbols")
                else:
                    print(f"User '{username}' is not in the verified traders list. Skipping message.")
                    
        except KeyboardInterrupt:
            print("Monitoring stopped by user (Ctrl+C)")
            break
        except StaleElementReferenceException:
            consecutive_errors += 1
            print(f"Stale element reference error (#{consecutive_errors}). Refreshing page...")
            
            if consecutive_errors >= 5:
                try:
                    driver.refresh()
                    print("Page refreshed. Waiting for Discord to load...")
                    time.sleep(10)
                    known_lines.clear()
                    known_trade_signatures.clear()
                    consecutive_errors = 0
                except Exception as refresh_error:
                    print(f"Error refreshing page: {refresh_error}")
        except Exception as e:
            consecutive_errors += 1
            print(f"Error in monitoring loop (#{consecutive_errors}): {e}")
            
            if consecutive_errors >= MAX_CONSECUTIVE_ERRORS:
                print("Too many consecutive errors. Restarting browser...")
                try:
                    current_url = driver.current_url
                    driver.get("about:blank")
                    time.sleep(3)
                    driver.get(current_url)
                    time.sleep(10)
                    known_lines.clear()
                    known_trade_signatures.clear()
                    consecutive_errors = 0
                except Exception as restart_error:
                    print(f"Error restarting browser: {restart_error}")
        
        # Sleep before next check
        time.sleep(interval)


def start_discord_monitor():
    """Initialize and start the Discord monitor in a new browser window."""
    print("🚀 Starting Discord Trading Monitor")
    print(f"📊 Monitoring {len(VERIFIED_TRADERS)} verified traders")
    print(f"🎯 API endpoint: {PORTFOLIO_API_URL}")
    
    # Create Chrome driver
    driver = create_chrome_driver()
    
    # Go to Discord login page
    discord_channel_url = "https://discord.com/channels/@me"
    driver.get(discord_channel_url)
    
    # Try to load cookies for faster login
    cookie_login_success = load_discord_cookies(driver)
    
    if not cookie_login_success:
        print("Please log in to Discord in the opened browser window.")
        print("Then navigate to the desired channel with trade messages.")
        input("Press Enter when you're ready to start monitoring...")
    else:
        print("Logged in using saved cookies.")
        print("If you need to change channels, please do so now.")
        print("Monitoring will start in 5 seconds...")
        time.sleep(5)
    
    try:
        # Save cookies after login for next time
        save_discord_cookies(driver)
        
        # Begin monitoring
        monitor_discord_chat(driver, interval=MONITORING_INTERVAL)
    except KeyboardInterrupt:
        print("Discord monitoring stopped by user.")
    except Exception as e:
        print(f"Error in Discord monitor: {e}")
    finally:
        # Always save cookies before exiting
        save_discord_cookies(driver)
        driver.quit()


def start_discord_monitor_thread():
    """Start the Discord monitor in a separate thread."""
    thread = threading.Thread(target=start_discord_monitor, daemon=True)
    thread.start()
    return thread


def main():
    """Main entry point"""
    # Check for command-line arguments
    if len(sys.argv) > 1:
        global PORTFOLIO_API_URL
        PORTFOLIO_API_URL = sys.argv[1]
        print(f"Using custom API URL: {PORTFOLIO_API_URL}")
    
    # Start monitoring
    start_discord_monitor()


# If running as a standalone script
if __name__ == "__main__":
    main()