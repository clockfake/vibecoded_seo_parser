"""
Heading Structure Rule

Checks for proper heading hierarchy and structure.
"""

from .base_rule import BaseRule


class HeadingStructureRule(BaseRule):
    """Rule to check heading structure"""
    
    def __init__(self):
        super().__init__(
            name="Heading Structure",
            description="Validates logical heading hierarchy (H1, H2, H3, etc.)"
        )
    
    def check(self, soup, html_content: str, url: str):
        """Check heading structure (H1, H2, H3, etc.)"""
        headings = {}
        for i in range(1, 7):
            headings[f'H{i}'] = len(soup.find_all(f'h{i}'))
        
        # Check if headings follow logical hierarchy
        has_h1 = headings['H1'] > 0
        h2_before_h1 = False
        
        if has_h1:
            h1_pos = soup.find('h1').sourceline if soup.find('h1') else 0
            h2_elements = soup.find_all('h2')
            if h2_elements:
                h2_pos = h2_elements[0].sourceline if h2_elements[0] else 0
                h2_before_h1 = h2_pos < h1_pos
        
        if not has_h1:
            status = "❌ FAIL"
            message = "No H1 element found"
        elif h2_before_h1:
            status = "⚠️  WARNING"
            message = "H2 elements found before H1"
        else:
            status = "✅ PASS"
            message = f"Good heading structure: {', '.join([f'{k}: {v}' for k, v in headings.items() if v > 0])}"
        
        return {'status': status, 'message': message}
