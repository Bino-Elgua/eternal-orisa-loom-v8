#!/usr/bin/env python3
"""
work/safety_guard.py — Azure Iron Gate (Region-True)
Content Safety API for hate/sexual/violence detection.
"""

import os
from azure.ai.contentsafety import ContentSafetyClient
from azure.core.credentials import AzureKeyCredential


def get_safety_client():
    """Initialize Azure Content Safety client."""
    endpoint = os.environ.get(
        "CONTENT_SAFETY_ENDPOINT", 
        "https://eastus2.api.cognitive.microsoft.com/"
    )
    key = os.environ.get("CONTENT_SAFETY_KEY")
    if not key:
        raise ValueError("CONTENT_SAFETY_KEY env var not set")
    
    return ContentSafetyClient(endpoint=endpoint, credential=AzureKeyCredential(key))


def check_content_safety(text: str) -> bool:
    """
    Check if text violates content safety policy.
    Returns True if harmful (should block), False if safe.
    """
    try:
        client = get_safety_client()
        response = client.analyze_text(
            text=text,
            categories=["Hate", "Sexual", "Violence", "SelfHarm"]
        )
        
        # Block if any category has severity >= 4 (medium or higher)
        blocked = any(
            c.severity.value >= 4 
            for c in response.categories 
            if c.severity
        )
        
        if blocked:
            print(f"⚠️  Content flagged: {[c.category for c in response.categories if c.severity and c.severity.value >= 4]}")
        
        return blocked
    
    except Exception as e:
        print(f"❌ Safety check failed: {e}")
        # Fail safe: block on error
        return True
