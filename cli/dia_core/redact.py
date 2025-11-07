"""
Redact module - Redacts potential secrets from code before sending to LLM
"""
import re


# Patterns that might indicate secrets
SECRET_PATTERNS = [
    (r'(["\'])[A-Za-z0-9_]*(?:API_KEY|TOKEN|SECRET|PASSWORD)[A-Za-z0-9_]*\1\s*[:=]\s*["\']([^"\']+)["\']', 
     r'\1\2\1: "[REDACTED]"'),
    (r'(api[_-]?key|token|secret|password)\s*=\s*["\']([^"\']+)["\']',
     r'\1="[REDACTED]"'),
]


def redact_secrets(code: str) -> str:
    """
    Redact potential secrets from code.
    
    Args:
        code: Python source code
        
    Returns:
        Code with secrets redacted
    """
    redacted = code
    
    for pattern, replacement in SECRET_PATTERNS:
        redacted = re.sub(pattern, replacement, redacted, flags=re.IGNORECASE)
    
    return redacted
