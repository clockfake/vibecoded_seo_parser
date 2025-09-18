"""
Slack Notifier

Sends notifications to Slack when SEO checks find errors.
"""

import os
import json
import requests
from datetime import datetime
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv


class SlackNotifier:
    """Handles Slack notifications for SEO check results"""
    
    def __init__(self):
        # Load environment variables
        load_dotenv()
        
        self.webhook_url = os.getenv('SLACK_WEBHOOK_URL')
        self.channel = os.getenv('SLACK_CHANNEL')
        self.username = os.getenv('SLACK_USERNAME', 'SEO Bot')
        self.icon = os.getenv('SLACK_ICON', ':robot_face:')
        
        self.enabled = bool(self.webhook_url)
        
        if self.enabled:
            print(f"📱 Slack notifications enabled (webhook configured)")
        else:
            print(f"📱 Slack notifications disabled (no webhook URL found)")
    
    def has_errors(self, results: List[Dict[str, Any]]) -> bool:
        """Check if any results contain errors"""
        for result in results:
            if 'error' in result:
                return True
            
            seo_results = result.get('seo_results', {})
            for check_result in seo_results.values():
                if '❌' in check_result.get('status', ''):
                    return True
        
        return False
    
    def format_error_summary(self, results: List[Dict[str, Any]]) -> str:
        """Format a summary of errors found"""
        error_pages = []
        total_errors = 0
        
        for result in results:
            url = result.get('url', 'Unknown URL')
            page_errors = []
            
            # Check for fetch errors
            if 'error' in result:
                page_errors.append(f"Failed to fetch page")
                total_errors += 1
            
            # Check for SEO errors
            seo_results = result.get('seo_results', {})
            for check_name, check_result in seo_results.items():
                if '❌' in check_result.get('status', ''):
                    page_errors.append(f"• {check_name}: {check_result.get('message', 'Unknown error')}")
                    total_errors += 1
            
            if page_errors:
                error_pages.append(f"🔗 *{url}*\n" + "\n".join(page_errors))
        
        if not error_pages:
            return "No errors found"
        
        return f"Found {total_errors} error(s) on {len(error_pages)} page(s):\n\n" + "\n\n".join(error_pages)
    
    def format_success_summary(self, results: List[Dict[str, Any]]) -> str:
        """Format a summary of successful checks"""
        total_pages = len(results)
        perfect_pages = 0
        warning_pages = 0
        
        for result in results:
            if 'error' in result:
                continue
            
            summary = result.get('summary', {})
            if summary.get('failed', 0) == 0 and summary.get('warnings', 0) == 0:
                perfect_pages += 1
            elif summary.get('failed', 0) == 0:
                warning_pages += 1
        
        return f"✅ All checks completed successfully!\n" \
               f"📊 {total_pages} pages checked: {perfect_pages} perfect, {warning_pages} with warnings"
    
    def send_notification(self, results: List[Dict[str, Any]], check_type: str = "Daily SEO Check") -> bool:
        """Send notification to Slack"""
        if not self.enabled:
            return False
        
        try:
            # Determine if there are errors
            has_errors = self.has_errors(results)
            
            # Set color and emoji based on results
            if has_errors:
                color = "danger"
                emoji = "🚨"
                title = f"{emoji} SEO Issues Found"
                summary = self.format_error_summary(results)
            else:
                color = "good"
                emoji = "✅"
                title = f"{emoji} SEO Check Completed"
                summary = self.format_success_summary(results)
            
            # Create Slack message
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            payload = {
                "username": self.username,
                "icon_emoji": self.icon,
                "attachments": [
                    {
                        "color": color,
                        "title": title,
                        "text": summary,
                        "fields": [
                            {
                                "title": "Check Type",
                                "value": check_type,
                                "short": True
                            },
                            {
                                "title": "Timestamp",
                                "value": timestamp,
                                "short": True
                            },
                            {
                                "title": "Pages Checked",
                                "value": str(len(results)),
                                "short": True
                            }
                        ],
                        "footer": "SEO Vitality Checker",
                        "ts": int(datetime.now().timestamp())
                    }
                ]
            }
            
            # Add channel if specified
            if self.channel:
                payload["channel"] = self.channel
            
            # Send to Slack
            response = requests.post(
                self.webhook_url,
                data=json.dumps(payload),
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"📱 Slack notification sent successfully")
                return True
            else:
                print(f"❌ Failed to send Slack notification: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Error sending Slack notification: {e}")
            return False
    
    def send_error_notification(self, error_message: str, check_type: str = "Daily SEO Check") -> bool:
        """Send error notification to Slack"""
        if not self.enabled:
            return False
        
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            payload = {
                "username": self.username,
                "icon_emoji": self.icon,
                "attachments": [
                    {
                        "color": "danger",
                        "title": "🚨 SEO Check Failed",
                        "text": f"An error occurred during the SEO check:\n\n```{error_message}```",
                        "fields": [
                            {
                                "title": "Check Type",
                                "value": check_type,
                                "short": True
                            },
                            {
                                "title": "Timestamp",
                                "value": timestamp,
                                "short": True
                            }
                        ],
                        "footer": "SEO Vitality Checker",
                        "ts": int(datetime.now().timestamp())
                    }
                ]
            }
            
            # Add channel if specified
            if self.channel:
                payload["channel"] = self.channel
            
            # Send to Slack
            response = requests.post(
                self.webhook_url,
                data=json.dumps(payload),
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"📱 Slack error notification sent successfully")
                return True
            else:
                print(f"❌ Failed to send Slack error notification: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Error sending Slack error notification: {e}")
            return False


def test_slack_notification():
    """Test function for Slack notifications"""
    notifier = SlackNotifier()
    
    if not notifier.enabled:
        print("❌ Slack notifications not configured. Set SLACK_WEBHOOK_URL in .env file")
        return False
    
    # Test with sample data
    test_results = [
        {
            'url': 'https://example.com/test-page',
            'seo_results': {
                'Title Tag': {'status': '❌ FAIL', 'message': 'No title tag found'},
                'H1 Elements': {'status': '✅ PASS', 'message': 'Found 1 H1 element'}
            },
            'summary': {'total': 2, 'passed': 1, 'warnings': 0, 'failed': 1}
        }
    ]
    
    print("🧪 Testing Slack notification...")
    success = notifier.send_notification(test_results, "Test Check")
    
    if success:
        print("✅ Test notification sent successfully!")
    else:
        print("❌ Test notification failed!")
    
    return success


if __name__ == "__main__":
    test_slack_notification()
