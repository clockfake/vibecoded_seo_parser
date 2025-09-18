#!/usr/bin/env python3
"""
SEO Vitality Checker - A simple tool to check basic SEO elements of a website
"""

import argparse
import requests
from bs4 import BeautifulSoup
import sys
from rules import RuleRegistry


class SEOChecker:
    def __init__(self, url):
        self.url = self._normalize_url(url)
        self.html_content = None
        self.soup = None
        self.results = {}
        self.rule_registry = RuleRegistry()
    
    def _normalize_url(self, url):
        """Normalize URL to include protocol if missing"""
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        return url
    
    def fetch_html(self):
        """Fetch HTML content from the website"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(self.url, headers=headers, timeout=10)
            response.raise_for_status()
            self.html_content = response.text
            self.soup = BeautifulSoup(self.html_content, 'html.parser')
            return True
        except requests.RequestException as e:
            print(f"Error fetching website: {e}")
            return False
    
    def run_all_checks(self):
        """Run all SEO checks using the rule registry"""
        if not self.fetch_html():
            return False
        
        print(f"🔍 Analyzing: {self.url}")
        print(f"📋 Loaded {self.rule_registry.get_rule_count()} SEO rules")
        print("=" * 50)
        
        # Run all rules
        self.results = self.rule_registry.run_all_rules(
            self.soup, 
            self.html_content, 
            self.url
        )
        
        return True
    
    def print_results(self):
        """Print formatted results with detailed error breakdown"""
        print("\n📊 SEO VITALITY CHECK RESULTS")
        print("=" * 50)
        
        # Group results by status
        failed_checks = []
        warning_checks = []
        passed_checks = []
        
        for check_name, result in self.results.items():
            status = result['status']
            if '❌' in status:
                failed_checks.append((check_name, result))
            elif '⚠️' in status:
                warning_checks.append((check_name, result))
            else:
                passed_checks.append((check_name, result))
        
        # Print failed checks first (most important)
        if failed_checks:
            print(f"\n❌ CRITICAL ISSUES ({len(failed_checks)}):")
            print("-" * 30)
            for check_name, result in failed_checks:
                print(f"  • {check_name}: {result['message']}")
        
        # Print warnings
        if warning_checks:
            print(f"\n⚠️  WARNINGS ({len(warning_checks)}):")
            print("-" * 20)
            for check_name, result in warning_checks:
                print(f"  • {check_name}: {result['message']}")
        
        # Print passed checks
        if passed_checks:
            print(f"\n✅ PASSED ({len(passed_checks)}):")
            print("-" * 15)
            for check_name, result in passed_checks:
                print(f"  • {check_name}: {result['message']}")
        
        # Summary
        total_checks = len(self.results)
        passed = len(passed_checks)
        warnings = len(warning_checks)
        failed = len(failed_checks)
        
        print(f"\n📈 SUMMARY:")
        print(f"  Total checks: {total_checks}")
        print(f"  ✅ Passed: {passed}")
        print(f"  ⚠️  Warnings: {warnings}")
        print(f"  ❌ Failed: {failed}")
        
        if failed == 0 and warnings == 0:
            print("\n🎉 Excellent! All SEO checks passed!")
        elif failed == 0:
            print("\n👍 Good! All critical checks passed, but consider addressing the warnings.")
        else:
            print(f"\n⚠️  Issues found! Please address the {failed} failed check(s) for better SEO.")


def main():
    parser = argparse.ArgumentParser(description='SEO Vitality Checker - Check basic SEO elements of a website')
    parser.add_argument('website', nargs='?', help='Website URL to check (e.g., example.com or https://example.com)')
    parser.add_argument('--batch', action='store_true', help='Run daily batch check with random pages from sitemap')
    parser.add_argument('--sitemap', default='https://hands.ru/sitemap.xml', help='Sitemap URL for batch mode (default: https://hands.ru/sitemap.xml)')
    parser.add_argument('--rate-limit', type=float, default=1.0, help='Rate limit in seconds between requests (default: 1.0)')
    parser.add_argument('--main-pages', type=int, help='Number of main pages to check (default: 1)')
    parser.add_argument('--category-pages', type=int, help='Number of category pages to check (default: 2)')
    parser.add_argument('--object-pages', type=int, help='Number of object pages to check (default: 2)')
    parser.add_argument('--service-pages', type=int, help='Number of service pages to check (default: 3)')
    parser.add_argument('--pricelist-pages', type=int, help='Number of pricelist pages to check (default: 1)')
    parser.add_argument('--verbose', '-v', action='store_true', help='Show detailed results for each page')
    
    args = parser.parse_args()
    
    if args.batch:
        # Run batch mode
        from batch_checker import run_daily_check
        
        # Build custom quotas from command line arguments
        custom_quotas = {}
        if args.main_pages is not None:
            custom_quotas['main'] = args.main_pages
        if args.category_pages is not None:
            custom_quotas['category'] = args.category_pages
        if args.object_pages is not None:
            custom_quotas['object'] = args.object_pages
        if args.service_pages is not None:
            custom_quotas['service'] = args.service_pages
        if args.pricelist_pages is not None:
            custom_quotas['pricelist'] = args.pricelist_pages
        
        run_daily_check(args.sitemap, args.rate_limit, custom_quotas if custom_quotas else None, args.verbose)
    elif args.website:
        # Run single page mode
        checker = SEOChecker(args.website)
        
        if checker.run_all_checks():
            checker.print_results()
        else:
            sys.exit(1)
    else:
        parser.print_help()
        print("\nExamples:")
        print("  python main.py example.com                    # Check single page")
        print("  python main.py --batch                        # Run daily batch check")
        print("  python main.py --batch --rate-limit 2.0       # Batch check with 2s rate limit")
        print("  python main.py --batch --service-pages 5      # Check 5 service pages instead of 3")
        print("  python main.py --batch --category-pages 0     # Skip category pages")
        print("  python main.py --batch --verbose              # Show detailed results for each page")


if __name__ == "__main__":
    main()
