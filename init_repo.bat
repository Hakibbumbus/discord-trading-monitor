@echo off
echo Initializing Discord Trading Monitor Git Repository...
echo.

:: Initialize git repository
git init

:: Add all files
git add .

:: Create initial commit
git commit -m "Initial commit: Discord Trading Monitor v1.0.0

- Add AI-powered Discord monitoring system
- Add trade message parsing with OpenAI GPT-3.5-turbo
- Add smart duplicate detection with fuzzy matching
- Add verified trader system with configurable whitelist
- Add session management with Discord cookies
- Add comprehensive error handling and recovery
- Add API integration for external systems
- Add extensive documentation and examples
- Add complete test suite
- Add professional project structure"

echo.
echo Repository initialized successfully!
echo.
echo Next steps:
echo 1. Create a new repository on GitHub
echo 2. Run: git remote add origin https://github.com/yourusername/discord-trading-monitor.git
echo 3. Run: git branch -M main
echo 4. Run: git push -u origin main
echo.
pause