"""
Sitemap Parser

Parses sitemap XML files (including compressed .gz files) to extract URLs
and categorize them by page type.
"""

import requests
import gzip
import xml.etree.ElementTree as ET
from typing import List, Dict, Set
import re
import time
from urllib.parse import urlparse


class SitemapParser:
    """Parser for sitemap XML files"""
    
    def __init__(self, base_url: str = "https://hands.ru"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def fetch_sitemap_index(self, sitemap_url: str) -> List[str]:
        """Fetch sitemap index and return list of individual sitemap URLs"""
        try:
            response = self.session.get(sitemap_url, timeout=10)
            response.raise_for_status()
            
            root = ET.fromstring(response.content)
            sitemap_urls = []
            
            # Handle both sitemapindex and urlset
            if root.tag.endswith('sitemapindex'):
                for sitemap in root.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}sitemap'):
                    loc = sitemap.find('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')
                    if loc is not None:
                        sitemap_urls.append(loc.text)
            elif root.tag.endswith('urlset'):
                # Single sitemap, return the original URL
                sitemap_urls.append(sitemap_url)
            
            return sitemap_urls
            
        except Exception as e:
            print(f"Error fetching sitemap index: {e}")
            return []
    
    def fetch_sitemap_content(self, sitemap_url: str) -> str:
        """Fetch and decompress sitemap content if needed"""
        try:
            response = self.session.get(sitemap_url, timeout=30)
            response.raise_for_status()
            
            # Check if it's a gzipped file
            if sitemap_url.endswith('.gz') or response.headers.get('content-encoding') == 'gzip':
                return gzip.decompress(response.content).decode('utf-8')
            else:
                return response.text
                
        except Exception as e:
            print(f"Error fetching sitemap content from {sitemap_url}: {e}")
            return ""
    
    def parse_sitemap_urls(self, sitemap_content: str) -> List[Dict[str, str]]:
        """Parse sitemap XML content and extract URLs with metadata"""
        urls = []
        
        try:
            root = ET.fromstring(sitemap_content)
            
            for url_elem in root.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}url'):
                url_data = {}
                
                loc = url_elem.find('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')
                if loc is not None:
                    url_data['url'] = loc.text
                
                priority = url_elem.find('{http://www.sitemaps.org/schemas/sitemap/0.9}priority')
                if priority is not None:
                    url_data['priority'] = float(priority.text)
                
                lastmod = url_elem.find('{http://www.sitemaps.org/schemas/sitemap/0.9}lastmod')
                if lastmod is not None:
                    url_data['lastmod'] = lastmod.text
                
                changefreq = url_elem.find('{http://www.sitemaps.org/schemas/sitemap/0.9}changefreq')
                if changefreq is not None:
                    url_data['changefreq'] = changefreq.text
                
                if 'url' in url_data:
                    urls.append(url_data)
                    
        except Exception as e:
            print(f"Error parsing sitemap XML: {e}")
        
        return urls
    
    def get_all_urls(self, sitemap_url: str) -> List[Dict[str, str]]:
        """Get all URLs from a sitemap (including sitemap index)"""
        print(f"🔍 Fetching sitemap from: {sitemap_url}")
        
        # First, get the sitemap index
        sitemap_urls = self.fetch_sitemap_index(sitemap_url)
        
        if not sitemap_urls:
            print("❌ No sitemaps found")
            return []
        
        print(f"📋 Found {len(sitemap_urls)} sitemap(s)")
        
        all_urls = []
        
        for i, sitemap_url in enumerate(sitemap_urls, 1):
            print(f"📥 Processing sitemap {i}/{len(sitemap_urls)}: {sitemap_url}")
            
            # Fetch sitemap content
            content = self.fetch_sitemap_content(sitemap_url)
            if not content:
                continue
            
            # Parse URLs
            urls = self.parse_sitemap_urls(content)
            all_urls.extend(urls)
            
            print(f"   ✅ Extracted {len(urls)} URLs")
            
            # Rate limiting
            if i < len(sitemap_urls):
                time.sleep(1)
        
        print(f"🎯 Total URLs extracted: {len(all_urls)}")
        return all_urls


