#!/usr/bin/env python3
"""
SMI V4.3 Walk-Forward Optimizer Backend API Tests
Tests for: 5 symbols, Telegram alerts, diagnostics export, chat discovery
"""
import requests
import sys
import json
import os
from datetime import datetime

# Use the public endpoint from environment
BASE_URL = "https://trading-v4-2.preview.emergentagent.com/api"

class SMIV43APITester:
    def __init__(self):
        self.tests_run = 0
        self.tests_passed = 0
        self.expected_symbols = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "ARBUSDT"]
        
    def run_test(self, name, func):
        """Run a single test function"""
        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        
        try:
            result = func()
            if result:
                self.tests_passed += 1
                print(f"✅ Passed")
                return True
            else:
                print(f"❌ Failed")
                return False
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False

    def test_optimization_report_5_symbols(self):
        """Test GET /api/analytics/optimization-report includes 5 symbols"""
        response = requests.get(f"{BASE_URL}/analytics/optimization-report", timeout=30)
        if response.status_code != 200:
            print(f"Status code: {response.status_code}")
            return False
        
        data = response.json()
        optimization_symbols = data.get("optimization_symbols", [])
        
        print(f"Found symbols: {optimization_symbols}")
        
        # Check if all 5 expected symbols are present
        for symbol in self.expected_symbols:
            if symbol not in optimization_symbols:
                print(f"Missing symbol: {symbol}")
                return False
        
        print(f"✓ All 5 symbols present: {optimization_symbols}")
        return len(optimization_symbols) == 5

    def test_run_optimization_now(self):
        """Test POST /api/analytics/run-optimization-now starts for all 5 symbols"""
        response = requests.post(f"{BASE_URL}/analytics/run-optimization-now", timeout=30)
        
        if response.status_code != 200:
            print(f"Status code: {response.status_code}")
            return False
        
        data = response.json()
        status = data.get("status")
        message = data.get("message", "")
        
        print(f"Status: {status}, Message: {message}")
        
        # Should return either "started" or "already_running"/"running" 
        valid_statuses = ["started", "already_running", "running", "completed"]
        
        if status not in valid_statuses:
            print(f"Invalid status: {status}")
            return False
            
        return True

    def test_export_diagnostics_json(self):
        """Test GET /api/analytics/export-diagnostics?format=json returns JSON with 5 symbols"""
        response = requests.get(f"{BASE_URL}/analytics/export-diagnostics?format=json", timeout=30)
        
        if response.status_code != 200:
            print(f"Status code: {response.status_code}")
            return False
        
        try:
            data = response.json()
            symbols = data.get("symbols", [])
            
            if not isinstance(symbols, list):
                print(f"Expected symbols array, got: {type(symbols)}")
                return False
                
            print(f"Export symbols: {symbols}")
            
            # Should contain all 5 symbols
            for symbol in self.expected_symbols:
                if symbol not in symbols:
                    print(f"Missing symbol in export: {symbol}")
                    return False
            
            return True
            
        except json.JSONDecodeError:
            print("Response is not valid JSON")
            return False

    def test_export_diagnostics_csv(self):
        """Test GET /api/analytics/export-diagnostics?format=csv returns CSV content-type"""
        response = requests.get(f"{BASE_URL}/analytics/export-diagnostics?format=csv", timeout=30)
        
        if response.status_code != 200:
            print(f"Status code: {response.status_code}")
            return False
        
        content_type = response.headers.get('content-type', '')
        
        print(f"Content-Type: {content_type}")
        
        # Should return CSV content type
        if 'csv' not in content_type.lower() and 'text' not in content_type.lower():
            print(f"Expected CSV content-type, got: {content_type}")
            return False
            
        # Check if response has content
        if len(response.content) == 0:
            print("Empty CSV response")
            return False
            
        print(f"CSV response size: {len(response.content)} bytes")
        return True

    def test_telegram_discover_chat_id(self):
        """Test POST /api/telegram/discover-chat-id returns success or /start message"""
        response = requests.post(f"{BASE_URL}/telegram/discover-chat-id", timeout=15)
        
        if response.status_code != 200:
            print(f"Status code: {response.status_code}")
            return False
        
        data = response.json()
        success = data.get("success", False)
        message = data.get("message", "")
        
        print(f"Success: {success}, Message: {message}")
        
        # Should either succeed or tell user to send /start
        if success or "start" in message.lower():
            return True
        
        print(f"Unexpected response: {data}")
        return False

    def test_telegram_config(self):
        """Test GET /api/telegram/config returns config with notify_robust_config flag"""
        response = requests.get(f"{BASE_URL}/telegram/config", timeout=15)
        
        if response.status_code != 200:
            print(f"Status code: {response.status_code}")
            return False
        
        data = response.json()
        
        # Should have notify_robust_config flag
        if "notify_robust_config" not in data:
            print(f"Missing notify_robust_config in config: {list(data.keys())}")
            return False
        
        notify_robust = data.get("notify_robust_config")
        print(f"notify_robust_config: {notify_robust}")
        
        return isinstance(notify_robust, bool)

    def test_optimization_report_structure(self):
        """Test optimization report has expected V4.3 structure"""
        response = requests.get(f"{BASE_URL}/analytics/optimization-report", timeout=30)
        
        if response.status_code != 200:
            return False
        
        data = response.json()
        
        # Check for key V4.3 fields
        required_fields = ["optimization_symbols", "is_running", "optimization_phase"]
        
        for field in required_fields:
            if field not in data:
                print(f"Missing required field: {field}")
                return False
        
        # Check symbols structure
        symbols_data = data.get("symbols", {})
        
        for symbol in self.expected_symbols:
            if symbol in symbols_data:
                symbol_data = symbols_data[symbol]
                # Check for basic metrics
                expected_metrics = ["win_rate", "profit_factor", "total_pl"]
                
                for metric in expected_metrics:
                    if metric not in symbol_data:
                        print(f"Missing metric {metric} for {symbol}")
                        return False
        
        return True

def main():
    """Run all V4.3 tests"""
    tester = SMIV43APITester()
    
    print("=" * 60)
    print("SMI V4.3 Walk-Forward Optimizer Backend API Tests")
    print("=" * 60)
    
    # Test core V4.3 features
    tests = [
        ("Optimization Report - 5 Symbols Support", tester.test_optimization_report_5_symbols),
        ("Run Optimization - All 5 Symbols", tester.test_run_optimization_now),
        ("Export Diagnostics JSON - Symbol Array", tester.test_export_diagnostics_json),
        ("Export Diagnostics CSV - Content Type", tester.test_export_diagnostics_csv),
        ("Telegram Chat ID Discovery", tester.test_telegram_discover_chat_id),
        ("Telegram Config - Robust Notifications", tester.test_telegram_config),
        ("Optimization Report Structure", tester.test_optimization_report_structure),
    ]
    
    for name, test_func in tests:
        tester.run_test(name, test_func)
    
    # Summary
    print("\n" + "=" * 60)
    print(f"📊 RESULTS: {tester.tests_passed}/{tester.tests_run} tests passed")
    print("=" * 60)
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All V4.3 backend API tests PASSED!")
        return 0
    else:
        print("❌ Some tests FAILED")
        print("\nNote: Optimizer may be running (~15 min), which can affect export data availability")
        return 1

if __name__ == "__main__":
    sys.exit(main())