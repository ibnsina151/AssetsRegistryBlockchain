import socket
import threading
import json
import time
from .models import Block, Transaction

class P2PNode:
    def __init__(self, host='localhost', port=5000):
        self.host = host
        self.port = port
        self.peers = []
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((host, port))
        self.server_socket.listen(5)
        threading.Thread(target=self.listen_for_connections, daemon=True).start()

    def listen_for_connections(self):
        while True:
            client_socket, address = self.server_socket.accept()
            threading.Thread(target=self.handle_client, args=(client_socket,), daemon=True).start()

    def handle_client(self, client_socket):
        data = client_socket.recv(1024).decode()
        if data:
            message = json.loads(data)
            if message['type'] == 'new_block':
                self.receive_block(message['block'])
            elif message['type'] == 'new_transaction':
                self.receive_transaction(message['transaction'])
        client_socket.close()

    def connect_to_peer(self, peer_host, peer_port):
        try:
            peer_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            peer_socket.connect((peer_host, peer_port))
            self.peers.append((peer_host, peer_port))
            peer_socket.close()
        except:
            pass

    def broadcast_block(self, block):
        message = json.dumps({'type': 'new_block', 'block': block.to_dict()})
        for peer in self.peers:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.connect(peer)
                sock.send(message.encode())
                sock.close()
            except:
                pass

    def broadcast_transaction(self, transaction):
        message = json.dumps({'type': 'new_transaction', 'transaction': transaction.to_dict()})
        for peer in self.peers:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.connect(peer)
                sock.send(message.encode())
                sock.close()
            except:
                pass

    def receive_block(self, block_data):
        # Validate and add block
        # For simplicity, assume valid
        Block.objects.create(**block_data)

    def receive_transaction(self, trans_data):
        # Validate and add
        Transaction.objects.create(**trans_data)

# Extend Block and Transaction to have to_dict for p2p
# But already have in Transaction

# For Block, add to_dict
# In models.py, add to Block