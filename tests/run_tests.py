#!/usr/bin/env python3
"""
Test runner for all SEO checker tests
"""

import sys
import os
import subprocess

def run_test_file(test_file):
    """Run a single test file and return success status"""
    print(f"\n🧪 Running {test_file}")
    print("-" * 50)
    
    try:
        result = subprocess.run([sys.executable, test_file], 
                              capture_output=True, text=True, cwd=os.path.dirname(__file__))
        
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Error running {test_file}: {e}")
        return False


def main():
    """Run all tests"""
    print("🚀 Running All SEO Checker Tests")
    print("=" * 60)
    
    test_files = [
        "rules/test_rule_registry.py",
        "rules/test_microdata_validation.py",
        "rules/test_zero_price_check.py"
    ]
    
    passed = 0
    total = len(test_files)
    
    for test_file in test_files:
        test_path = os.path.join(os.path.dirname(__file__), test_file)
        if os.path.exists(test_path):
            if run_test_file(test_path):
                passed += 1
                print(f"✅ {test_file} PASSED")
            else:
                print(f"❌ {test_file} FAILED")
        else:
            print(f"⚠️  {test_file} not found")
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed!")
        return 0
    else:
        print("❌ Some tests failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
