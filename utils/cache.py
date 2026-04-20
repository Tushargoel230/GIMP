"""Caching utilities for GMIP.

Provides in-memory and file-based caching with TTL support
for expensive operations like model inference and analysis.
"""

import hashlib
import json
import pickle
import time
from pathlib import Path
from typing import Any, Callable, Dict, Optional, Tuple

from .config import config
from .logger import get_logger

logger = get_logger("gmip.cache")


class CacheEntry:
    """Cache entry with TTL and metadata."""
    
    def __init__(self, value: Any, ttl: Optional[int] = None) -> None:
        """Initialize cache entry.
        
        Args:
            value: Value to cache
            ttl: Time to live in seconds (None = no expiry)
        """
        self.value = value
        self.ttl = ttl
        self.created_at = time.time()
    
    def is_expired(self) -> bool:
        """Check if entry has expired."""
        if self.ttl is None:
            return False
        return (time.time() - self.created_at) > self.ttl


class InMemoryCache:
    """Simple in-memory cache with TTL support."""
    
    def __init__(self) -> None:
        """Initialize cache."""
        self._cache: Dict[str, CacheEntry] = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache.
        
        Args:
            key: Cache key
        
        Returns:
            Cached value or None if not found/expired
        """
        if key not in self._cache:
            return None
        
        entry = self._cache[key]
        if entry.is_expired():
            del self._cache[key]
            return None
        
        return entry.value
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live in seconds
        """
        self._cache[key] = CacheEntry(value, ttl)
    
    def clear(self) -> None:
        """Clear all cache."""
        self._cache.clear()
    
    def cleanup_expired(self) -> int:
        """Remove expired entries.
        
        Returns:
            Number of entries removed
        """
        expired_keys = [
            k for k, v in self._cache.items() if v.is_expired()
        ]
        for key in expired_keys:
            del self._cache[key]
        return len(expired_keys)


class FileCache:
    """File-based cache with pickle serialization."""
    
    def __init__(self, cache_dir: Optional[Path] = None) -> None:
        """Initialize file cache.
        
        Args:
            cache_dir: Directory for cache files
        """
        self.cache_dir = cache_dir or config.paths.cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_cache_path(self, key: str) -> Path:
        """Get cache file path for key."""
        key_hash = hashlib.sha256(key.encode()).hexdigest()
        return self.cache_dir / f"{key_hash}.cache"
    
    def get(self, key: str, ttl: Optional[int] = None) -> Optional[Any]:
        """Get value from file cache.
        
        Args:
            key: Cache key
            ttl: Check expiry if provided
        
        Returns:
            Cached value or None
        """
        cache_path = self._get_cache_path(key)
        
        if not cache_path.exists():
            return None
        
        if ttl is not None:
            age = time.time() - cache_path.stat().st_mtime
            if age > ttl:
                cache_path.unlink()
                return None
        
        try:
            with open(cache_path, "rb") as f:
                return pickle.load(f)
        except Exception as e:
            logger.warning(f"Failed to load cache for {key}: {e}")
            return None
    
    def set(self, key: str, value: Any) -> None:
        """Set value in file cache.
        
        Args:
            key: Cache key
            value: Value to cache
        """
        cache_path = self._get_cache_path(key)
        try:
            with open(cache_path, "wb") as f:
                pickle.dump(value, f)
        except Exception as e:
            logger.warning(f"Failed to save cache for {key}: {e}")
    
    def clear(self) -> None:
        """Clear all cache files."""
        for cache_file in self.cache_dir.glob("*.cache"):
            cache_file.unlink()


class CacheDecorator:
    """Decorator for function caching."""
    
    def __init__(
        self,
        cache: InMemoryCache,
        ttl: Optional[int] = None,
        key_func: Optional[Callable] = None
    ) -> None:
        """Initialize cache decorator.
        
        Args:
            cache: Cache instance
            ttl: Time to live in seconds
            key_func: Custom key function (default: use args/kwargs)
        """
        self.cache = cache
        self.ttl = ttl
        self.key_func = key_func
    
    def __call__(self, func: Callable) -> Callable:
        """Decorate function."""
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            # Generate cache key
            if self.key_func:
                cache_key = self.key_func(*args, **kwargs)
            else:
                key_parts = [func.__name__] + [str(a) for a in args] + [f"{k}={v}" for k, v in kwargs.items()]
                cache_key = "|".join(key_parts)
            
            # Try cache
            cached_value = self.cache.get(cache_key)
            if cached_value is not None:
                return cached_value
            
            # Call function
            result = func(*args, **kwargs)
            
            # Cache result
            self.cache.set(cache_key, result, self.ttl)
            
            return result
        
        return wrapper


# Global cache instances
memory_cache = InMemoryCache()
file_cache = FileCache()
