import socket
import threading
import logging
from filters import is_blocked
from cache_manager import get_cached_response, set_cached_response, load_cache_from_disk, save_cache_to_disk
from utils import parse_http_request

HOST = '127.0.0.1'
PORT = 8888
BUFFER_SIZE = 8192

# Setup basic logging
logging.basicConfig(filename='proxy.log', level=logging.INFO,
                    format='%(asctime)s - %(message)s')

def handle_client(client_socket):
    try:
        request = client_socket.recv(BUFFER_SIZE).decode('latin-1')
        method, url, version = parse_http_request(request)

        if not method or not url:
            client_socket.close()
            return

        logging.info(f"Request: {method} {url}")

        if is_blocked(url):
            logging.warning(f"Blocked request for {url}")
            response = "HTTP/1.1 403 Forbidden\r\n\r\nBlocked by Proxy"
            client_socket.sendall(response.encode())
            client_socket.close()
            return
        
        # Handle HTTPS CONNECT method
        if method == "CONNECT":
            handle_https(client_socket, url, version)
        else:
            handle_http(client_socket, request, url)

    except Exception as e:
        logging.error(f"Error in handle_client: {e}")
    finally:
        client_socket.close()


def handle_http(client_socket, request, url):
    # Check cache for HTTP requests
    cached_response = get_cached_response(url)
    if cached_response:
        logging.info(f"Cache hit for {url}")
        client_socket.sendall(cached_response)
        return

    try:
        # Extract hostname from the full URL
        hostname = url.split('/')[2]
        port = 80
        
        remote_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        remote_socket.connect((hostname, port))
        remote_socket.send(request.encode('latin-1'))

        response = b''
        while True:
            data = remote_socket.recv(BUFFER_SIZE)
            if not data:
                break
            response += data
        
        remote_socket.close()
        
        # Cache and send the response
        set_cached_response(url, response)
        client_socket.sendall(response)
        logging.info(f"Fetched and cached {url}")

    except Exception as e:
        logging.error(f"Error handling HTTP request for {url}: {e}")
        client_socket.sendall(b"HTTP/1.1 500 Internal Server Error\r\n\r\n")

def handle_https(client_socket, url, version):
    try:
        hostname, port_str = url.split(':')
        port = int(port_str)

        remote_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        remote_socket.connect((hostname, port))
        
        # Send a 200 OK response to the client to establish the tunnel
        response = f"{version} 200 Connection established\r\n\r\n"
        client_socket.sendall(response.encode())

        # Start tunneling data in both directions
        client_socket.setblocking(False)
        remote_socket.setblocking(False)

        logging.info(f"HTTPS tunnel established for {url}")

        while True:
            try:
                data = client_socket.recv(BUFFER_SIZE)
                if not data: break
                remote_socket.sendall(data)
            except BlockingIOError:
                pass

            try:
                data = remote_socket.recv(BUFFER_SIZE)
                if not data: break
                client_socket.sendall(data)
            except BlockingIOError:
                pass
                
    except Exception as e:
        logging.error(f"Error handling HTTPS request for {url}: {e}")
    finally:
        remote_socket.close()


def main():
    load_cache_from_disk()

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen(10)
    print(f'Proxy listening on {HOST}:{PORT}...')

    try:
        while True:
            client_socket, addr = server.accept()
            logging.info(f"Accepted connection from {addr}")
            client_handler = threading.Thread(target=handle_client, args=(client_socket,))
            client_handler.start()
    except KeyboardInterrupt:
        print("\nShutting down the server...")
    finally:
        save_cache_to_disk()
        server.close()

if __name__ == '__main__':
    main()