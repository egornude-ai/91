#!/usr/bin/env python3

import requests
import sys
import time
from datetime import datetime
import json

class SMIOptimizationTester:
    def __init__(self, base_url="https://trading-v4-2.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        
    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        if headers is None:
            headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   {method} {url}")
        
        try:
            start_time = time.time()
            
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            
            elapsed = time.time() - start_time
            
            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code} ({elapsed:.2f}s)")
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code} ({elapsed:.2f}s)")
                if response.text:
                    print(f"   Response: {response.text[:200]}...")

            try:
                response_json = response.json() if response.text else {}
            except:
                response_json = {}
                
            return success, response_json

        except requests.exceptions.Timeout:
            print(f"❌ Failed - Timeout after 30s")
            return False, {}
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_optimization_report_structure(self, response_data):
        """Test the structure and fields of optimization report response"""
        print("\n🔍 Validating Optimization Report Structure...")
        
        required_fields = [
            'symbols', 'is_running', 'last_run', 'run_count', 'configs_tested_per_symbol',
            'target', 'optimization_symbols', 'data_months', 'validation_split', 
            'timestamp', 'optimization_phase'
        ]
        
        missing_fields = []
        for field in required_fields:
            if field not in response_data:
                missing_fields.append(field)
        
        if missing_fields:
            print(f"❌ Missing required fields: {missing_fields}")
            return False
        
        # Test symbols data structure
        symbols = response_data.get('symbols', {})
        for symbol in ['BTCUSDT', 'ETHUSDT']:
            if symbol not in symbols:
                print(f"❌ Missing symbol data for {symbol}")
                return False
                
            sym_data = symbols[symbol]
            symbol_fields = ['win_rate', 'profit_factor', 'max_drawdown', 'total_trades']
            
            for field in symbol_fields:
                if field not in sym_data:
                    print(f"❌ Missing field '{field}' for {symbol}")
                    return False
            
            # Test V4.2 specific fields
            v42_fields = ['window_results', 'is_robust', 'windows_passed']
            for field in v42_fields:
                if field not in sym_data:
                    print(f"❌ Missing V4.2 field '{field}' for {symbol}")
                    return False
            
            # Test window results structure
            window_results = sym_data.get('window_results', [])
            if isinstance(window_results, list) and len(window_results) > 0:
                for window in window_results:
                    if not all(field in window for field in ['window', 'wr', 'pf', 'trades', 'passed']):
                        print(f"❌ Invalid window result structure for {symbol}")
                        return False
            
            # Check if source is cache (as expected after optimization)
            source = sym_data.get('source')
            if source == 'cache':
                print(f"✅ {symbol} showing cached results")
            else:
                print(f"⚠️  {symbol} source: {source} (expected: cache)")
        
        print("✅ Optimization Report Structure Valid")
        return True

    def test_window_results_validation(self, response_data):
        """Test V4.2 rolling window results validation"""
        print("\n🔍 Testing Rolling Window Results (V4.2)...")
        
        symbols = response_data.get('symbols', {})
        for symbol in ['BTCUSDT', 'ETHUSDT']:
            sym_data = symbols.get(symbol, {})
            window_results = sym_data.get('window_results', [])
            
            if not isinstance(window_results, list):
                print(f"❌ {symbol} window_results should be a list")
                return False
            
            # Should have 3 windows for V4.2
            expected_windows = 3
            if len(window_results) != expected_windows:
                print(f"⚠️  {symbol} has {len(window_results)} windows (expected: {expected_windows})")
            
            for i, window in enumerate(window_results):
                window_num = window.get('window')
                wr = window.get('wr', 0)
                pf = window.get('pf', 0)
                trades = window.get('trades', 0)
                passed = window.get('passed', False)
                
                # Validate robustness criteria: WR > 50% AND PF > 1.5
                expected_pass = wr > 50 and pf > 1.5
                if passed != expected_pass:
                    print(f"❌ {symbol} W{window_num}: Pass status mismatch. WR:{wr:.1f}% PF:{pf:.2f} Passed:{passed}")
                    return False
                
                print(f"   {symbol} W{window_num}: WR {wr:.1f}% | PF {pf:.2f} | {trades}T | {'PASS' if passed else 'FAIL'}")
            
            # Check robustness determination
            is_robust = sym_data.get('is_robust', False)
            windows_passed = sym_data.get('windows_passed', 0)
            
            actual_passed = sum(1 for w in window_results if w.get('passed', False))
            if windows_passed != actual_passed:
                print(f"❌ {symbol} windows_passed count mismatch: {windows_passed} vs {actual_passed}")
                return False
            
            # V4.2 strict rule: ROBUST = 3/3 windows pass
            expected_robust = actual_passed == 3
            if is_robust != expected_robust:
                print(f"❌ {symbol} robustness status mismatch: is_robust={is_robust}, passed={actual_passed}/3")
                return False
            
            badge_status = "ROBUST 3/3" if is_robust else f"{actual_passed}/3"
            print(f"✅ {symbol}: {badge_status} badge validation passed")
        
        print("✅ Rolling Window Results Validation Complete")
        return True

    def test_non_robust_candidates(self, response_data):
        """Test non-robust candidates structure"""
        print("\n🔍 Testing Non-Robust Candidates...")
        
        symbols = response_data.get('symbols', {})
        for symbol in ['BTCUSDT', 'ETHUSDT']:
            sym_data = symbols.get(symbol, {})
            non_robust = sym_data.get('non_robust_candidates', [])
            
            if not isinstance(non_robust, list):
                print(f"❌ {symbol} non_robust_candidates should be a list")
                return False
            
            for candidate in non_robust:
                required_fields = ['config_name', 'windows_passed', 'win_rate', 'profit_factor']
                for field in required_fields:
                    if field not in candidate:
                        print(f"❌ Missing field '{field}' in non_robust_candidates for {symbol}")
                        return False
                
                # Should have window_results
                if 'window_results' in candidate and isinstance(candidate['window_results'], list):
                    print(f"   {symbol} candidate: {candidate['config_name']} ({candidate['windows_passed']}/3)")
            
            print(f"✅ {symbol}: {len(non_robust)} non-robust candidates validated")
        
        return True

    def test_failure_log(self, response_data):
        """Test failure log structure"""
        print("\n🔍 Testing Failure Log...")
        
        symbols = response_data.get('symbols', {})
        for symbol in ['BTCUSDT', 'ETHUSDT']:
            sym_data = symbols.get(symbol, {})
            failure_log = sym_data.get('failure_log', [])
            
            if not isinstance(failure_log, list):
                print(f"❌ {symbol} failure_log should be a list")
                return False
            
            for log_entry in failure_log:
                required_fields = ['dir', 'entry', 'exit', 'pnl', 'reason']
                for field in required_fields:
                    if field not in log_entry:
                        print(f"❌ Missing field '{field}' in failure_log for {symbol}")
                        return False
            
            print(f"✅ {symbol}: {len(failure_log)} failure log entries validated")
        
        return True

