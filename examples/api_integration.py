#!/usr/bin/env python3
"""
API Integration example for Discord Trading Monitor
Shows how to run the monitor with a custom API endpoint
"""

import sys
import os
from flask import Flask, request, jsonify
import threading
import time

# Add the parent directory to the path so we can import discord_monitor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from discord_monitor import start_discord_monitor

def create_demo_api():
    """Create a demo Flask API to receive trade data"""
    app = Flask(__name__)
    
    # Store received trades
    received_trades = []
    
    @app.route('/api/discord_trade', methods=['POST'])
    def handle_trade():
        """Handle incoming trade data"""
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Extract trade information
        username = data.get("username", "Unknown")
        content = data.get("content", "")
        trade_info = data.get("trade_info", {})
        
        print(f"📈 TRADE RECEIVED:")
        print(f"   User: {username}")
        print(f"   Message: {content}")
        print(f"   Parsed: {trade_info}")
        print("-" * 50)
        
        # Store the trade
        trade_record = {
            "timestamp": time.time(),
            "username": username,
            "content": content,
            "trade_info": trade_info
        }
        received_trades.append(trade_record)
        
        return jsonify({"status": "success", "message": "Trade received"})
    
    @app.route('/api/trades', methods=['GET'])
    def get_trades():
        """Get all received trades"""
        return jsonify({
            "trades": received_trades,
            "count": len(received_trades)
        })
    
    @app.route('/health', methods=['GET'])
    def health():
        """Health check endpoint"""
        return jsonify({"status": "healthy", "trades_received": len(received_trades)})
    
    return app

def run_api_server():
    """Run the demo API server"""
    app = create_demo_api()
    print("🌐 Starting demo API server on http://localhost:5000")
    print("   Endpoint: POST /api/discord_trade")
    print("   View trades: GET /api/trades") 
    print("   Health check: GET /health")
    print()
    
    # Run in a separate thread so it doesn't block
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)

def main():
    """API integration example"""
    print("🚀 Discord Trading Monitor - API Integration Example")
    print()
    
    # Start the demo API server in background
    api_thread = threading.Thread(target=run_api_server, daemon=True)
    api_thread.start()
    
    # Give the API server time to start
    time.sleep(2)
    
    print("✅ Demo API server started")
    print()
    print("Now starting Discord monitor...")
    print("All detected trades will be sent to: http://localhost:5000/api/discord_trade")
    print()
    print("Press Ctrl+C to stop monitoring")
    print("Press 'c' + Enter to change channels while monitoring")
    print()
    
    try:
        # Start the monitor with custom API URL
        import discord_monitor
        discord_monitor.PORTFOLIO_API_URL = "http://localhost:5000/api/discord_trade"
        start_discord_monitor()
    except KeyboardInterrupt:
        print("\n✅ Monitor stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()