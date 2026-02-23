#/bin/python3

import socket
import struct
from crypto_utils import encrypt_message, decrypt_message
from config import SECRET_KEY

HOST = "127.0.0.1"
PORT = 5000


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
		packet = sock.recv(message_length - len(data))
		if not packet:
			return None
		data += packet
		
	return data
	
def start_client():
	client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
	client.connect((HOST, PORT))
	
	while True:
		message = input("You: ")
		
		encrypted_message = encrypt_message(SECRET_KEY, message)
		send_with_length(client, encrypted_message)
		
		encrypted_reply = recv_full(client)
		if not encrypted_reply:
			break
			
		reply = decrypt_message(SECRET_KEY, encrypted_reply)
		print("Server:", reply)
	client.close()

if __name__ == "__main__":
	start_client()
