#/bin/python3


import socket
import struct
import threading
from crypto_utils import encrypt_message, decrypt_message
from config import SECRET_KEY

HOST = "127.0.0.1"
PORT = 5000

clients = []
def send_with_length(sock, data):
	length = struct.pack("!I", len(data))
	sock.sendall(length + data)

def recv_full(sock):
	try:
		raw_length = sock.recv(4)
		if not raw_length:
			return None
	except OSError:
		return None
	#raw_length = sock.recv(4)
	#if not raw_length:
		#return None
	
	message_length = struct.unpack("!I", raw_length)[0]
	
	data = b''
	while len(data) < message_length:
		packet = sock.recv(message_length -len(data))
		if not packet:
			return None
		data += packet
	return data
	
def broadcast(sender, message):
	for client in clients:
		if client != sender:
			encrypted = encrypt_message(SECRET_KEY, message)
			send_with_length(client, encrypted)
			
def handle_client(conn, addr):
	print(f"[+] New Connection: {addr}")
	clients.append(conn)
	
	while True:
		encrypted_data = recv_full(conn)
		if encrypted_data is None:
			print(f"[!] {addr} disconnected")
			clients.remove(conn)
			conn.close()
			break
	
		message = decrypt_message(SECRET_KEY, encrypted_data)
		print(f"[{addr}]: {message}")
		
		broadcast(conn, f"{addr}: {message}")
			
def start_server():
	server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
	server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
	server.bind((HOST, PORT))
	server.listen()
	
	print(f"[+] Server listening on {HOST}: {PORT}")
	
	while True:
		conn, addr = server.accept()
		thread = threading.Thread(target=handle_client, args=(conn, addr))
		thread.start()
		
if __name__ == "__main__":
	start_server()
