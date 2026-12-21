import os
import socket

# Server address: set SERVER_HOST to the EC2 instance's public IP (default: local test).
HOST = os.environ.get('SERVER_HOST', '127.0.0.1')
PORT = int(os.environ.get('SERVER_PORT', '12345'))

s = socket.socket()

s.connect((HOST, PORT))

data = s.recv(1024)

print("Received:", data.decode())

s.close()
