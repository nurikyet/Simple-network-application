#!/usr/bin/env python3
import socket
from tests.base import BaseNetworkTest

class TestTCPBidirectional(BaseNetworkTest):
    """Тесты двусторонней TCP связи"""

    def test_tcp_bidirectional_communication(self):
        """Тест двусторонней передачи данных TCP (клиент-сервер и сервер-клиент)"""
        self.start_server('tcp-server')

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.connect((self.HOST, self.PORT))

            client_message = "Привет от клиента"
            data = client_message.encode('utf-8')
            sock.send(len(data).to_bytes(4, byteorder='big'))
            sock.send(data)

            length_data = sock.recv(4)
            response_length = int.from_bytes(length_data, byteorder='big')
            response_data = sock.recv(response_length)
            server_response = response_data.decode('utf-8')

            assert server_response == f"Эхо: {client_message}"

            second_message = "Второе сообщение от клиента"
            data2 = second_message.encode('utf-8')
            sock.send(len(data2).to_bytes(4, byteorder='big'))
            sock.send(data2)

            length_data2 = sock.recv(4)
            response_length2 = int.from_bytes(length_data2, byteorder='big')
            response_data2 = sock.recv(response_length2)
            server_response2 = response_data2.decode('utf-8')

            assert server_response2 == f"Эхо: {second_message}"