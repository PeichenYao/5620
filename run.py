#!/usr/bin/env python3
"""
Flask application runner
"""

import os
import sys
from app import app
from config import Config

def main():
    """Main entry point for the application."""

    # Get configuration
    host = Config.HOST
    port = Config.PORT
    debug = Config.DEBUG

    print(f"🚀 Starting Flask application...")
    print(f"📍 Host: {host}")
    print(f"🌐 Port: {port}")
    print(f"🔧 Debug mode: {debug}")
    print(f"🔗 Access your app at: http://{host}:{port}")

    # Run the application
    app.run(host=host, port=port, debug=debug)

if __name__ == '__main__':
    main()