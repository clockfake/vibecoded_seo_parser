#!/usr/bin/env python3
"""
Test script for the rule registry
"""

import sys
import os

# Add parent directory to path to import rules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from rules import RuleRegistry


def test_rule_loading():
    """Test that all rules are loaded correctly"""
    
    print("🧪 Testing Rule Registry")
    print("=" * 40)
    
    registry = RuleRegistry()
    rules = registry.get_rules()
    
    print(f"📋 Loaded {len(rules)} rules:")
    
    expected_rules = [
        "H1 Elements",
        "Title Tag", 
        "Meta Description",
        "Meta Keywords",
        "Heading Structure",
        "Image Alt Text",
        "Page Size",
        "Microdata Validation"
    ]
    
    rule_names = [rule.name for rule in rules]
    
    for expected_rule in expected_rules:
        if expected_rule in rule_names:
            print(f"   ✅ {expected_rule}")
        else:
            print(f"   ❌ {expected_rule} - NOT FOUND")
            return False
    
    # Test rule count
    if len(rules) >= len(expected_rules):
        print(f"\n✅ All expected rules loaded successfully!")
        return True
    else:
        print(f"\n❌ Expected at least {len(expected_rules)} rules, got {len(rules)}")
        return False


def test_rule_by_name():
    """Test getting rules by name"""
    
    print("\n🔍 Testing rule lookup by name")
    print("-" * 40)
    
    registry = RuleRegistry()
    
    # Test existing rule
    h1_rule = registry.get_rule_by_name("H1 Elements")
    if h1_rule:
        print(f"   ✅ Found H1 Elements rule: {h1_rule.description}")
    else:
        print(f"   ❌ H1 Elements rule not found")
        return False
    
    # Test non-existing rule
    fake_rule = registry.get_rule_by_name("Fake Rule")
    if fake_rule is None:
        print(f"   ✅ Correctly returned None for non-existing rule")
    else:
        print(f"   ❌ Should return None for non-existing rule")
        return False
    
    return True


def run_all_tests():
    """Run all registry tests"""
    print("🧪 Running Rule Registry Tests")
    print("=" * 50)
    
    try:
        success1 = test_rule_loading()
        success2 = test_rule_by_name()
        
        if success1 and success2:
            print("\n🎉 All registry tests passed!")
            return True
        else:
            print("\n❌ Some registry tests failed!")
            return False
            
    except Exception as e:
        print(f"\n💥 Test error: {e}")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
