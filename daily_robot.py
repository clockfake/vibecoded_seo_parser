#!/usr/bin/env python3
"""
Daily SEO Robot

A standalone script to run daily SEO checks on random pages from your website.
This script can be scheduled with cron or run manually.
"""

import sys
import os
from datetime import datetime

# Add current directory to path so we can import our modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from batch_checker import run_daily_check


def main():
    """Main entry point for the daily robot"""
    print("🤖 Daily SEO Robot Starting...")
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    
    try:
        # Run the daily check with your sitemap
        results = run_daily_check(
            sitemap_url="https://hands.ru/sitemap.xml",
            rate_limit=1.0  # 1 second between requests
        )
        
        if results:
            print(f"\n✅ Daily SEO check completed successfully!")
            print(f"📊 Checked {len(results)} pages")
        else:
            print(f"\n❌ Daily SEO check failed!")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print(f"\n⏹️  Daily SEO check interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Daily SEO check failed with error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
