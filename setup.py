#!/usr/bin/env python3
"""
Discord Trading Monitor - Setup Configuration
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

# Read requirements
requirements = []
with open('requirements.txt') as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith('#') and not line.startswith('-'):
            # Extract package name without version constraints for setup.py
            package = line.split('>=')[0].split('==')[0].split('<')[0].split('>')[0]
            requirements.append(line)

setup(
    name="discord-trading-monitor",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="AI-powered Discord trading message monitor with real-time parsing and API integration",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/discord-trading-monitor",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Financial and Insurance Industry",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Office/Business :: Financial :: Investment",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Communications :: Chat",
    ],
    python_requires=">=3.8",
    install_requires=[
        "selenium>=4.0.0",
        "openai>=1.0.0", 
        "rapidfuzz>=3.0.0",
        "requests>=2.25.0",
        "python-dotenv>=0.19.0",
        "webdriver-manager>=3.8.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=22.0.0",
            "flake8>=5.0.0",
            "mypy>=1.0.0",
        ],
        "docs": [
            "sphinx>=5.0.0",
            "sphinx-rtd-theme>=1.0.0",
        ],
        "analysis": [
            "pandas>=1.3.0",
            "numpy>=1.20.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "discord-trading-monitor=discord_monitor:main",
        ],
    },
    keywords=[
        "discord", "trading", "automation", "ai", "selenium", 
        "openai", "finance", "stocks", "options", "monitoring"
    ],
    project_urls={
        "Bug Reports": "https://github.com/yourusername/discord-trading-monitor/issues",
        "Source": "https://github.com/yourusername/discord-trading-monitor",
        "Documentation": "https://discord-trading-monitor.readthedocs.io/",
    },
    include_package_data=True,
    zip_safe=False,
)