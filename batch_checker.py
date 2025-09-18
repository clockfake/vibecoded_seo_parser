"""
Batch SEO Checker

Runs SEO checks on multiple pages with rate limiting and comprehensive reporting.
"""

import time
import json
from datetime import datetime
from typing import List, Dict, Any
from sitemap_parser import SitemapParser, URLClassifier, RandomPageSelector
from main import SEOChecker
from slack_notifier import SlackNotifier


class BatchSEOChecker:
    """Runs SEO checks on multiple pages with rate limiting"""
    
    def __init__(self, rate_limit_seconds: float = 1.0):
        self.rate_limit_seconds = rate_limit_seconds
        self.results = []
        self.start_time = None
        self.end_time = None
        self.slack_notifier = SlackNotifier()
    
    def check_single_page(self, url: str, page_info: Dict[str, str] = None, verbose: bool = False) -> Dict[str, Any]:
        """Check a single page and return results"""
        print(f"\n🔍 Checking: {url}")
        if page_info:
            priority = page_info.get('priority', 'N/A')
            print(f"   Priority: {priority}")
        
        checker = SEOChecker(url)
        
        if checker.run_all_checks():
            # Get the results
            page_results = {
                'url': url,
                'page_info': page_info or {},
                'timestamp': datetime.now().isoformat(),
                'seo_results': checker.results,
                'summary': self._calculate_summary(checker.results)
            }
            
            # Print page summary
            self._print_page_summary(page_results)
            
            # Print detailed results if verbose mode
            if verbose:
                self._print_detailed_results(page_results)
            
            return page_results
        else:
            return {
                'url': url,
                'page_info': page_info or {},
                'timestamp': datetime.now().isoformat(),
                'error': 'Failed to fetch page',
                'seo_results': {},
                'summary': {'total': 0, 'passed': 0, 'warnings': 0, 'failed': 0}
            }
    
    def _calculate_summary(self, seo_results: Dict[str, Dict[str, str]]) -> Dict[str, int]:
        """Calculate summary statistics for a page"""
        total = len(seo_results)
        passed = sum(1 for r in seo_results.values() if "✅" in r['status'])
        warnings = sum(1 for r in seo_results.values() if "⚠️" in r['status'])
        failed = sum(1 for r in seo_results.values() if "❌" in r['status'])
        
        return {
            'total': total,
            'passed': passed,
            'warnings': warnings,
            'failed': failed
        }
    
    def _print_page_summary(self, page_results: Dict[str, Any]):
        """Print a detailed summary for a single page"""
        summary = page_results['summary']
        seo_results = page_results.get('seo_results', {})
        
        print(f"   📊 Results: {summary['passed']}✅ {summary['warnings']}⚠️ {summary['failed']}❌")
        
        if summary['failed'] > 0:
            print(f"   ❌ {summary['failed']} critical issues found:")
            # Show failed rules
            for rule_name, rule_result in seo_results.items():
                if '❌' in rule_result.get('status', ''):
                    print(f"      • {rule_name}: {rule_result.get('message', 'Unknown error')}")
        
        if summary['warnings'] > 0:
            print(f"   ⚠️  {summary['warnings']} warnings found:")
            # Show warning rules
            for rule_name, rule_result in seo_results.items():
                if '⚠️' in rule_result.get('status', ''):
                    print(f"      • {rule_name}: {rule_result.get('message', 'Unknown warning')}")
        
        if summary['failed'] == 0 and summary['warnings'] == 0:
            print("   ✅ All checks passed!")
    
    def _print_detailed_results(self, page_results: Dict[str, Any]):
        """Print detailed results for a single page"""
        seo_results = page_results.get('seo_results', {})
        
        print(f"   📋 Detailed Results:")
        for rule_name, rule_result in seo_results.items():
            status = rule_result.get('status', '')
            message = rule_result.get('message', '')
            print(f"      {status} {rule_name}: {message}")
    
    def check_pages(self, pages: List[Dict[str, str]], verbose: bool = False) -> List[Dict[str, Any]]:
        """Check multiple pages with rate limiting"""
        self.start_time = datetime.now()
        self.results = []
        
        print(f"🚀 Starting batch SEO check for {len(pages)} pages")
        print(f"⏱️  Rate limit: {self.rate_limit_seconds} second(s) between requests")
        print("=" * 60)
        
        for i, page in enumerate(pages, 1):
            url = page.get('url', '')
            page_info = {k: v for k, v in page.items() if k != 'url'}
            
            print(f"\n📄 Page {i}/{len(pages)}")
            
            # Check the page
            result = self.check_single_page(url, page_info, verbose)
            self.results.append(result)
            
            # Rate limiting (except for the last page)
            if i < len(pages):
                print(f"⏳ Waiting {self.rate_limit_seconds} second(s)...")
                time.sleep(self.rate_limit_seconds)
        
        self.end_time = datetime.now()
        
        # Send Slack notification if there are errors
        if self.slack_notifier.has_errors(self.results):
            print(f"\n📱 Sending Slack notification for errors found...")
            self.slack_notifier.send_notification(self.results, "Daily SEO Check")
        
        return self.results
    
    def print_batch_summary(self):
        """Print comprehensive summary of all checked pages"""
        if not self.results:
            print("❌ No results to summarize")
            return
        
        duration = (self.end_time - self.start_time).total_seconds()
        
        print(f"\n🎯 BATCH SEO CHECK SUMMARY")
        print("=" * 60)
        print(f"📅 Date: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"⏱️  Duration: {duration:.1f} seconds")
        print(f"📄 Pages checked: {len(self.results)}")
        
        # Overall statistics
        total_checks = sum(r['summary']['total'] for r in self.results)
        total_passed = sum(r['summary']['passed'] for r in self.results)
        total_warnings = sum(r['summary']['warnings'] for r in self.results)
        total_failed = sum(r['summary']['failed'] for r in self.results)
        
        print(f"\n📊 Overall Statistics:")
        print(f"  Total checks: {total_checks}")
        print(f"  ✅ Passed: {total_passed} ({total_passed/total_checks*100:.1f}%)")
        print(f"  ⚠️  Warnings: {total_warnings} ({total_warnings/total_checks*100:.1f}%)")
        print(f"  ❌ Failed: {total_failed} ({total_failed/total_checks*100:.1f}%)")
        
        # Page-by-page breakdown
        print(f"\n📋 Page-by-Page Results:")
        print("-" * 60)
        
        for i, result in enumerate(self.results, 1):
            url = result['url']
            summary = result['summary']
            status_icon = "✅" if summary['failed'] == 0 else "❌" if summary['failed'] > 0 else "⚠️"
            
            print(f"{i:2d}. {status_icon} {url}")
            print(f"    {summary['passed']}✅ {summary['warnings']}⚠️ {summary['failed']}❌")
        
        # Critical issues summary with detailed breakdown
        critical_pages = [r for r in self.results if r['summary']['failed'] > 0]
        if critical_pages:
            print(f"\n🚨 Pages with Critical Issues ({len(critical_pages)}):")
            for result in critical_pages:
                url = result['url']
                failed_count = result['summary']['failed']
                print(f"  ❌ {url} ({failed_count} critical issues)")
                
                # Show specific failed rules
                seo_results = result.get('seo_results', {})
                for rule_name, rule_result in seo_results.items():
                    if '❌' in rule_result.get('status', ''):
                        print(f"      • {rule_name}: {rule_result.get('message', 'Unknown error')}")
        
        # Warning summary
        warning_pages = [r for r in self.results if r['summary']['warnings'] > 0 and r['summary']['failed'] == 0]
        if warning_pages:
            print(f"\n⚠️  Pages with Warnings ({len(warning_pages)}):")
            for result in warning_pages:
                url = result['url']
                warning_count = result['summary']['warnings']
                print(f"  ⚠️  {url} ({warning_count} warnings)")
                
                # Show specific warning rules
                seo_results = result.get('seo_results', {})
                for rule_name, rule_result in seo_results.items():
                    if '⚠️' in rule_result.get('status', ''):
                        print(f"      • {rule_name}: {rule_result.get('message', 'Unknown warning')}")
        
        # Best performing pages
        perfect_pages = [r for r in self.results if r['summary']['failed'] == 0 and r['summary']['warnings'] == 0]
        if perfect_pages:
            print(f"\n🌟 Perfect Pages ({len(perfect_pages)}):")
            for result in perfect_pages:
                url = result['url']
                print(f"  ✅ {url}")
        
        # Rule failure analysis
        self._print_rule_failure_analysis()
    
    def _print_rule_failure_analysis(self):
        """Print analysis of which rules fail most frequently"""
        if not self.results:
            return
        
        # Count rule failures across all pages
        rule_failures = {}
        rule_warnings = {}
        total_pages = len(self.results)
        
        for result in self.results:
            seo_results = result.get('seo_results', {})
            for rule_name, rule_result in seo_results.items():
                status = rule_result.get('status', '')
                
                if '❌' in status:
                    if rule_name not in rule_failures:
                        rule_failures[rule_name] = 0
                    rule_failures[rule_name] += 1
                elif '⚠️' in status:
                    if rule_name not in rule_warnings:
                        rule_warnings[rule_name] = 0
                    rule_warnings[rule_name] += 1
        
        # Print rule failure analysis
        if rule_failures:
            print(f"\n📈 Rule Failure Analysis:")
            print("-" * 40)
            sorted_failures = sorted(rule_failures.items(), key=lambda x: x[1], reverse=True)
            for rule_name, failure_count in sorted_failures:
                percentage = (failure_count / total_pages) * 100
                print(f"  ❌ {rule_name}: {failure_count}/{total_pages} pages ({percentage:.1f}%)")
        
        if rule_warnings:
            print(f"\n📊 Rule Warning Analysis:")
            print("-" * 40)
            sorted_warnings = sorted(rule_warnings.items(), key=lambda x: x[1], reverse=True)
            for rule_name, warning_count in sorted_warnings:
                percentage = (warning_count / total_pages) * 100
                print(f"  ⚠️  {rule_name}: {warning_count}/{total_pages} pages ({percentage:.1f}%)")
    
    def save_results(self, filename: str = None):
        pass


def run_daily_check(sitemap_url: str = "https://hands.ru/sitemap.xml", rate_limit: float = 1.0, custom_quotas: Dict[str, int] = None, verbose: bool = False):
    """Run the daily SEO check with random page selection"""
    print("🤖 Daily SEO Check Robot")
    print("=" * 40)
    
    slack_notifier = SlackNotifier()
    
    try:
        # Parse sitemap and select random pages
        print("📥 Fetching sitemap...")
        parser = SitemapParser()
        urls = parser.get_all_urls(sitemap_url)
        
        if not urls:
            error_msg = "No URLs found in sitemap"
            print(f"❌ {error_msg}")
            slack_notifier.send_error_notification(error_msg, "Daily SEO Check")
            return
        
        # Classify and select pages
        classifier = URLClassifier()
        categories = classifier.categorize_urls(urls)
        classifier.print_categories_summary(categories)
        
        selector = RandomPageSelector(custom_quotas)
        selector.print_quotas()
        selected_pages = selector.select_random_pages(categories)
        selector.print_selection_summary(selected_pages)
        
        if not selected_pages:
            error_msg = "No pages selected for checking"
            print(f"❌ {error_msg}")
            slack_notifier.send_error_notification(error_msg, "Daily SEO Check")
            return
        
        # Run batch SEO check
        print(f"\n🚀 Starting SEO checks...")
        batch_checker = BatchSEOChecker(rate_limit_seconds=rate_limit)
        results = batch_checker.check_pages(selected_pages, verbose=verbose)
        
        # Print summary and save results
        batch_checker.print_batch_summary()
        batch_checker.save_results()
        
        return results
        
    except Exception as e:
        error_msg = f"Daily SEO check failed with error: {str(e)}"
        print(f"💥 {error_msg}")
        slack_notifier.send_error_notification(error_msg, "Daily SEO Check")
        raise


if __name__ == "__main__":
    run_daily_check()
