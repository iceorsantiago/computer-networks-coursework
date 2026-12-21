import socket
import json
import argparse


parser = argparse.ArgumentParser()

parser.add_argument(
    "--host",
    required=True,
    help="Server public IP"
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


def send_request(a, b, operation):
    request = {
        "a": a,
        "b": b,
        "operation": operation
    }

    with socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    ) as client_socket:

        client_socket.connect((HOST, PORT))

        request_json = json.dumps(request)

        client_socket.sendall(
            request_json.encode()
        )

        response_data = client_socket.recv(4096).decode()

    return json.loads(response_data)


while True:
    print("\n==============================")
    print("TCP Calculator Client")
    print("==============================")
    print("add  - Addition")
    print("sub  - Subtraction")
    print("mul  - Multiplication")
    print("div  - Division")
    print("exit - Exit")

    operation = input("\nOperation: ").strip().lower()

    if operation == "exit":
        print("Client closed.")
        break

    try:
        a = float(input("a: "))
        b = float(input("b: "))

    except ValueError:
        print("\nInvalid local input.")
        print("a and b must be valid numbers.")
        continue

    try:
        response = send_request(
            a,
            b,
            operation
        )

        print("\n==============================")
        print("SERVER RESPONSE")
        print("==============================")
        print("Result:", response.get("result"))
        print("Error:", response.get("error"))
        print("Code:", response.get("code"))
        print("==============================")

    except ConnectionRefusedError:
        print("\nConnection refused.")
        print("Check that the server is running and the port is open.")

    except TimeoutError:
        print("\nConnection timed out.")

    except json.JSONDecodeError:
        print("\nThe server returned invalid JSON.")

    except Exception as error:
        print("\nClient error:", error)
