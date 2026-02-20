#!/usr/bin/env python3
"""
Stock Recommendation System - Startup Script
Handles proper server startup with socket reuse
"""

import sys
import time
import socket
import subprocess

def find_available_port(start_port=8000, max_attempts=10):
    """Find an available port."""
    for port in range(start_port, start_port + max_attempts):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(('127.0.0.1', port))
            sock.close()
            return port
        except OSError:
            continue
    return None

def main():
    print("\n" + "="*70)
    print("STOCK RECOMMENDATION SYSTEM - STARTUP")
    print("="*70 + "\n")
    
    # Find available port
    port = find_available_port(8000)
    if not port:
        print("[ERROR] No available ports found (8000-8009)")
        return False
    
    print(f"[OK] Using port: {port}")
    print(f"[OK] Server will be available at: http://127.0.0.1:{port}")
    print(f"[OK] Health check: http://127.0.0.1:{port}/health")
    print(f"[OK] API docs: http://127.0.0.1:{port}/docs\n")
    
    print("Starting server...")
    print("="*70 + "\n")
    
    try:
        # Start uvicorn with proper socket options
        cmd = [
            sys.executable, "-m", "uvicorn",
            "main:app",
            "--host", "127.0.0.1",
            "--port", str(port),
            "--reload"
        ]
        
        subprocess.run(cmd, check=False)
        
    except KeyboardInterrupt:
        print("\n\n[OK] Server stopped by user")
        return True
    except Exception as e:
        print(f"\n[ERROR] Failed to start server: {str(e)}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
