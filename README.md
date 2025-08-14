# 📈 Discord Trading Monitor

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--3.5--turbo-green.svg)](https://openai.com/)

A sophisticated Discord automation tool that monitors trading channels, parses trade messages using AI, and integrates with external APIs for seamless trade tracking and analysis.

## ✨ Features

- **🤖 Intelligent Trade Detection**: Uses OpenAI GPT-3.5-turbo to parse and understand trading messages
- **🔍 Smart Duplicate Prevention**: Advanced fuzzy matching to prevent duplicate trade alerts
- **⚡ Real-time Monitoring**: Live Discord message monitoring with Selenium WebDriver
- **🎯 Verified Trader Support**: Configurable whitelist of trusted trading sources
- **🔄 Session Management**: Persistent Discord login with cookie support
- **📊 Trade Analytics**: Comprehensive trade data extraction for stocks and options
- **🔌 API Integration**: RESTful API endpoints for external system integration
- **💾 Persistent Storage**: Built-in caching and signature-based deduplication

## 🛠️ Technology Stack

- **Python 3.8+** - Core application
- **Selenium WebDriver** - Discord browser automation  
- **OpenAI API** - Natural language processing for trade detection
- **RapidFuzz** - Fuzzy string matching for duplicate detection
- **Requests** - HTTP client for API communication
- **Chrome/Chromium** - Required browser for Discord automation

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8 or higher**
2. **Chrome or Chromium browser**
3. **ChromeDriver** (automatically managed by Selenium)
4. **OpenAI API key**

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/discord-trading-monitor.git
   cd discord-trading-monitor
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   # Create a .env file or set environment variables
   export OPENAI_API_KEY="your-openai-api-key-here"
   ```

4. **Configure verified traders** (Optional)
   ```python
   # Edit config.py to add your trusted traders
   VERIFIED_TRADERS = {
       "trader1",
       "trader2", 
       "your_trusted_source"
   }
   ```

### Basic Usage

```bash
# Run as standalone monitor
python discord_monitor.py

# Run with custom API endpoint
python discord_monitor.py http://your-api-endpoint.com/trades
```

## 📋 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | Your OpenAI API key for trade parsing | ✅ Yes |
| `DISCORD_COOKIES_FILE` | Path to Discord cookies file | ❌ No |

### Verified Traders Configuration

Edit the `VERIFIED_TRADERS` set in `discord_monitor.py`:

```python
VERIFIED_TRADERS = {
    "leebero",
    "reeks", 
    "neothedreamer2020",
    "*hariseldon*",
    "your_trader_username"
}
```

## 🔧 API Integration

The monitor can send trade data to external APIs via HTTP POST requests:

### Trade Data Format

```json
{
    "username": "trader_name",
    "content": "long $AAPL 150",
    "trade_info": {
        "is_trade": true,
        "instrument": "shares",
        "direction": "LONG",
        "ticker": "AAPL",
        "shareSize": 100,
        "sharePrice": 150.0
    },
    "timestamp_scraped": "2024-01-15T10:30:00Z"
}
```

### Options Trade Example

```json
{
    "username": "options_trader",
    "content": "SPY 450C 1/19 for $2.50",
    "trade_info": {
        "is_trade": true,
        "instrument": "options",
        "direction": "LONG",
        "underlying": "SPY",
        "strike": 450.0,
        "optionType": "CALLS",
        "expiry": "1/19",
        "optionPrice": 2.50,
        "contracts": 1
    }
}
```

## 🎮 Interactive Usage

Once running, the monitor provides several interactive commands:

- **Press 'c' + Enter**: Change Discord channel
- **Ctrl+C**: Stop monitoring gracefully

The monitor will:
1. Open a Chrome browser window to Discord
2. Prompt for login (first time only)
3. Ask you to navigate to your desired trading channel
4. Begin monitoring for trade messages

## 🔍 How It Works

### 1. Message Detection
- Monitors Discord chat using Selenium WebDriver
- Extracts messages in real-time from verified traders
- Filters messages containing stock symbols or trading keywords

### 2. AI-Powered Parsing
- Sends potential trade messages to OpenAI GPT-3.5-turbo
- Extracts structured trade data (ticker, direction, size, etc.)
- Supports both stock shares and options contracts

### 3. Duplicate Prevention
- Generates unique signatures for each trade
- Uses fuzzy string matching to catch near-duplicates
- Maintains in-memory cache for fast duplicate detection

### 4. Data Export
- Sends parsed trade data to configured API endpoints
- Handles HTTP timeouts and connection errors gracefully
- Provides detailed logging for debugging

## 📁 Project Structure

```
discord-trading-monitor/
├── discord_monitor.py              # Main monitoring script
├── discord_monitor_extensions.py   # Chrome/session utilities
├── config.py                      # Configuration settings
├── examples/                      # Usage examples
│   ├── basic_usage.py
│   └── api_integration.py
├── tests/                         # Unit tests
├── docs/                          # Documentation
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment template
├── .gitignore                     # Git ignore rules
└── README.md                      # This file
```

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
python -m pytest tests/

# Run with coverage
python -m pytest tests/ --cov=discord_monitor

# Run specific test
python -m pytest tests/test_trade_parsing.py
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Setup

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Install development dependencies: `pip install -r requirements-dev.txt`
4. Make your changes and add tests
5. Run tests: `python -m pytest`
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This tool is for educational and informational purposes only. Always verify trading information independently and use proper risk management. The authors are not responsible for any trading losses.

## 🙋‍♂️ Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/discord-trading-monitor/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/discord-trading-monitor/discussions)
- **Email**: your-email@example.com

## 🔮 Roadmap

- [ ] Multi-channel monitoring support
- [ ] WebSocket-based Discord integration
- [ ] Advanced trade analytics dashboard
- [ ] Machine learning-based trade sentiment analysis
- [ ] Slack/Telegram integration
- [ ] Portfolio tracking integration
- [ ] Real-time notification system

---

⭐ **Star this repository if you find it helpful!**

Made with ❤️ by the trading automation community