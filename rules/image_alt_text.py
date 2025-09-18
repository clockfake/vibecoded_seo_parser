"""
Image Alt Text Rule

Checks if images have alt text for accessibility and SEO.
"""

from .base_rule import BaseRule


class ImageAltTextRule(BaseRule):
    """Rule to check image alt text"""
    
    def __init__(self):
        super().__init__(
            name="Image Alt Text",
            description="Ensures images have alt text for accessibility and SEO"
        )
    
    def check(self, soup, html_content: str, url: str):
        """Check if images have alt text"""
        images = soup.find_all('img')
        total_images = len(images)
        images_without_alt = [img for img in images if not img.get('alt')]
        
        if total_images == 0:
            status = "✅ PASS"
            message = "No images found"
        elif len(images_without_alt) == 0:
            status = "✅ PASS"
            message = f"All {total_images} images have alt text"
        elif len(images_without_alt) == total_images:
            status = "❌ FAIL"
            message = f"None of the {total_images} images have alt text"
        else:
            status = "⚠️  WARNING"
            message = f"{len(images_without_alt)} out of {total_images} images missing alt text"
        
        return {'status': status, 'message': message}
