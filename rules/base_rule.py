"""
Base Rule Class

All SEO rules should inherit from this class and implement the check method.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseRule(ABC):
    """Base class for all SEO rules"""
    
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
    
    @abstractmethod
    def check(self, soup, html_content: str, url: str) -> Dict[str, Any]:
        """
        Perform the SEO check
        
        Args:
            soup: BeautifulSoup object of the HTML content
            html_content: Raw HTML content as string
            url: The URL being checked
            
        Returns:
            Dict with 'status' and 'message' keys
            Status should be one of: "✅ PASS", "⚠️ WARNING", "❌ FAIL"
        """
        pass
    
    def __str__(self):
        return f"{self.name}: {self.description}"
