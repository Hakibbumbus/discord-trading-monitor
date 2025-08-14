# Installation Guide

This guide will help you install and set up the Discord Trading Monitor on your system.

## Prerequisites

### System Requirements
- **Operating System**: Windows 10/11, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **Python**: 3.8 or higher
- **Memory**: 2GB RAM minimum (4GB recommended)
- **Storage**: 500MB free space

### Required Software
1. **Python 3.8+**
   - Download from [python.org](https://www.python.org/downloads/)
   - Ensure `pip` is included in the installation

2. **Google Chrome or Chromium Browser**
   - Download from [google.com/chrome](https://www.google.com/chrome/)
   - ChromeDriver will be automatically managed

3. **OpenAI API Key**
   - Sign up at [openai.com](https://openai.com/)
   - Generate an API key from your dashboard

## Installation Methods

### Method 1: pip install (Recommended)

```bash
# Install from PyPI (when published)
pip install discord-trading-monitor

# Or install from GitHub
pip install git+https://github.com/yourusername/discord-trading-monitor.git
```

### Method 2: Manual Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/discord-trading-monitor.git
   cd discord-trading-monitor
   ```

2. **Create virtual environment** (recommended)
   ```bash
   # Create virtual environment
   python -m venv venv
   
   # Activate virtual environment
   # On Windows:
   venv\\Scripts\\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

### 1. Environment Variables

Create a `.env` file in the project root:

```bash
# Copy the example file
cp .env.example .env
```

Edit `.env` with your settings:

```env
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional
PORTFOLIO_API_URL=http://localhost:5000/api/discord_trade
TRADE_FUZZY_THRESHOLD=90
MONITORING_INTERVAL=5
LOG_LEVEL=INFO
```

### 2. Verified Traders Configuration

Edit `config.py` to add your trusted traders:

```python
VERIFIED_TRADERS = {
    "trader1",
    "trader2", 
    "your_trusted_source",
    # Add more verified traders here
}
```

### 3. Chrome Configuration

The monitor will automatically download and manage ChromeDriver. For custom Chrome installations:

```python
# In config.py, modify CHROME_OPTIONS
CHROME_OPTIONS = {
    "headless": False,  # Set to True for headless mode
    "disable_gpu": True,
    "window_size": "1920,1080",
}
```

## Verification

### Test the Installation

1. **Run basic test**
   ```bash
   python -c "import discord_monitor; print('Installation successful!')"
   ```

2. **Test OpenAI connection**
   ```bash
   python -c "
   import openai
   from config import OPENAI_API_KEY
   client = openai.Client(api_key=OPENAI_API_KEY)
   print('OpenAI connection successful!')
   "
   ```

3. **Test Chrome automation**
   ```bash
   python examples/basic_usage.py
   ```

### Run Unit Tests

```bash
# Run all tests
python -m pytest tests/

# Run with coverage
pip install pytest-cov
python -m pytest tests/ --cov=discord_monitor
```

## Troubleshooting

### Common Issues

#### 1. ChromeDriver Issues
```bash
# Error: ChromeDriver not found
# Solution: Install webdriver-manager
pip install webdriver-manager
```

#### 2. OpenAI API Errors
```bash
# Error: Invalid API key
# Solution: Check your .env file and API key
echo $OPENAI_API_KEY  # Should show your key
```

#### 3. Permission Issues (Linux/macOS)
```bash
# Error: Permission denied
# Solution: Fix permissions
chmod +x discord_monitor.py
```

#### 4. Discord Login Issues
- Clear browser data: The monitor uses a separate Chrome profile
- Manual login: When prompted, log in manually in the opened browser
- Cookie issues: Delete `discord_cookies.json` and `discord_cookies.pkl`

#### 5. Import Errors
```bash
# Error: ModuleNotFoundError
# Solution: Ensure virtual environment is activated
source venv/bin/activate  # or venv\\Scripts\\activate on Windows
pip install -r requirements.txt
```

### Platform-Specific Notes

#### Windows
- Use PowerShell or Command Prompt as Administrator if needed
- Windows Defender may flag the executable - add an exclusion

#### macOS
- You may need to allow Chrome in Security & Privacy settings
- If using Homebrew Python, ensure proper PATH configuration

#### Linux
- Install additional dependencies:
  ```bash
  sudo apt-get update
  sudo apt-get install -y chromium-browser chromium-chromedriver
  ```

## Advanced Configuration

### Docker Installation

```dockerfile
FROM python:3.9-slim

# Install Chrome dependencies
RUN apt-get update && apt-get install -y \\
    wget \\
    gnupg \\
    unzip \\
    && wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | apt-key add - \\
    && echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list \\
    && apt-get update \\
    && apt-get install -y google-chrome-stable

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
CMD ["python", "discord_monitor.py"]
```

### Production Deployment

For production deployment, consider:

1. **Use headless Chrome**
   ```python
   CHROME_OPTIONS["headless"] = True
   ```

2. **Set up logging**
   ```python
   LOG_LEVEL = "INFO"
   LOG_FILE = "/var/log/discord-monitor.log"
   ```

3. **Use process manager**
   ```bash
   # With systemd
   sudo systemctl enable discord-monitor
   sudo systemctl start discord-monitor
   ```

## Getting Help

If you encounter issues:

1. Check the [troubleshooting section](#troubleshooting)
2. Review the [GitHub Issues](https://github.com/yourusername/discord-trading-monitor/issues)
3. Join our [Discord server](https://discord.gg/your-server) for community support
4. Email support: your-email@example.com

## Next Steps

After successful installation:

1. Read the [Usage Guide](USAGE.md)
2. Check out the [API Documentation](API.md)
3. Explore the [examples](../examples/) directory
4. Configure your [verified traders](../config.py)