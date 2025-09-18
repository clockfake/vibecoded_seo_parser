#!/usr/bin/env python3
"""
Test script for the microdata validation rule
"""

import json
import sys
import os
from bs4 import BeautifulSoup

# Add parent directory to path to import rules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from rules.microdata_validation import MicrodataValidationRule


def test_valid_service_page():
    """Test with valid microdata on a service page"""
    
    html_content = '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Test Service Page</title>
        <script type="application/ld+json">
        {
          "@context": "https://schema.org",
          "@type": "Product",
          "name": "Замена унитаза в Москве",
          "image": "https://hands.ru/media/logogoogle.png",
          "url": "https://hands.ru/service/zamenit-unitaz/",
          "description": "Замена унитаза в Москве по цене от 5280 рублей за штуку.",
          "offers": { "@type": "Offer", "price": "5280 ₽/шт.", "priceCurrency": "RUB" },
          "aggregateRating": {
            "@type": "AggregateRating",
            "ratingValue": 4.6,
            "reviewCount": 7974,
            "bestRating": "5",
            "worstRating": "0"
          },
          "review": [
            {
              "@type": "Review",
              "author": { "@type": "Person", "name": "Ксения" },
              "datePublished": "2025-02-01T15:13:33+00:00",
              "reviewBody": "Все просто прекрасно! Заказала товар, повезло с ранней доставкой.",
              "itemReviewed": { "@type": "Thing", "name": "Ксения" }
            }
          ]
        }
        </script>
    </head>
    <body>
        <h1>Service Page</h1>
    </body>
    </html>
    '''
    
    soup = BeautifulSoup(html_content, 'html.parser')
    rule = MicrodataValidationRule()
    
    service_url = "https://hands.ru/service/zamenit-unitaz/"
    result = rule.check(soup, html_content, service_url)
    
    print("✅ Test 1: Valid service page with proper microdata")
    print(f"   Result: {result['status']} {result['message']}")
    
    assert result['status'] == '✅ PASS', f"Expected PASS, got {result['status']}"
    assert 'validation passed' in result['message'], "Expected validation passed message"


def test_non_service_page():
    """Test that rule is skipped for non-service pages"""
    
    html_content = '<html><body><h1>Category Page</h1></body></html>'
    soup = BeautifulSoup(html_content, 'html.parser')
    rule = MicrodataValidationRule()
    
    non_service_url = "https://hands.ru/category/cleaning/"
    result = rule.check(soup, html_content, non_service_url)
    
    print("✅ Test 2: Non-service page (should be skipped)")
    print(f"   Result: {result['status']} {result['message']}")
    
    assert result['status'] == '✅ PASS', f"Expected PASS, got {result['status']}"
    assert 'Not a service page' in result['message'], "Expected skip message"


def test_invalid_microdata():
    """Test with invalid microdata (price=0, reviewCount > 0 but no reviews)"""
    
    html_content = '''
    <script type="application/ld+json">
    {
      "@context": "https://schema.org",
      "@type": "Product",
      "name": "Test Service",
      "offers": { "@type": "Offer", "price": "0 ₽/шт.", "priceCurrency": "RUB" },
      "aggregateRating": {
        "@type": "AggregateRating",
        "ratingValue": 4.5,
        "reviewCount": 5
      }
    }
    </script>
    '''
    
    soup = BeautifulSoup(html_content, 'html.parser')
    rule = MicrodataValidationRule()
    
    service_url = "https://hands.ru/service/test-service/"
    result = rule.check(soup, html_content, service_url)
    
    print("❌ Test 3: Invalid microdata (price=0, reviewCount > 0 but no reviews)")
    print(f"   Result: {result['status']} {result['message']}")
    
    assert result['status'] == '❌ FAIL', f"Expected FAIL, got {result['status']}"
    assert 'Price is 0' in result['message'], "Expected price validation error"
    assert 'no reviews found' in result['message'], "Expected review validation error"


def test_no_reviews_no_rating():
    """Test with no reviews and no rating fields (should pass)"""
    
    html_content = '''
    <script type="application/ld+json">
    {
      "@context": "https://schema.org",
      "@type": "Product",
      "name": "Настройка антенны в Москве",
      "image": "https://hands.ru/media/logogoogle.png",
      "url": "https://hands.ru/service/nastrojka-antenny/",
      "description": "Настройка антенны в Москве по цене от 3100 рублей за штуку.",
      "offers": { "@type": "Offer", "price": "3100 ₽/шт.", "priceCurrency": "RUB" }
    }
    </script>
    '''
    
    soup = BeautifulSoup(html_content, 'html.parser')
    rule = MicrodataValidationRule()
    
    service_url = "https://hands.ru/service/nastrojka-antenny/"
    result = rule.check(soup, html_content, service_url)
    
    print("✅ Test 3.5: No reviews, no rating fields (should pass)")
    print(f"   Result: {result['status']} {result['message']}")
    
    assert result['status'] == '✅ PASS', f"Expected PASS, got {result['status']}"
    assert 'validation passed' in result['message'], "Expected validation passed message"


def test_missing_microdata():
    """Test page with no JSON-LD microdata"""
    
    html_content = '<html><body><h1>Service Page</h1></body></html>'
    soup = BeautifulSoup(html_content, 'html.parser')
    rule = MicrodataValidationRule()
    
    service_url = "https://hands.ru/service/test-service/"
    result = rule.check(soup, html_content, service_url)
    
    print("❌ Test 4: No JSON-LD microdata found")
    print(f"   Result: {result['status']} {result['message']}")
    
    assert result['status'] == '❌ FAIL', f"Expected FAIL, got {result['status']}"
    assert 'No JSON-LD structured data found' in result['message'], "Expected no microdata message"


def test_no_product_schema():
    """Test page with JSON-LD but no Product schema"""
    
    html_content = '''
    <script type="application/ld+json">
    {
      "@context": "https://schema.org",
      "@type": "Organization",
      "name": "Test Company"
    }
    </script>
    '''
    
    soup = BeautifulSoup(html_content, 'html.parser')
    rule = MicrodataValidationRule()
    
    service_url = "https://hands.ru/service/test-service/"
    result = rule.check(soup, html_content, service_url)
    
    print("❌ Test 5: JSON-LD present but no Product schema")
    print(f"   Result: {result['status']} {result['message']}")
    
    assert result['status'] == '❌ FAIL', f"Expected FAIL, got {result['status']}"
    assert 'No Product schema found' in result['message'], "Expected no Product schema message"


def test_multiple_product_schemas():
    """Test page with multiple Product schemas"""
    
    html_content = '''
    <script type="application/ld+json">
    {
      "@context": "https://schema.org",
      "@type": "Product",
      "name": "Valid Service",
      "offers": { "@type": "Offer", "price": "1000 ₽/шт.", "priceCurrency": "RUB" },
      "aggregateRating": {
        "@type": "AggregateRating",
        "ratingValue": 4.5,
        "reviewCount": 10
      },
      "review": [{"@type": "Review", "author": {"@type": "Person", "name": "Test"}}]
    }
    </script>
    <script type="application/ld+json">
    {
      "@context": "https://schema.org",
      "@type": "Product",
      "name": "Invalid Service",
      "offers": { "@type": "Offer", "price": "0 ₽/шт.", "priceCurrency": "RUB" },
      "aggregateRating": {
        "@type": "AggregateRating",
        "ratingValue": 0,
        "reviewCount": 5
      }
    }
    </script>
    '''
    
    soup = BeautifulSoup(html_content, 'html.parser')
    rule = MicrodataValidationRule()
    
    service_url = "https://hands.ru/service/test-service/"
    result = rule.check(soup, html_content, service_url)
    
    print("⚠️  Test 6: Multiple Product schemas (one valid, one invalid)")
    print(f"   Result: {result['status']} {result['message']}")
    
    assert result['status'] == '❌ FAIL', f"Expected FAIL, got {result['status']}"
    assert 'Product schema(s)' in result['message'], "Expected schema validation message"


def test_price_formats():
    """Test different price formats"""
    
    test_cases = [
        ("5280 ₽/шт.", True, "Standard format"),
        ("0 ₽/шт.", False, "Zero price"),
        ("1500.50 ₽/шт.", True, "Decimal price"),
        ("invalid price", False, "Invalid format"),
        ("", False, "Empty price")
    ]
    
    print("🧪 Test 7: Different price formats")
    
    for price, should_pass, description in test_cases:
        html_content = f'''
        <script type="application/ld+json">
        {{
          "@context": "https://schema.org",
          "@type": "Product",
          "name": "Test Service",
          "offers": {{ "@type": "Offer", "price": "{price}", "priceCurrency": "RUB" }},
          "aggregateRating": {{
            "@type": "AggregateRating",
            "ratingValue": 4.5,
            "reviewCount": 10
          }},
          "review": [{{"@type": "Review", "author": {{"@type": "Person", "name": "Test"}}}}]
        }}
        </script>
        '''
        
        soup = BeautifulSoup(html_content, 'html.parser')
        rule = MicrodataValidationRule()
        
        service_url = "https://hands.ru/service/test-service/"
        result = rule.check(soup, html_content, service_url)
        
        status_icon = "✅" if should_pass else "❌"
        print(f"   {status_icon} {description}: {price} -> {result['status']}")


def run_all_tests():
    """Run all tests"""
    print("🧪 Running Microdata Validation Rule Tests")
    print("=" * 60)
    
    try:
        test_valid_service_page()
        test_non_service_page()
        test_invalid_microdata()
        test_no_reviews_no_rating()
        test_missing_microdata()
        test_no_product_schema()
        test_multiple_product_schemas()
        test_price_formats()
        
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
