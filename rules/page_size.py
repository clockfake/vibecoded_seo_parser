"""
Page Size Rule

Checks page size for performance optimization.
"""

from .base_rule import BaseRule


class PageSizeRule(BaseRule):
    """Rule to check page size"""
    
    def __init__(self):
        super().__init__(
            name="Page Size",
            description="Monitors page size for performance (under 100KB is good)"
        )
    
    def check(self, soup, html_content: str, url: str):
        """Check page size"""
        page_size = len(html_content.encode('utf-8'))
        size_kb = page_size / 1024
        
        if size_kb < 400:
            status = "✅ PASS"
            message = f"Page size: {size_kb:.1f} KB (good)"
        elif size_kb < 800:
            status = "⚠️  WARNING"
            message = f"Page size: {size_kb:.1f} KB (acceptable)"
        else:
            status = "❌ FAIL"
            message = f"Page size: {size_kb:.1f} KB (too large)"
        
        return {'status': status, 'message': message}
