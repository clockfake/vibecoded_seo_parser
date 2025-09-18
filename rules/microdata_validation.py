"""
Microdata Validation Rule

Checks Google's structured data (JSON-LD) for service pages to ensure:
1. Price is not 0
2. ratingValue is not 0  
3. If reviewCount > 0, then review array should not be empty
"""

import json
import re
from .base_rule import BaseRule


class MicrodataValidationRule(BaseRule):
    """Rule to validate microdata for service pages"""
    
    def __init__(self):
        super().__init__(
            name="Microdata Validation",
            description="Validates Google's structured data for service pages (price, rating, reviews)"
        )
    
    def check(self, soup, html_content: str, url: str):
        """Check microdata validation for service pages"""
        
        # Only apply this rule to service pages
        if not self._is_service_page(url):
            return {
                'status': '✅ PASS',
                'message': 'Not a service page - microdata validation skipped'
            }
        
        # Find all JSON-LD scripts
        json_ld_scripts = soup.find_all('script', type='application/ld+json')
        
        if not json_ld_scripts:
            return {
                'status': '❌ FAIL',
                'message': 'No JSON-LD structured data found'
            }
        
        # Parse and validate each JSON-LD script
        validation_results = []
        product_schemas_found = 0
        
        for script in json_ld_scripts:
            try:
                # Parse JSON content
                json_content = script.string.strip()
                if not json_content:
                    continue
                
                # Handle both single objects and arrays
                try:
                    data = json.loads(json_content)
                except json.JSONDecodeError:
                    continue
                
                # Ensure data is a list for consistent processing
                if isinstance(data, dict):
                    data = [data]
                elif not isinstance(data, list):
                    continue
                
                # Check each schema in the JSON-LD
                for schema in data:
                    if not isinstance(schema, dict):
                        continue
                    
                    # Look for Product schema
                    schema_type = schema.get('@type', '')
                    if schema_type == 'Product':
                        product_schemas_found += 1
                        result = self._validate_product_schema(schema)
                        if result:
                            validation_results.append(result)
            
            except Exception as e:
                validation_results.append({
                    'status': '⚠️  WARNING',
                    'message': f'Error parsing JSON-LD: {str(e)}'
                })
        
        # If no Product schemas found
        if product_schemas_found == 0:
            return {
                'status': '❌ FAIL',
                'message': 'No Product schema found in JSON-LD structured data'
            }
        
        # Analyze validation results
        return self._analyze_validation_results(validation_results, product_schemas_found)
    
    def _is_service_page(self, url: str) -> bool:
        """Check if URL is a service page"""
        # Service pages: /service/service_slug/ (but not price pages)
        return bool(re.match(r'^https?://[^/]+/service/[^/]+/?$', url) and not url.endswith('/price'))
    
    def _validate_product_schema(self, schema: dict) -> dict:
        """Validate a single Product schema"""
        issues = []
        
        # Check price
        offers = schema.get('offers', {})
        if isinstance(offers, dict):
            price = offers.get('price', '')
            if price:
                # Extract numeric value from price string
                price_match = re.search(r'(\d+(?:\.\d+)?)', str(price))
                if price_match:
                    price_value = float(price_match.group(1))
                    if price_value == 0:
                        issues.append('Price is 0')
                else:
                    issues.append('Price format is invalid')
            else:
                issues.append('No price found in offers')
        else:
            issues.append('No offers section found')
        
        # Check rating (only if reviews exist)
        reviews = schema.get('review', [])
        has_reviews = reviews and len(reviews) > 0
        
        if has_reviews:
            # If there are reviews, rating should be present and valid
            aggregate_rating = schema.get('aggregateRating', {})
            if isinstance(aggregate_rating, dict):
                rating_value = aggregate_rating.get('ratingValue')
                if rating_value is not None:
                    try:
                        rating_float = float(rating_value)
                        if rating_float == 0:
                            issues.append('Rating value is 0')
                    except (ValueError, TypeError):
                        issues.append('Rating value format is invalid')
                else:
                    issues.append('No ratingValue found in aggregateRating (required when reviews exist)')
            else:
                issues.append('No aggregateRating section found (required when reviews exist)')
        # If no reviews, rating fields are optional and not checked
        
        # Check review consistency (only if aggregateRating exists)
        aggregate_rating = schema.get('aggregateRating', {})
        if isinstance(aggregate_rating, dict):
            review_count = aggregate_rating.get('reviewCount', 0)
            try:
                review_count_int = int(review_count)
                if review_count_int > 0:
                    if not reviews or len(reviews) == 0:
                        issues.append('reviewCount > 0 but no reviews found')
            except (ValueError, TypeError):
                issues.append('reviewCount format is invalid')
        # If no aggregateRating, review consistency is not checked
        
        # Return validation result
        if issues:
            return {
                'status': '❌ FAIL',
                'message': f'Product schema issues: {"; ".join(issues)}'
            }
        else:
            return {
                'status': '✅ PASS',
                'message': 'Product schema validation passed'
            }
    
    def _analyze_validation_results(self, results: list, product_schemas_found: int) -> dict:
        """Analyze all validation results and return overall status"""
        
        if not results:
            return {
                'status': '✅ PASS',
                'message': f'Found {product_schemas_found} Product schema(s) - all validations passed'
            }
        
        # Count different status types
        passed = sum(1 for r in results if r['status'] == '✅ PASS')
        failed = sum(1 for r in results if r['status'] == '❌ FAIL')
        warnings = sum(1 for r in results if r['status'] == '⚠️  WARNING')
        
        # Determine overall status
        if failed > 0:
            status = '❌ FAIL'
            message = f'Found {failed} Product schema(s) with issues out of {product_schemas_found} total'
        elif warnings > 0:
            status = '⚠️  WARNING'
            message = f'Found {warnings} Product schema(s) with warnings out of {product_schemas_found} total'
        else:
            status = '✅ PASS'
            message = f'All {product_schemas_found} Product schema(s) validation passed'
        
        # Add details about issues
        if failed > 0 or warnings > 0:
            issue_details = []
            for result in results:
                if result['status'] in ['❌ FAIL', '⚠️  WARNING']:
                    issue_details.append(result['message'])
            
            if issue_details:
                message += f" | Issues: {'; '.join(issue_details[:2])}"  # Show first 2 issues
                if len(issue_details) > 2:
                    message += f" (and {len(issue_details) - 2} more)"
        
        return {
            'status': status,
            'message': message
        }
