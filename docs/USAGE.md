# Usage Guide

This guide covers how to use the Discord Trading Monitor effectively.

## Quick Start

### 1. Basic Usage

```bash
# Start the monitor with default settings
python discord_monitor.py

# Start with custom API endpoint
python discord_monitor.py http://your-api-endpoint.com/trades
```

### 2. First Run

When you run the monitor for the first time:

1. **Chrome Browser Opens**: A new Chrome window will open automatically
2. **Discord Login**: Log in to Discord if you haven't already
3. **Navigate to Channel**: Go to your desired trading channel
4. **Start Monitoring**: Press Enter when ready to begin monitoring

### 3. Interactive Commands

While monitoring, you can use these commands:

- **Press 'c' + Enter**: Change Discord channel
- **Ctrl+C**: Stop monitoring gracefully

## Configuration

### Verified Traders

The monitor only processes messages from verified traders. Configure them in `config.py`:

```python
VERIFIED_TRADERS = {
    "trader1",
    "trader2", 
    "your_trusted_source",
}
```

### Environment Variables

Key configuration options in `.env`:

```env
# Required
OPENAI_API_KEY=your_key_here

# Optional - API endpoint for trade data
PORTFOLIO_API_URL=http://localhost:5000/api/discord_trade

# Optional - Fuzzy matching threshold (0-100)
TRADE_FUZZY_THRESHOLD=90

# Optional - Message check interval in seconds  
MONITORING_INTERVAL=5

# Optional - Maximum consecutive errors before restart
MAX_CONSECUTIVE_ERRORS=10
```

## Understanding Trade Detection

### What Gets Detected

The monitor looks for messages that contain:

1. **Stock Symbols**: `$AAPL`, `TSLA`, `NVDA`, etc.
2. **Trading Keywords**: "buy", "sell", "long", "short", "calls", "puts"
3. **From Verified Traders**: Only messages from your configured traders

### Trade Message Examples

#### Stock Shares
```
"long $AAPL 150"          → Detected as LONG AAPL shares
"bought 100 TSLA at $200" → Detected as LONG TSLA shares  
"short NVDA @ 900"        → Detected as SHORT NVDA shares
```

#### Options
```
"SPY 450C 1/19 for $2.50"     → Detected as SPY calls
"AAPL 150P 2/16 @ $5.00"      → Detected as AAPL puts
"QQQ calls looking good"       → Detected as QQQ calls
```

### AI Parsing

The monitor uses OpenAI GPT-3.5-turbo to parse messages and extract:

- **Trade Type**: Shares or Options
- **Direction**: LONG or SHORT  
- **Symbol**: Stock ticker
- **Quantity**: Number of shares/contracts
- **Price**: Entry price (if mentioned)
- **Options Details**: Strike, expiry, type (calls/puts)

## API Integration

### Receiving Trade Data

The monitor sends parsed trades to your API endpoint via HTTP POST:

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

### Example API Handler

```python
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/api/discord_trade', methods=['POST'])
def handle_trade():
    data = request.get_json()
    
    username = data.get("username")
    trade_info = data.get("trade_info", {})
    
    print(f"Trade from {username}: {trade_info}")
    
    # Your trade processing logic here
    # - Store in database
    # - Send notifications  
    # - Execute trades
    # - Update portfolio
    
    return jsonify({"status": "success"})

if __name__ == '__main__':
    app.run(port=5000)
```

## Advanced Features

### Session Management

The monitor automatically saves Discord login cookies for faster subsequent logins:

- **First Run**: Manual login required
- **Subsequent Runs**: Automatic login using saved cookies
- **Cookie Files**: `discord_cookies.json`, `discord_cookies.pkl`

### Duplicate Prevention

Built-in duplicate detection using multiple methods:

