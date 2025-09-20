def parse_http_request(request):
    """Parses the first line of an HTTP request."""
    lines = request.split('\r\n')
    if not lines:
        return None, None, None
        
    parts = lines[0].split()
    if len(parts) < 2:
        return None, None, None
        
    method = parts[0]
    url = parts[1]
    version = parts[2] if len(parts) > 2 else "HTTP/1.1" # Default to HTTP/1.1
    
    return method, url, version