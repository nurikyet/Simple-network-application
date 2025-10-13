#!/usr/bin/env python3
import socket
import threading
import time
from tests.base import BaseNetworkTest

class TestTCPMultipleClients(BaseNetworkTest):
    """Тесты работы с несколькими клиентами"""

    def test_tcp_multiple_clients(self):
        """Тест обслуживания нескольких клиентов одновременно"""
        self.start_server('tcp-server')

        def client_worker(client_id):
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.connect((self.HOST, self.PORT))
                message = f"Client {client_id}"
                data = message.encode('utf-8')

                sock.send(len(data).to_bytes(4, byteorder='big'))
                sock.send(data)

                length_data = sock.recv(4)
                response_length = int.from_bytes(length_data, byteorder='big')
                response_data = sock.recv(response_length)
                response = response_data.decode('utf-8')

                assert response == f"Эхо: {message}"

        threads = []
        for i in range(3):
            thread = threading.Thread(target=client_worker, args=(i,))
            threads.append(thread)
            thread.start()
            time.sleep(0.1)

        for thread in threads:
            thread.join()

    def test_tcp_multiple_sequential_clients(self):
        """Тест нескольких клиентов подключающихся последовательно"""
        self.start_server('tcp-server')

        clients_data = [
            ("Клиент 1", "Первое сообщение"),
            ("Клиент 2", "Второе сообщение"),
            ("Клиент 3", "Третье сообщение")
        ]

        for client_name, message in clients_data:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.connect((self.HOST, self.PORT))

                data = message.encode('utf-8')
                sock.send(len(data).to_bytes(4, byteorder='big'))
                sock.send(data)

                length_data = sock.recv(4)
                response_length = int.from_bytes(length_data, byteorder='big')
                response_data = sock.recv(response_length)
                response = response_data.decode('utf-8')

                assert response == f"Эхо: {message}"