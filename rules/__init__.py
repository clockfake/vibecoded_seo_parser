"""
SEO Rules Package

This package contains all SEO checking rules. Each rule is a separate module
that implements the BaseRule interface.
"""

from .base_rule import BaseRule
from .rule_registry import RuleRegistry

__all__ = ['BaseRule', 'RuleRegistry']
