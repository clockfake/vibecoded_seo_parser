"""
Meta Keywords Rule

Checks for deprecated meta keywords usage.
"""

from .base_rule import BaseRule


class MetaKeywordsRule(BaseRule):
    """Rule to check meta keywords (deprecated)"""
    
    def __init__(self):
        super().__init__(
            name="Meta Keywords",
            description="Warns about deprecated meta keywords usage"
        )
    
    def check(self, soup, html_content: str, url: str):
        """Check for meta keywords (deprecated but still checked)"""
        meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
        
        if meta_keywords:
            status = "⚠️  WARNING"
            message = "Meta keywords found (deprecated SEO practice)"
        else:
            status = "✅ PASS"
            message = "No meta keywords (good - they're deprecated)"
        
        return {'status': status, 'message': message}
