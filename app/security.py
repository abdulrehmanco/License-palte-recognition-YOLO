"""
Security and authentication utilities
"""
import logging
from typing import Optional
from fastapi import HTTPException, Header, Depends
from datetime import datetime, timedelta
import secrets

logger = logging.getLogger(__name__)


async def verify_api_key(x_api_key: str = Header(None)) -> str:
    """
    Verify API key from request header.
    
    Args:
        x_api_key: API key from X-API-Key header
        
    Returns:
        str: The API key if valid
        
    Raises:
        HTTPException: If API key is missing or invalid
    """
    if not x_api_key:
        raise HTTPException(
            status_code=401,
            detail="Missing API key. Use X-API-Key header."
        )
    
    # In production, verify against database or environment
    valid_keys = ["test-api-key-12345"]  # Placeholder - use database in production
    
    if x_api_key not in valid_keys:
        logger.warning(f"Invalid API key attempt: {x_api_key[:10]}...")
        raise HTTPException(
            status_code=401,
            detail="Invalid API key"
        )
    
    return x_api_key


class RateLimiter:
    """Simple in-memory rate limiter"""
    
    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        """
        Initialize rate limiter
        
        Args:
            max_requests: Maximum requests per window
            window_seconds: Time window in seconds
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = {}  # key: identifier, value: [(timestamp, ...)]
    
    def is_allowed(self, identifier: str) -> bool:
        """
        Check if request is allowed
        
        Args:
            identifier: Client identifier (IP, API key, etc.)
            
        Returns:
            bool: True if request is allowed, False otherwise
        """
        now = datetime.utcnow()
        window_start = now - timedelta(seconds=self.window_seconds)
        
        if identifier not in self.requests:
            self.requests[identifier] = []
        
        # Remove old requests outside the window
        self.requests[identifier] = [
            req_time for req_time in self.requests[identifier]
            if req_time > window_start
        ]
        
        # Check if limit exceeded
        if len(self.requests[identifier]) >= self.max_requests:
            return False
        
        # Add current request
        self.requests[identifier].append(now)
        return True
    
    def get_remaining(self, identifier: str) -> int:
        """Get remaining requests for identifier"""
        if identifier not in self.requests:
            return self.max_requests
        
        now = datetime.utcnow()
        window_start = now - timedelta(seconds=self.window_seconds)
        
        recent_requests = [
            req_time for req_time in self.requests[identifier]
            if req_time > window_start
        ]
        
        return max(0, self.max_requests - len(recent_requests))


# Global rate limiter instance
rate_limiter = RateLimiter(max_requests=100, window_seconds=60)


def check_rate_limit(identifier: str):
    """
    Check rate limit for identifier.
    Can be used as a dependency in FastAPI routes.
    
    Args:
        identifier: Client identifier
        
    Raises:
        HTTPException: If rate limit exceeded
    """
    if not rate_limiter.is_allowed(identifier):
        remaining = rate_limiter.get_remaining(identifier)
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded. Please try again later. ({remaining} requests remaining)"
        )


def generate_api_key(prefix: str = "alpr_") -> str:
    """
    Generate a new API key.
    
    Args:
        prefix: Prefix for the API key
        
    Returns:
        str: Generated API key
    """
    return prefix + secrets.token_urlsafe(32)
