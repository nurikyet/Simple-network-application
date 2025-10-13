#!/usr/bin/env python3
import socket
from tests.base import BaseNetworkTest

class TestTCPBasic(BaseNetworkTest):
    """Тесты базового TCP взаимодействия"""

    def test_tcp_basic_communication(self):
        """Тест базового TCP взаимодействия"""
        self.start_server('tcp-server')

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.connect((self.HOST, self.PORT))


            message = "Hello, TCP!"
            data = message.encode('utf-8')
            sock.send(len(data).to_bytes(4, byteorder='big'))
            sock.send(data)


            length_data = sock.recv(4)
            response_length = int.from_bytes(length_data, byteorder='big')
            response_data = sock.recv(response_length)
            response = response_data.decode('utf-8')

            assert response == f"Эхо: {message}"