# How to Add New SEO Rules

The SEO checker is now modular and expandable! Here's how to add your own custom rules:

## Quick Start

1. **Create a new rule file** in the `rules/` directory:

   ```bash
   cp rules/example_rule.py rules/my_custom_rule.py
   ```

2. **Edit the file** and implement your rule:

   ```python
   from .base_rule import BaseRule

   class MyCustomRule(BaseRule):
       def __init__(self):
           super().__init__(
               name="My Custom Rule",
               description="Checks for something specific"
           )

       def check(self, soup, html_content: str, url: str):
           # Your logic here
           return {'status': '✅ PASS', 'message': 'All good!'}
   ```

3. **That's it!** The rule will be automatically discovered and loaded.

## Rule Structure

Every rule must:

- Inherit from `BaseRule`
- Have a unique class name
- Implement the `check()` method
- Return a dict with `status` and `message` keys

## Status Values

Use these status values:

- `"✅ PASS"` - Rule passed
- `"⚠️ WARNING"` - Rule has issues but not critical
- `"❌ FAIL"` - Rule failed (critical issue)

## Available Data

In your `check()` method, you have access to:

- `soup` - BeautifulSoup object for easy HTML parsing
- `html_content` - Raw HTML as string
- `url` - The URL being checked

## Common Patterns

### Check for specific elements:

```python
element = soup.find('tag', class_='class-name')
if element:
    # Found it
```

### Count elements:

```python
count = len(soup.find_all('tag'))
```

### Check text content:

```python
text = soup.get_text()
if 'keyword' in text.lower():
    # Found keyword
```

### Check attributes:

```python
link = soup.find('a')
if link and link.get('href'):
    href = link.get('href')
```

## Example Rules

Look at the existing rules in the `rules/` directory for inspiration:

- `h1_elements.py` - Simple element counting
- `title_tag.py` - Text length validation
- `meta_description.py` - Meta tag checking
- `image_alt_text.py` - Multiple element validation

## Testing Your Rule

Run the checker to test your new rule:

```bash
python main.py example.com
```

Your rule will appear in the output automatically!
