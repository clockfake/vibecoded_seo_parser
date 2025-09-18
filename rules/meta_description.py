"""
Meta Description Rule

Checks for meta description presence and optimal length.
"""

from .base_rule import BaseRule


class MetaDescriptionRule(BaseRule):
    """Rule to check meta description"""
    
    def __init__(self):
        super().__init__(
            name="Meta Description",
            description="Checks for meta description presence and optimal length (under 160 characters)"
        )
    
    def check(self, soup, html_content: str, url: str):
        """Check for meta description"""
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        
        if not meta_desc:
            status = "❌ FAIL"
            message = "No meta description found"
        else:
            desc_content = meta_desc.get('content', '').strip()
            if not desc_content:
                status = "❌ FAIL"
                message = "Meta description is empty"
            elif len(desc_content) > 160:
                status = "⚠️  WARNING"
                message = f"Meta description too long ({len(desc_content)} chars): '{desc_content[:50]}...'"
            else:
                status = "✅ PASS"
                message = f"Meta description: '{desc_content}'"
        
        return {'status': status, 'message': message}
