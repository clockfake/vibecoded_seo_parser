#!/usr/bin/env python3
"""
Test script for the zero price check rule
"""

import sys
import os
from bs4 import BeautifulSoup

# Add parent directory to path to import rules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from rules.zero_price_check import ZeroPriceCheckRule


def test_no_zero_prices():
    """Test page with no zero prices"""
    
    html_content = '''
    <html>
    <body>
        <span class="price__amount" data-shmid="price-amount">1500</span>
        <div class="service-price">1500 ₽</div>
        <span class="normal-price">2000 рублей</span>
        <div class="cost">3000 ₽</div>
    </body>
    </html>
    '''
    
    soup = BeautifulSoup(html_content, 'html.parser')
    rule = ZeroPriceCheckRule()
    
    result = rule.check(soup, html_content, "https://example.com")
    
    print("✅ Test 1: No zero prices")
    print(f"   Result: {result['status']} {result['message']}")
    
    assert result['status'] == '✅ PASS', f"Expected PASS, got {result['status']}"
    assert 'No zero prices found' in result['message'], "Expected no zero prices message"


def test_single_zero_price():
    """Test page with one zero price"""
    
    html_content = '''
    <html>
    <body>
        <span class="price__amount" data-shmid="price-amount">0</span>
        <div class="service-price">1500 ₽</div>
        <span class="normal-price">2000 рублей</span>
    </body>
    </html>
    '''
    
    soup = BeautifulSoup(html_content, 'html.parser')
    rule = ZeroPriceCheckRule()
    
    result = rule.check(soup, html_content, "https://example.com")
    
    print("❌ Test 2: Single zero price")
    print(f"   Result: {result['status']} {result['message']}")
    
    assert result['status'] == '❌ FAIL', f"Expected FAIL, got {result['status']}"
    assert 'Found 1 zero price' in result['message'], "Expected zero price found message"
    assert 'price-amount' in result['message'], "Expected specific zero price element"


def test_multiple_zero_prices():
    """Test page with multiple zero prices"""
    
    html_content = '''
    <html>
    <body>
        <span class="price__amount" data-shmid="price-amount">0</span>
        <div class="service-price">0 ₽</div>
        <span class="normal-price">2000 рублей</span>
        <span class="cost">0 рублей</span>
        <div class="amount">0</div>
    </body>
    </html>
    '''
    
    soup = BeautifulSoup(html_content, 'html.parser')
    rule = ZeroPriceCheckRule()
    
    result = rule.check(soup, html_content, "https://example.com")
    
    print("❌ Test 3: Multiple zero prices")
    print(f"   Result: {result['status']} {result['message']}")
    
    assert result['status'] == '❌ FAIL', f"Expected FAIL, got {result['status']}"
    assert 'Found' in result['message'] and 'zero price' in result['message'], "Expected zero prices found message"


def test_zero_price_with_currency():
    """Test zero prices with different currencies"""
    
    test_cases = [
        ('0 ₽', 'Russian ruble'),
        ('0 $', 'US dollar'),
        ('0 €', 'Euro'),
        ('0 £', 'British pound'),
        ('0 ¥', 'Japanese yen'),
        ('0 руб', 'Russian ruble (short)'),
        ('0 рублей', 'Russian ruble (full)')
    ]
    
    print("🧪 Test 4: Zero prices with different currencies")
    
    for price_text, currency_name in test_cases:
        html_content = f'''
        <html>
        <body>
            <span class="price">{price_text}</span>
        </body>
        </html>
        '''
        
        soup = BeautifulSoup(html_content, 'html.parser')
        rule = ZeroPriceCheckRule()
        
        result = rule.check(soup, html_content, "https://example.com")
        
        status_icon = "❌" if result['status'] == '❌ FAIL' else "✅"
        print(f"   {status_icon} {currency_name}: {price_text} -> {result['status']}")
        
        assert result['status'] == '❌ FAIL', f"Expected FAIL for {price_text}, got {result['status']}"


def test_edge_cases():
    """Test edge cases and variations"""
    
    test_cases = [
        ('<span class="price"> 0 </span>', 'Zero with spaces', True),
        ('<div class="price">0</div>', 'Zero in div', True),
        ('<span class="amount">0</span>', 'Zero in amount class', True),
        ('<span class="cost">0</span>', 'Zero in cost class', True),
        ('<span class="price">10</span>', 'Non-zero price', False),
        ('<span class="price">0.00</span>', 'Zero with decimals', True),
        ('<span class="price">0,00</span>', 'Zero with comma decimals', True),
    ]
    
    print("🧪 Test 5: Edge cases and variations")
    
    for html_snippet, description, should_fail in test_cases:
        html_content = f'<html><body>{html_snippet}</body></html>'
        
        soup = BeautifulSoup(html_content, 'html.parser')
        rule = ZeroPriceCheckRule()
        
        result = rule.check(soup, html_content, "https://example.com")
        
        expected_status = '❌ FAIL' if should_fail else '✅ PASS'
        actual_status = result['status']
        
        status_icon = "✅" if actual_status == expected_status else "❌"
        print(f"   {status_icon} {description}: {html_snippet} -> {actual_status}")
        
        assert actual_status == expected_status, f"Expected {expected_status} for {description}, got {actual_status}"


def test_complex_html():
    """Test with complex HTML structure"""
    
    html_content = '''
    <html>
    <head><title>Test Page</title></head>
    <body>
        <div class="product-card">
            <h3>Product 1</h3>
            <span class="price__amount" data-shmid="price-amount">1500</span>
        </div>
        <div class="product-card">
            <h3>Product 2</h3>
            <span class="price__amount" data-shmid="price-amount">0</span>
        </div>
        <div class="product-card">
            <h3>Product 3</h3>
            <span class="price__amount" data-shmid="price-amount">2000</span>
        </div>
        <div class="sidebar">
            <div class="total-cost">0 ₽</div>
        </div>
    </body>
    </html>
    '''
    
    soup = BeautifulSoup(html_content, 'html.parser')
    rule = ZeroPriceCheckRule()
    
    result = rule.check(soup, html_content, "https://example.com")
    
    print("❌ Test 6: Complex HTML with multiple zero prices")
    print(f"   Result: {result['status']} {result['message']}")
    
    assert result['status'] == '❌ FAIL', f"Expected FAIL, got {result['status']}"
    assert 'Found' in result['message'] and 'zero price' in result['message'], "Expected zero prices found message"


def run_all_tests():
    """Run all tests"""
    print("🧪 Running Zero Price Check Rule Tests")
    print("=" * 60)
    
    try:
        test_no_zero_prices()
        test_single_zero_price()
        test_multiple_zero_prices()
        test_zero_price_with_currency()
        test_edge_cases()
        test_complex_html()
        
        print("\n🎉 All tests passed!")
        return True
        
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        return False
    except Exception as e:
        print(f"\n💥 Test error: {e}")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
