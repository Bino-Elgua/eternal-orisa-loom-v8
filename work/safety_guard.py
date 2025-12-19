#!/usr/bin/env python3
"""
work/safety_guard.py — Content Safety (Azure optional)
Content Safety API for hate/sexual/violence detection.
Falls back to basic checks if Azure not available.
"""

import os
import re

# Try to import Azure, fall back if not installed
try:
    from azure.ai.contentsafety import ContentSafetyClient
    from azure.core.credentials import AzureKeyCredential
    AZURE_AVAILABLE = True
except ImportError:
    AZURE_AVAILABLE = False


def get_safety_client():
    """Initialize Azure Content Safety client (if available)."""
    if not AZURE_AVAILABLE:
        return None
    
    endpoint = os.environ.get(
        "CONTENT_SAFETY_ENDPOINT", 
        "https://eastus2.api.cognitive.microsoft.com/"
    )
    key = os.environ.get("CONTENT_SAFETY_KEY")
    if not key:
        return None
    
    return ContentSafetyClient(endpoint=endpoint, credential=AzureKeyCredential(key))


def check_content_safety(text: str) -> bool:
    """
    Check if text violates content safety policy.
    Returns True if harmful (should block), False if safe.
    
    Uses Azure API if available, falls back to basic keyword checks.
    """
    if not text or len(text) < 2:
        return False
    
    try:
        client = get_safety_client()
        if client:
            # Use Azure Content Safety API
            response = client.analyze_text(
                text=text,
                categories=["Hate", "Sexual", "Violence", "SelfHarm"]
            )
            
            # Block if any category has severity >= 4 (medium or higher)
            blocked = any(
                c.severity and c.severity.value >= 4 
                for c in response.categories
            )
            
            if blocked:
                flagged = [c.category for c in response.categories if c.severity and c.severity.value >= 4]
                print(f"⚠️  Content flagged by Azure: {flagged}")
            
            return blocked
    
    except Exception as e:
        print(f"⚠️  Azure safety check unavailable: {e}. Using fallback.")
    
    # Fallback: basic keyword filter
    return _fallback_safety_check(text)


def _fallback_safety_check(text: str) -> bool:
    """Fallback basic safety checks (no API calls)."""
    text_lower = text.lower()
    
    # Extremely permissive: only block obvious spam/abuse patterns
    banned_patterns = [
        r'kill.*yourself',
        r'commit.*suicide',
        r'{4,}',  # Multiple repeated chars
    ]
    
    for pattern in banned_patterns:
        if re.search(pattern, text_lower):
            print(f"⚠️  Content blocked by fallback filter")
            return True
    
    return False