1. **Exact Matching**: Identical messages are ignored
2. **Fuzzy Matching**: Similar messages (typos, spacing) are detected
3. **Trade Signatures**: Unique fingerprints prevent duplicate trades
4. **Time-based**: Recent duplicate messages are filtered

### Error Handling

Robust error handling for common issues:

- **Stale Elements**: Automatic page refresh when Discord UI changes
- **Network Errors**: Retry logic for API calls
- **Browser Crashes**: Automatic browser restart
- **Rate Limiting**: Intelligent delays to avoid Discord rate limits

## Monitoring and Logging

### Console Output

The monitor provides detailed console output:

```
🚀 Starting Discord Trading Monitor
📊 Monitoring 8 verified traders
🎯 API endpoint: http://localhost:5000/api/discord_trade

Monitoring Discord chat. Press 'c' then Enter to change channel.
Loading initial messages...
Found 15 initial messages

14:30:25 - Checking for new messages
Found 3 message(s) in 0.45 seconds
14:30:25 - trader1: long $AAPL 150
Potential trade detected from verified trader: trader1
Trade detected and sent to portfolio app: trader1 - long $AAPL 150
```

### Log Files

Configure logging in `.env`:

```env
LOG_LEVEL=INFO
LOG_FILE=discord_monitor.log
```

## Best Practices

### Security

1. **API Keys**: Never commit API keys to version control
2. **Environment Files**: Use `.env` files for sensitive configuration
3. **Network Security**: Use HTTPS for API endpoints
4. **Access Control**: Limit who can add verified traders

### Performance

1. **Monitoring Interval**: Balance responsiveness vs. resource usage
2. **Cache Management**: Monitor memory usage for long-running sessions
3. **Error Thresholds**: Adjust error limits based on Discord stability
4. **Browser Resources**: Consider headless mode for production

### Reliability

1. **Verified Traders**: Regularly review and update your trader list
2. **Message Validation**: Monitor for parsing accuracy
3. **API Monitoring**: Ensure your API endpoint is always available
4. **Backup Strategies**: Have fallback systems for critical trades

## Troubleshooting

### Common Issues

#### No Trades Detected
```bash
# Check if trader is verified
print("trader_name" in VERIFIED_TRADERS)

# Check message content
# Look for stock symbols ($AAPL) or trading keywords
```

#### Browser Issues
```bash
# Clear browser data
rm -f discord_cookies.json discord_cookies.pkl

# Restart with fresh browser session
python discord_monitor.py
```

#### API Connection Errors
```bash
# Test API endpoint manually
curl -X POST http://localhost:5000/api/discord_trade \\
     -H "Content-Type: application/json" \\
     -d '{"test": "data"}'
```

#### OpenAI Errors
```bash
# Verify API key
python -c "
from openai import OpenAI
client = OpenAI(api_key='your-key')
print('OpenAI connection successful')
"
```

## Examples

### Example 1: Basic Monitoring

```python
#!/usr/bin/env python3
from discord_monitor import start_discord_monitor

# Start monitoring with default configuration
start_discord_monitor()
```

### Example 2: Custom Configuration

```python
#!/usr/bin/env python3
import discord_monitor

# Override default settings
discord_monitor.PORTFOLIO_API_URL = "https://myapi.com/trades"
discord_monitor.MONITORING_INTERVAL = 3
discord_monitor.TRADE_FUZZY_THRESHOLD = 85

# Start monitoring
discord_monitor.start_discord_monitor()
```

### Example 3: Threaded Monitoring

```python
#!/usr/bin/env python3
from discord_monitor import start_discord_monitor_thread
import time

# Start monitoring in background thread
monitor_thread = start_discord_monitor_thread()

# Do other work while monitoring
while True:
    print("Doing other work...")
    time.sleep(60)
```

## Next Steps

- Review the [API Documentation](API.md)
- Check out advanced [configuration options](CONFIGURATION.md)
- Explore [integration examples](../examples/)
- Join the community [Discord server](https://discord.gg/your-server)