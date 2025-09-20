BLOCKED_SITES_FILE = 'blocked_sites.txt'
blocked_keywords = []

def load_blocked_keywords():
    """Loads blocked keywords from the text file."""
    global blocked_keywords
    try:
        with open(BLOCKED_SITES_FILE, 'r') as f:
            blocked_keywords = [line.strip() for line in f if line.strip()]
        print(f"Loaded {len(blocked_keywords)} blocked keywords.")
    except FileNotFoundError:
        print(f"Warning: '{BLOCKED_SITES_FILE}' not found. No sites will be blocked.")
        blocked_keywords = []

# Load the keywords when the module is imported
load_blocked_keywords()

def is_blocked(url):
    """Checks if the URL contains any of the blocked keywords."""
    return any(keyword in url for keyword in blocked_keywords)