"""
Zero Price Check Rule

Checks that the page does not contain any zero prices in the HTML content.
Looks for common price display patterns and validates they are not zero.
"""

import re
from .base_rule import BaseRule


class ZeroPriceCheckRule(BaseRule):
    """Rule to check for zero prices on the page"""
    
    def __init__(self):
        super().__init__(
            name="Zero Price Check",
            description="Ensures no zero prices are displayed on the page"
        )
    
    def check(self, soup, html_content: str, url: str):
        """Check for zero prices on the page"""
        
        # Skip check for custom service pages where zero price is expected
        if self._is_custom_service_page(url):
            return {
                'status': '✅ PASS',
                'message': 'Custom service page - zero price check skipped (zero price expected)'
            }
        
        # Define patterns to look for zero prices
        zero_price_patterns = [
            # Your specific example
            r'<span[^>]*class="[^"]*price[^"]*"[^>]*>0(\.0+|,0+)?</span>',
            r'<span[^>]*data-shmid="price-amount"[^>]*>0(\.0+|,0+)?</span>',
            
            # Common price patterns
            r'<span[^>]*class="[^"]*price[^"]*"[^>]*>\s*0(\.0+|,0+)?\s*</span>',
            r'<div[^>]*class="[^"]*price[^"]*"[^>]*>\s*0(\.0+|,0+)?\s*</div>',
            r'<span[^>]*class="[^"]*amount[^"]*"[^>]*>\s*0(\.0+|,0+)?\s*</span>',
            r'<div[^>]*class="[^"]*amount[^"]*"[^>]*>\s*0(\.0+|,0+)?\s*</div>',
            
            # Price with currency
            r'<span[^>]*class="[^"]*price[^"]*"[^>]*>\s*0(\.0+|,0+)?\s*[₽$€£¥]</span>',
            r'<div[^>]*class="[^"]*price[^"]*"[^>]*>\s*0(\.0+|,0+)?\s*[₽$€£¥]</div>',
            
            # Price with "руб" or "рублей"
            r'<span[^>]*class="[^"]*price[^"]*"[^>]*>\s*0(\.0+|,0+)?\s*руб</span>',
            r'<span[^>]*class="[^"]*price[^"]*"[^>]*>\s*0(\.0+|,0+)?\s*рублей</span>',
            
            # Generic patterns for price elements
            r'<[^>]*class="[^"]*price[^"]*"[^>]*>\s*0(\.0+|,0+)?\s*</[^>]*>',
            r'<[^>]*class="[^"]*cost[^"]*"[^>]*>\s*0(\.0+|,0+)?\s*</[^>]*>',
            r'<[^>]*class="[^"]*amount[^"]*"[^>]*>\s*0(\.0+|,0+)?\s*</[^>]*>',
        ]
        
        found_zero_prices = []
        
        # Check each pattern
        for pattern in zero_price_patterns:
            matches = re.finditer(pattern, html_content, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                # Get the full match
                full_match = match.group(0)
                # Clean up the match for display
                clean_match = re.sub(r'\s+', ' ', full_match.strip())
                if clean_match not in found_zero_prices:
                    found_zero_prices.append(clean_match)
        
        # Also check for specific data attributes
        price_elements = soup.find_all(['span', 'div'], class_=re.compile(r'price|amount|cost', re.I))
        for element in price_elements:
            text_content = element.get_text().strip()
            # Check if the text content is just "0" or "0" with currency or decimal zeros
            if re.match(r'^\s*0(\.0+|,0+)?\s*([₽$€£¥]|руб|рублей)?\s*$', text_content, re.I):
                # Get the full HTML element
                element_html = str(element)
                clean_element = re.sub(r'\s+', ' ', element_html.strip())
                if clean_element not in found_zero_prices:
                    found_zero_prices.append(clean_element)
        
        # Check for data attributes specifically
        price_data_elements = soup.find_all(attrs={'data-shmid': re.compile(r'price', re.I)})
        for element in price_data_elements:
            text_content = element.get_text().strip()
            if re.match(r'^\s*0(\.0+|,0+)?\s*$', text_content):
                element_html = str(element)
                clean_element = re.sub(r'\s+', ' ', element_html.strip())
                if clean_element not in found_zero_prices:
                    found_zero_prices.append(clean_element)
        
        # Analyze results
        if found_zero_prices:
            # Limit the number of examples shown
            examples = found_zero_prices[:3]
            examples_text = '; '.join(examples)
            if len(found_zero_prices) > 3:
                examples_text += f' (and {len(found_zero_prices) - 3} more)'
            
            return {
                'status': '❌ FAIL',
                'message': f'Found {len(found_zero_prices)} zero price(s) on page: {examples_text}'
            }
        else:
            return {
                'status': '✅ PASS',
                'message': 'No zero prices found on page'
            }
    
    def _is_custom_service_page(self, url: str) -> bool:
        """Check if this is a custom service page where zero price is expected"""
        import re
        
        # Check for custom service page pattern
        # Matches URLs like: /service/custom/ or /service/custom
        custom_service_pattern = r'/service/custom/?$'
        
        return bool(re.search(custom_service_pattern, url))