def main():
    print("=" * 60)
    print("🚀 SMI V4.2 Robustness Engine API Testing")
    print("=" * 60)
    
    tester = SMIOptimizationTester()
    
    # Test 1: Get optimization report (should return cached results)
    print("\n📊 TEST 1: GET /api/analytics/optimization-report")
    success, report_data = tester.run_test(
        "Optimization Report", 
        "GET", 
        "analytics/optimization-report", 
        200
    )
    
    if not success:
        print("❌ CRITICAL: Could not fetch optimization report")
        return 1
    
    # Validate report structure
    if not tester.test_optimization_report_structure(report_data):
        print("❌ CRITICAL: Optimization report structure invalid")
        return 1
    
    # Test source=cache validation
    symbols = report_data.get('symbols', {})
    cache_status = {}
    for symbol in ['BTCUSDT', 'ETHUSDT']:
        source = symbols.get(symbol, {}).get('source', 'unknown')
        cache_status[symbol] = source
        if source == 'cache':
            print(f"✅ {symbol}: Using cached optimization results")
        else:
            print(f"⚠️  {symbol}: Source is '{source}' (not cached)")
    
    # Test V4.2 specific validations
    if not tester.test_window_results_validation(report_data):
        print("❌ CRITICAL: Window results validation failed")
        return 1
    
    if not tester.test_non_robust_candidates(report_data):
        print("❌ CRITICAL: Non-robust candidates validation failed")  
        return 1
    
    if not tester.test_failure_log(report_data):
        print("❌ CRITICAL: Failure log validation failed")
        return 1
    
    # Test 2: Trigger optimization (but don't wait for completion)
    print(f"\n🔄 TEST 2: POST /api/analytics/run-optimization-now")
    print("   NOTE: Testing trigger only (not waiting for 3+ minute completion)")
    
    success, trigger_data = tester.run_test(
        "Trigger Optimization", 
        "POST", 
        "analytics/run-optimization-now", 
        200
    )
    
    if success:
        status = trigger_data.get('status', 'unknown')
        message = trigger_data.get('message', '')
        
        if status == 'started':
            print("✅ Optimization successfully triggered")
            print(f"   Message: {message}")
        elif status == 'already_running':
            print("✅ Optimization already running (expected if recently triggered)")
            print(f"   Message: {message}")
        else:
            print(f"⚠️  Unexpected status: {status}")
    
    # Test 3: Verify expected data structure elements
    print("\n📋 TEST 3: Data Structure Validation")
    
    validation_checks = {
        "Optimization symbols": report_data.get('optimization_symbols', []),
        "V4.2 validation split": report_data.get('validation_split', ''),
        "Data months": report_data.get('data_months', 0),
        "Robustness rule": report_data.get('robustness_rule', ''),
        "TP structure": report_data.get('tp_structure', ''),
        "Signal enhancements": report_data.get('signal_enhancements', []),
    }
    
    for check_name, check_value in validation_checks.items():
        if check_value:
            print(f"✅ {check_name}: {check_value}")
        else:
            print(f"❌ Missing {check_name}")
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 TESTING SUMMARY")
    print("=" * 60)
    print(f"Tests Run: {tester.tests_run}")
    print(f"Tests Passed: {tester.tests_passed}")
    print(f"Success Rate: {(tester.tests_passed/tester.tests_run*100):.1f}%")
    
    if cache_status['BTCUSDT'] == 'cache' and cache_status['ETHUSDT'] == 'cache':
        print("✅ Both symbols showing cached optimization results")
    else:
        print(f"⚠️  Cache status - BTC: {cache_status['BTCUSDT']}, ETH: {cache_status['ETHUSDT']}")
    
    # Extract key metrics for summary
    btc_data = symbols.get('BTCUSDT', {})
    eth_data = symbols.get('ETHUSDT', {})
    
    print(f"\n📈 ROBUSTNESS STATUS:")
    for symbol, data in [('BTCUSDT', btc_data), ('ETHUSDT', eth_data)]:
        is_robust = data.get('is_robust', False)
        windows_passed = data.get('windows_passed', 0)
        win_rate = data.get('win_rate', 0)
        profit_factor = data.get('profit_factor', 0)
        
        status = f"ROBUST 3/3" if is_robust else f"{windows_passed}/3"
        print(f"   {symbol}: {status} | WR {win_rate:.1f}% | PF {profit_factor:.2f}")
    
    return 0 if tester.tests_passed == tester.tests_run else 1

if __name__ == "__main__":
    sys.exit(main())