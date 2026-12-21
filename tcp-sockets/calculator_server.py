import socket
import json
import argparse


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def handle_request(data):
    try:
        payload = json.loads(data)

        if not isinstance(payload, dict):
            return {
                "result": None,
                "error": "Invalid request",
                "code": 400
            }

        required_fields = ["a", "b", "operation"]

        for field in required_fields:
            if field not in payload:
                return {
                    "result": None,
                    "error": f"Missing required field: {field}",
                    "code": 400
                }

        a = payload["a"]
        b = payload["b"]
        operation = payload["operation"]

        if not is_number(a) or not is_number(b):
            return {
                "result": None,
                "error": "a and b must be numbers",
                "code": 422
            }

        if not isinstance(operation, str):
            return {
                "result": None,
                "error": "operation must be a string",
                "code": 422
            }

        if operation == "add":
            result = a + b

        elif operation == "sub":
            result = a - b

        elif operation == "mul":
            result = a * b

        elif operation == "div":
            if b == 0:
                return {
                    "result": None,
                    "error": "Division by zero",
                    "code": 422
                }

            result = a / b

        else:
            return {
                "result": None,
                "error": f"Unsupported operation: {operation}",
                "code": 400
            }

        return {
            "result": result,
            "error": None,
            "code": 200
        }

    except json.JSONDecodeError:
        return {
            "result": None,
            "error": "Invalid JSON",
            "code": 400
        }

    except Exception as error:
        return {
            "result": None,
            "error": f"Server error: {error}",
            "code": 500
        }


def log_transaction(client_ip, server_ip, server_port, request_text, response):
    try:
        payload = json.loads(request_text)

        if isinstance(payload, dict):
            operation = payload.get("operation")
            a = payload.get("a")
            b = payload.get("b")
        else:
            operation = None
            a = None
            b = None

    except json.JSONDecodeError:
        operation = None
        a = None
        b = None

    print("\n==============================")
    print("TRANSACTION LOG")
    print("==============================")
    print(f"Client IP: {client_ip}")
    print(f"Server IP: {server_ip}")
    print(f"Server Port: {server_port}")
    print(f"Operation: {operation}")
    print(f"a: {a}")
    print(f"b: {b}")
    print(f"Result: {response.get('result')}")
    print(f"Error: {response.get('error')}")
    print(f"Code: {response.get('code')}")
    print("==============================")


parser = argparse.ArgumentParser()

parser.add_argument(
    "--host",
    default="0.0.0.0",
    help="Server listening IP"
)

parser.add_argument(
    "--port",
    type=int,
    default=12345,
    help="Server TCP port"
)

args = parser.parse_args()

HOST = args.host
PORT = args.port


server_socket = socket.socket(
    socket.AF_INET,
    socket.SOCK_STREAM
)

server_socket.setsockopt(
    socket.SOL_SOCKET,
    socket.SO_REUSEADDR,
    1
)

server_socket.bind((HOST, PORT))
server_socket.listen(5)

print("==============================")
print("TCP Calculator Server")
print("==============================")
print(f"Listening on {HOST}:{PORT}")
print("Waiting for clients...")


while True:
    conn, addr = server_socket.accept()

    client_ip = addr[0]

    try:
        # Actual local address used for this connection
        server_ip, server_port = conn.getsockname()

        data = conn.recv(4096).decode()

        response = handle_request(data)

        log_transaction(
            client_ip,
            server_ip,
            server_port,
            data,
            response
        )

        response_json = json.dumps(response)

        conn.sendall(response_json.encode())

    except Exception as error:
        response = {
            "result": None,
            "error": f"Server error: {error}",
            "code": 500
        }

        try:
            conn.sendall(json.dumps(response).encode())
        except Exception:
            pass

    finally:
        conn.close()
