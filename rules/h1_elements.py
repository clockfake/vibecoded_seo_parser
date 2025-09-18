"""
H1 Elements Rule

Checks for proper H1 element usage - should have exactly one H1 element.
"""

from .base_rule import BaseRule


class H1ElementsRule(BaseRule):
    """Rule to check H1 element usage"""
    
    def __init__(self):
        super().__init__(
            name="H1 Elements",
            description="Ensures exactly one H1 element exists on the page"
        )
    
    def check(self, soup, html_content: str, url: str):
        """Check for H1 elements - should have exactly one"""
        h1_elements = soup.find_all('h1')
        count = len(h1_elements)
        
        if count == 0:
            status = "❌ FAIL"
            message = "No H1 element found"
        elif count == 1:
            status = "✅ PASS"
            message = f"Found 1 H1 element: '{h1_elements[0].get_text().strip()}'"
        else:
            status = "⚠️  WARNING"
            message = f"Found {count} H1 elements (should be exactly 1)"
        
        return {'status': status, 'message': message}
