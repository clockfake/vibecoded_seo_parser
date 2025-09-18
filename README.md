# SEO Vitality Checker

A modular Python tool to check basic SEO elements of a website and provide a vitality report. The tool is designed to be easily expandable with custom rules.

## Features

- **Modular Rule System**: Easy to add new SEO checks
- **Automatic Rule Discovery**: Rules are automatically loaded from the `rules/` directory
- **Comprehensive Checks**: Built-in rules for common SEO issues
- **Extensible Architecture**: Add custom rules by simply creating new files

### Built-in Rules

- **H1 Element Check**: Ensures exactly one H1 element exists
- **Title Tag Check**: Validates title tag presence and length
- **Meta Description Check**: Checks for meta description and optimal length
- **Meta Keywords Check**: Warns about deprecated meta keywords
- **Heading Structure Check**: Validates logical heading hierarchy
- **Image Alt Text Check**: Ensures images have alt text for accessibility
- **Page Size Check**: Monitors page size for performance
- **Microdata Validation**: Validates Google's structured data for service pages (price, rating, reviews)
- **Zero Price Check**: Ensures no zero prices are displayed on the page

## Installation

1. Clone or download this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. (Optional) Set up Slack notifications:
   ```bash
   cp env.example .env
   # Edit .env file with your Slack webhook URL
   ```

## Usage

### Single Page Check

Run the script with a website URL as an argument:

```bash
python main.py example.com
```

Or with full URL:

```bash
python main.py https://example.com
```

### Daily Batch Check (Random Pages)

Run daily SEO checks on random pages from your sitemap:

```bash
python main.py --batch
```

Or with custom sitemap and rate limiting:

```bash
python main.py --batch --sitemap https://your-site.com/sitemap.xml --rate-limit 2.0
```

#### Custom Page Quotas

By default, the checker selects:

- 1 Main page
- 2 Category pages
- 2 Object pages
- 3 Service pages
- 1 Pricelist page

You can customize these quotas:

```bash
# Check more service pages
python main.py --batch --service-pages 5

# Skip category pages
python main.py --batch --category-pages 0

# Custom combination
python main.py --batch --main-pages 1 --category-pages 3 --service-pages 2
```

### Standalone Daily Robot

Use the dedicated daily robot script:

```bash
python daily_robot.py
```

This script is perfect for scheduling with cron:

```bash
# Add to crontab to run daily at 9 AM
0 9 * * * cd /path/to/vibe && python daily_robot.py
```

## Example Output

```
🔍 Analyzing: https://example.com
==================================================

📊 SEO VITALITY CHECK RESULTS
==================================================

H1 Elements:
  ✅ PASS Found 1 H1 element: 'Welcome to Example'

Title Tag:
  ✅ PASS Title: 'Example Domain'

Meta Description:
  ❌ FAIL No meta description found

Meta Keywords:
  ✅ PASS No meta keywords (good - they're deprecated)

Heading Structure:
  ✅ PASS Good heading structure: H1: 1, H2: 3

Image Alt Text:
  ✅ PASS All 2 images have alt text

Page Size:
  ✅ PASS Page size: 45.2 KB (good)

📈 SUMMARY:
  Total checks: 7
  ✅ Passed: 6
  ⚠️  Warnings: 0
  ❌ Failed: 1

⚠️  Issues found! Please address the failed checks for better SEO.
```

## Adding Custom Rules

The tool is designed to be easily expandable. To add a new SEO rule:

1. **Create a new file** in the `rules/` directory (e.g., `my_rule.py`)
2. **Copy the template** from `rules/example_rule.py`
3. **Implement your rule** by inheriting from `BaseRule`
4. **That's it!** The rule will be automatically discovered and loaded

See `RULE_TEMPLATE.md` for detailed instructions and examples.

### Example Custom Rule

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

## Project Structure

```
vibe/
├── main.py                 # Main application
├── daily_robot.py          # Standalone daily robot script
├── batch_checker.py        # Batch SEO checker with rate limiting
├── sitemap_parser.py       # Sitemap parser and URL classifier
├── slack_notifier.py       # Slack notification system
├── env.example             # Environment variables template
├── rules/                  # SEO rules directory
│   ├── __init__.py        # Package initialization
│   ├── base_rule.py       # Base rule class
│   ├── rule_registry.py   # Rule discovery and loading
│   ├── h1_elements.py     # H1 element check
│   ├── title_tag.py       # Title tag check
│   ├── meta_description.py # Meta description check
│   ├── meta_keywords.py   # Meta keywords check
│   ├── heading_structure.py # Heading structure check
│   ├── image_alt_text.py  # Image alt text check
│   ├── page_size.py       # Page size check
│   ├── microdata_validation.py # Microdata validation for service pages
│   └── zero_price_check.py # Zero price check
├── requirements.txt       # Dependencies
├── README.md             # This file
└── RULE_TEMPLATE.md      # Guide for adding rules
```

## Slack Notifications

The SEO checker can send notifications to Slack when errors are found. This is perfect for monitoring your website's SEO health.

### Setup

1. **Create a Slack App**:

   - Go to [api.slack.com/apps](https://api.slack.com/apps)
   - Click "Create New App" → "From scratch"
   - Name your app (e.g., "SEO Bot") and select your workspace

2. **Enable Incoming Webhooks**:

   - In your app settings, go to "Incoming Webhooks"
   - Toggle "Activate Incoming Webhooks" to On
   - Click "Add New Webhook to Workspace"
   - Choose the channel where you want notifications
   - Copy the webhook URL

3. **Configure the Bot**:

   ```bash
   cp env.example .env
   ```

   Edit `.env` file:

   ```bash
   SLACK_WEBHOOK_URL=https://hooks.slack.com/services/T00000000/B00000000/XXXXXXXXXXXXXXXXXXXXXXXX
   SLACK_CHANNEL=#seo-alerts  # Optional: override webhook's default channel
   SLACK_USERNAME=SEO Bot     # Optional: customize bot name
   SLACK_ICON=:robot_face:    # Optional: customize bot icon
   ```

### Notification Types

- **🚨 Error Notifications**: Sent when SEO issues are found
- **✅ Success Notifications**: Sent when all checks pass (optional)
- **💥 Failure Notifications**: Sent when the check process fails

### Example Slack Message

```
🚨 SEO Issues Found

Found 3 error(s) on 2 page(s):

🔗 https://hands.ru/service/cleaning/
• Title Tag: No title tag found
• Meta Description: No meta description found

🔗 https://hands.ru/service/repair/
• H1 Elements: No H1 element found

Check Type: Daily SEO Check
Timestamp: 2024-01-15 09:30:15
Pages Checked: 5
```

## Requirements

- Python 3.6+
- requests
- beautifulsoup4
- lxml
- python-dotenv (for Slack notifications)

## License

MIT License
