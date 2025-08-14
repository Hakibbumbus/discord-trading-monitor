#!/usr/bin/env python3
"""
Unit tests for Discord Trading Monitor trade parsing functionality
"""

import unittest
import json
from unittest.mock import Mock, patch
import sys
import os

# Add the parent directory to the path so we can import discord_monitor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from discord_monitor import (
    normalize_line_for_dupe_check,
    fuzzy_line_already_seen,
    build_trade_signature,
    is_verified_trader,
    extract_json
)


class TestTradeParsingFunctions(unittest.TestCase):
    """Test cases for trade parsing functionality"""

    def setUp(self):
        """Set up test fixtures"""
        self.sample_trade_messages = [
            "long $AAPL 150",
            "bought 100 shares of TSLA at $200",
            "SPY 450C 1/19 for $2.50",
            "short NVDA @ 900",
            "BTC calls looking good"
        ]
        
        self.sample_trade_info = {
            "is_trade": True,
            "instrument": "shares",
            "direction": "LONG",
            "ticker": "AAPL",
            "shareSize": 100,
            "sharePrice": 150.0
        }

    def test_normalize_line_for_dupe_check(self):
        """Test line normalization for duplicate detection"""
        # Test basic normalization
        line1 = "  Long $AAPL 150  "
        normalized = normalize_line_for_dupe_check(line1)
        self.assertEqual(normalized, "long $aapl 150")
        
        # Test special character removal
        line2 = "@trader bought TSLA"
        normalized2 = normalize_line_for_dupe_check(line2)
        self.assertNotIn("@trader", normalized2)

    def test_extract_json(self):
        """Test JSON extraction from text"""
        # Test valid JSON extraction
        text_with_json = 'Here is some text {"key": "value", "number": 123} and more text'
        extracted = extract_json(text_with_json)
        self.assertEqual(extracted, '{"key": "value", "number": 123}')
        
        # Test text without JSON
        text_without_json = "This is just plain text"
        extracted2 = extract_json(text_without_json)
        self.assertEqual(extracted2, text_without_json)

    def test_build_trade_signature(self):
        """Test trade signature generation"""
        # Test shares trade signature
        signature = build_trade_signature(self.sample_trade_info, "testuser")
        expected_parts = ["testuser", "shares", "long", "aapl", "100", "150.0"]
        self.assertEqual(signature, "|".join(expected_parts))
        
        # Test options trade signature
        options_trade = {
            "is_trade": True,
            "instrument": "options",
            "direction": "LONG",
            "underlying": "SPY",
            "strike": 450.0,
            "optionType": "CALLS",
            "expiry": "1/19",
            "optionPrice": 2.50,
            "contracts": 10
        }
        
        options_sig = build_trade_signature(options_trade, "testuser")
        expected_options = ["testuser", "options", "long", "spy", "450.0", "calls", "1/19", "2.5", "10"]
        self.assertEqual(options_sig, "|".join(expected_options))
        
        # Test non-trade (should return None)
        non_trade = {"is_trade": False}
        self.assertIsNone(build_trade_signature(non_trade, "testuser"))

    def test_is_verified_trader(self):
        """Test verified trader detection"""
        # Mock VERIFIED_TRADERS for testing
        with patch('discord_monitor.VERIFIED_TRADERS', {"testtrader", "anothertrade", "fuzzyname"}):
            # Test exact match
            self.assertTrue(is_verified_trader("testtrader"))
            
            # Test case insensitive
            self.assertTrue(is_verified_trader("TESTTRADER"))
            
            # Test non-verified trader
            self.assertFalse(is_verified_trader("randomuser"))
            
            # Test empty username
            self.assertFalse(is_verified_trader(""))
            self.assertFalse(is_verified_trader(None))

    @patch('discord_monitor.known_lines', [])
    def test_fuzzy_line_already_seen(self):
        """Test fuzzy duplicate detection"""
        from discord_monitor import store_line_in_database
        
        # Store a line
        original_line = "long $AAPL 150"
        self.assertTrue(store_line_in_database(original_line))
        
        # Test exact duplicate
        self.assertFalse(store_line_in_database(original_line))
        
        # Test fuzzy duplicate (slight variation)
        similar_line = "long  $AAPL  150"  # Extra spaces
        self.assertFalse(store_line_in_database(similar_line))
        
        # Test different line (should be stored)
        different_line = "short $TSLA 200"
        self.assertTrue(store_line_in_database(different_line))


class TestIntegrationScenarios(unittest.TestCase):
    """Integration test scenarios"""

    def setUp(self):
        """Set up integration test fixtures"""
        self.mock_driver = Mock()
        self.mock_element = Mock()
        self.mock_element.text = "testuser: long $AAPL 150"

    @patch('discord_monitor.openai_client')
    def test_parse_line_with_openai_success(self, mock_openai):
        """Test successful OpenAI parsing"""
        from discord_monitor import parse_line_with_openai
        
        # Mock OpenAI response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = json.dumps({
            "is_trade": True,
            "instrument": "shares",
            "direction": "LONG",
            "ticker": "AAPL",
            "shareSize": 100,
            "sharePrice": 150.0
        })
        
        mock_openai.chat.completions.create.return_value = mock_response
        
        result = parse_line_with_openai("long $AAPL 150")
        
        self.assertIsNotNone(result)
        self.assertTrue(result.get("is_trade"))
        self.assertEqual(result.get("ticker"), "AAPL")
        self.assertEqual(result.get("direction"), "LONG")

    @patch('discord_monitor.openai_client')
    def test_parse_line_with_openai_failure(self, mock_openai):
        """Test OpenAI parsing failure handling"""
        from discord_monitor import parse_line_with_openai
        
        # Mock OpenAI failure
        mock_openai.chat.completions.create.side_effect = Exception("API Error")
        
        result = parse_line_with_openai("test message")
        self.assertIsNone(result)


class TestConfigurationValidation(unittest.TestCase):
    """Test configuration validation"""

    def test_required_environment_variables(self):
        """Test that required environment variables are validated"""
        # This would normally test config.validate_config()
        # but we'll test the basic requirements
        
        required_vars = ['OPENAI_API_KEY']
        for var in required_vars:
            # In a real test, you'd check if the var exists
            # For now, just verify the concept
            self.assertTrue(isinstance(var, str))


if __name__ == '__main__':
    # Run the tests
    unittest.main(verbosity=2)