class URLClassifier:
    """Classifies URLs by page type based on URL patterns"""
    
    def __init__(self, base_url: str = "https://hands.ru"):
        self.base_url = base_url
        self.domain = urlparse(base_url).netloc
    
    def classify_url(self, url: str) -> str:
        """Classify a URL by page type"""
        # Remove domain and get path
        parsed = urlparse(url)
        if parsed.netloc != self.domain:
            return "external"
        
        path = parsed.path.rstrip('/')
        
        # Main page
        if path == '' or path == '/':
            return "main"
        
        # Category pages: /category/category_slug/
        if re.match(r'^/category/[^/]+/?$', path):
            return "category"
        
        # Object pages: /object/object_id/ or similar patterns
        if re.match(r'^/object/\d+/?$', path) or re.match(r'^/[^/]+/\d+/?$', path):
            return "object"
        
        # Service pages: /service/service_slug/ (but not price pages)
        if re.match(r'^/service/[^/]+/?$', path) and not path.endswith('/price'):
            return "service"
        
        # Pricelist pages: /service/service_slug/price/
        if re.match(r'^/service/[^/]+/price/?$', path):
            return "pricelist"
        
        # Other pages
        return "other"
    
    def categorize_urls(self, urls: List[Dict[str, str]]) -> Dict[str, List[Dict[str, str]]]:
        """Categorize a list of URLs by page type"""
        categories = {
            "main": [],
            "category": [],
            "object": [],
            "service": [],
            "pricelist": [],
            "other": []
        }
        
        for url_data in urls:
            url = url_data.get('url', '')
            page_type = self.classify_url(url)
            categories[page_type].append(url_data)
        
        return categories
    
    def print_categories_summary(self, categories: Dict[str, List[Dict[str, str]]]):
        """Print a summary of categorized URLs"""
        print("\n📊 URL Categories Summary:")
        print("=" * 40)
        
        for category, urls in categories.items():
            if urls:
                print(f"  {category.capitalize()}: {len(urls)} URLs")
                # Show first few examples
                examples = [url['url'] for url in urls[:3]]
                for example in examples:
                    print(f"    - {example}")
                if len(urls) > 3:
                    print(f"    ... and {len(urls) - 3} more")
                print()


class RandomPageSelector:
    """Selects random pages from categorized URLs"""
    
    # Page quotas - easily configurable constants
    MAIN_PAGES = 1
    CATEGORY_PAGES = 2
    OBJECT_PAGES = 2
    SERVICE_PAGES = 10
    PRICELIST_PAGES = 5
    
    def __init__(self, custom_quotas: Dict[str, int] = None):
        """
        Initialize page selector with optional custom quotas
        
        Args:
            custom_quotas: Dict with custom page quotas, e.g. {"category": 5, "service": 2}
        """
        self.selection_quota = {
            "main": self.MAIN_PAGES,
            "category": self.CATEGORY_PAGES,
            "object": self.OBJECT_PAGES,
            "service": self.SERVICE_PAGES,
            "pricelist": self.PRICELIST_PAGES
        }
        
        # Override with custom quotas if provided
        if custom_quotas:
            for page_type, quota in custom_quotas.items():
                if page_type in self.selection_quota:
                    self.selection_quota[page_type] = quota
                    print(f"📝 Custom quota set: {page_type} = {quota}")
    
    def get_total_quota(self) -> int:
        """Get total number of pages that will be selected"""
        return sum(self.selection_quota.values())
    
    def print_quotas(self):
        """Print current page quotas"""
        print(f"\n📋 Current Page Quotas:")
        print("=" * 30)
        for page_type, quota in self.selection_quota.items():
            print(f"  {page_type.capitalize()}: {quota}")
        print(f"  Total: {self.get_total_quota()}")
    
    def select_random_pages(self, categories: Dict[str, List[Dict[str, str]]]) -> List[Dict[str, str]]:
        """Select random pages according to the quota"""
        import random
        
        selected_pages = []
        
        for page_type, quota in self.selection_quota.items():
            available_urls = categories.get(page_type, [])
            
            if not available_urls:
                print(f"⚠️  No {page_type} pages available")
                continue
            
            # Select random pages (up to quota)
            selected_count = min(quota, len(available_urls))
            selected = random.sample(available_urls, selected_count)
            selected_pages.extend(selected)
            
            print(f"✅ Selected {selected_count} {page_type} page(s)")
        
        return selected_pages
    
    def print_selection_summary(self, selected_pages: List[Dict[str, str]]):
        """Print summary of selected pages"""
        print(f"\n🎯 Selected {len(selected_pages)} pages for SEO check:")
        print("=" * 50)
        
        for i, page in enumerate(selected_pages, 1):
            url = page.get('url', '')
            priority = page.get('priority', 'N/A')
            print(f"{i:2d}. {url} (priority: {priority})")


def main():
    """Example usage of the sitemap parser"""
    sitemap_url = "https://hands.ru/sitemap.xml"
    
    # Parse sitemap
    parser = SitemapParser()
    urls = parser.get_all_urls(sitemap_url)
    
    if not urls:
        print("❌ No URLs found")
        return
    
    # Classify URLs
    classifier = URLClassifier()
    categories = classifier.categorize_urls(urls)
    classifier.print_categories_summary(categories)
    
    # Select random pages
    selector = RandomPageSelector()
    selected_pages = selector.select_random_pages(categories)
    selector.print_selection_summary(selected_pages)


if __name__ == "__main__":
    main()
