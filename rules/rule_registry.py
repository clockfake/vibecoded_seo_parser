"""
Rule Registry

Automatically discovers and loads all SEO rules from the rules directory.
"""

import os
import importlib
import inspect
from typing import List, Dict, Any
from .base_rule import BaseRule


class RuleRegistry:
    """Registry for managing SEO rules"""
    
    def __init__(self):
        self.rules: List[BaseRule] = []
        self._load_rules()
    
    def _load_rules(self):
        """Automatically load all rules from the rules directory"""
        rules_dir = os.path.dirname(__file__)
        
        # Get all Python files in the rules directory
        for filename in os.listdir(rules_dir):
            if filename.endswith('.py') and not filename.startswith('__'):
                module_name = filename[:-3]  # Remove .py extension
                
                try:
                    # Import the module
                    module = importlib.import_module(f'rules.{module_name}')
                    
                    # Find all classes that inherit from BaseRule
                    for name, obj in inspect.getmembers(module, inspect.isclass):
                        if (issubclass(obj, BaseRule) and 
                            obj != BaseRule and 
                            obj.__module__ == module.__name__):
                            
                            # Instantiate the rule
                            rule_instance = obj()
                            self.rules.append(rule_instance)
                            
                except Exception as e:
                    print(f"Warning: Could not load rule from {filename}: {e}")
    
    def get_rules(self) -> List[BaseRule]:
        """Get all loaded rules"""
        return self.rules
    
    def get_rule_by_name(self, name: str) -> BaseRule:
        """Get a specific rule by name"""
        for rule in self.rules:
            if rule.name == name:
                return rule
        return None
    
    def run_all_rules(self, soup, html_content: str, url: str) -> Dict[str, Dict[str, Any]]:
        """Run all rules and return results"""
        results = {}
        
        for rule in self.rules:
            try:
                result = rule.check(soup, html_content, url)
                results[rule.name] = result
            except Exception as e:
                results[rule.name] = {
                    'status': '❌ ERROR',
                    'message': f'Rule failed with error: {str(e)}'
                }
        
        return results
    
    def get_rule_count(self) -> int:
        """Get total number of loaded rules"""
        return len(self.rules)
