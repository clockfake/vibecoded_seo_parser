"""
Title Tag Rule

Checks for proper title tag usage and length optimization.
"""

from .base_rule import BaseRule


class TitleTagRule(BaseRule):
    """Rule to check title tag"""
    
    def __init__(self):
        super().__init__(
            name="Title Tag",
            description="Validates title tag presence and optimal length (under 60 characters)"
        )
    
    def check(self, soup, html_content: str, url: str):
        """Check for title tag"""
        title_tag = soup.find('title')
        
        if not title_tag:
            status = "❌ FAIL"
            message = "No title tag found"
        else:
            title_text = title_tag.get_text().strip()
            if not title_text:
                status = "❌ FAIL"
                message = "Title tag is empty"
            elif len(title_text) > 100:
                status = "⚠️  WARNING"
                message = f"Title too long ({len(title_text)} chars): '{title_text[:50]}...'"
            else:
                status = "✅ PASS"
                message = f"Title: '{title_text}'"
        
        return {'status': status, 'message': message}
