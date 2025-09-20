import json
import time
import os

CACHE_FILE = 'proxy_cache.json'
CACHE_TTL = 300  # Cache expires after 300 seconds (5 minutes)
cache = {}

def load_cache_from_disk():
    """Loads the cache from a JSON file if it exists."""
    global cache
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, 'r') as f:
            try:
                cache = json.load(f)
                print(f"Loaded {len(cache)} items from {CACHE_FILE}")
            except json.JSONDecodeError:
                print(f"Warning: Could not decode {CACHE_FILE}. Starting with an empty cache.")
                cache = {}
    else:
        print("No cache file found. Starting with an empty cache.")


def save_cache_to_disk():
    """Saves the current cache to a JSON file."""
    with open(CACHE_FILE, 'w') as f:
        json.dump(cache, f)
        print(f"Saved {len(cache)} items to {CACHE_FILE}")

def get_cached_response(url):
    """Gets a response from the cache if it exists and is not expired."""
    if url in cache:
        # Check if cache entry is a tuple (with timestamp) or not
        if isinstance(cache[url], tuple) and len(cache[url]) == 2:
            response_data, timestamp = cache[url]
            if time.time() - timestamp < CACHE_TTL:
                print(f"Cache hit for: {url}")
                return response_data.encode('latin-1')
            else:
                print(f"Cache expired for: {url}")
                del cache[url]
        else: # Handle old cache format without timestamp
             print(f"Found old format cache for {url}. It will be updated on next request.")
             del cache[url]
    return None

def set_cached_response(url, response):
    """Adds a response to the cache with the current timestamp."""
    try:
        cache[url] = (response.decode('latin-1'), time.time())
        print(f"Cached response for: {url}")
    except UnicodeDecodeError:
        print(f"Warning: Could not decode response for {url}. Not caching.")