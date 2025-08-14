"""
Discord Monitor Extensions
Provides enhanced browser automation utilities for Discord session management
"""

import time
import json
import os
import pickle
import tempfile
from selenium.webdriver.chrome.options import Options


def save_discord_cookies(driver):
    """Save Discord cookies to enable faster reconnection"""
    try:
        # Get cookies from the current session
        cookies = driver.get_cookies()
        
        # Save to both a JSON file (for manual inspection) and a pickle file (for reliable restoration)
        with open('discord_cookies.json', 'w') as f:
            json.dump(cookies, f)
        
        with open('discord_cookies.pkl', 'wb') as f:
            pickle.dump(cookies, f)
            
        # Save to session file for external applications to access
        session_data = {
            'save_enabled': True,
            'timestamp': time.time(),
            'cookies': cookies
        }
        
        with open('discord_session.json', 'w') as f:
            json.dump(session_data, f)
            
        print("Discord cookies saved successfully")
        return True
    except Exception as e:
        print(f"Error saving Discord cookies: {e}")
        return False


def load_discord_cookies(driver):
    """Load Discord cookies to enable faster reconnection"""
    try:
        # Check for cookie file
        cookie_file = os.environ.get('DISCORD_COOKIES_FILE')
        if cookie_file and os.path.exists(cookie_file):
            # Load from temporary file
            with open(cookie_file, 'r') as f:
                cookies = json.load(f)
        elif os.path.exists('discord_cookies.pkl'):
            # Load from pickle file (more reliable)
            with open('discord_cookies.pkl', 'rb') as f:
                cookies = pickle.load(f)
        elif os.path.exists('discord_cookies.json'):
            # Load from JSON file
            with open('discord_cookies.json', 'r') as f:
                cookies = json.load(f)
        else:
            print("No Discord cookies found")
            return False
        
        # Ensure we're on Discord domain first
        current_url = driver.current_url
        if not current_url.startswith('https://discord.com'):
            driver.get('https://discord.com')
            time.sleep(2)
        
        # Add cookies to the browser
        for cookie in cookies:
            try:
                driver.add_cookie(cookie)
            except Exception as e:
                print(f"Error adding cookie: {e}")
        
        print("Discord cookies loaded successfully")
        
        # Refresh the page
        driver.refresh()
        time.sleep(3)
        
        # Check if we're logged in
        if 'login' not in driver.current_url:
            print("Successfully logged in using cookies")
            return True
        else:
            print("Cookie login failed, normal login required")
            return False
    except Exception as e:
        print(f"Error loading Discord cookies: {e}")
        return False


def get_enhanced_chrome_options():
    """Get enhanced Chrome options for better stability"""
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    
    # Add user data directory for persistence
    user_data_dir = os.path.join(tempfile.gettempdir(), 'discord_selenium')
    os.makedirs(user_data_dir, exist_ok=True)
    chrome_options.add_argument(f"--user-data-dir={user_data_dir}")
    
    # Additional options for stability
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--disable-notifications")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    return chrome_options


def create_chrome_driver():
    """Create and configure a Chrome WebDriver instance"""
    from selenium import webdriver
    from webdriver_manager.chrome import ChromeDriverManager
    from selenium.webdriver.chrome.service import Service
    
    # Get enhanced options
    chrome_options = get_enhanced_chrome_options()
    
    # Set up Chrome service with automatic driver management
    service = Service(ChromeDriverManager().install())
    
    # Create driver
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    # Set implicit wait timeout
    driver.implicitly_wait(10)
    
    return driver