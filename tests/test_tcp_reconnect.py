#!/usr/bin/env python3
import socket
import time
from tests.base import BaseNetworkTest

class TestTCPReconnect(BaseNetworkTest):
    """Тесты переподключения TCP клиентов"""

    def test_tcp_client_reconnect_after_disconnect(self):
        """Тест что сервер может обслуживать нового клиента после отключения предыдущего"""
        self.start_server('tcp-server')

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock1:
            sock1.connect((self.HOST, self.PORT))

            message1 = "Сообщение от первого клиента"
            data1 = message1.encode('utf-8')
            sock1.send(len(data1).to_bytes(4, byteorder='big'))
            sock1.send(data1)

            length_data1 = sock1.recv(4)
            response_length1 = int.from_bytes(length_data1, byteorder='big')
            response_data1 = sock1.recv(response_length1)
            response1 = response_data1.decode('utf-8')

            assert response1 == f"Эхо: {message1}"

        time.sleep(0.5)

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock2:
            sock2.connect((self.HOST, self.PORT))

            message2 = "Сообщение от второго клиента"
            data2 = message2.encode('utf-8')
            sock2.send(len(data2).to_bytes(4, byteorder='big'))
            sock2.send(data2)

            length_data2 = sock2.recv(4)
            response_length2 = int.from_bytes(length_data2, byteorder='big')
            response_data2 = sock2.recv(response_length2)
            response2 = response_data2.decode('utf-8')

            assert response2 == f"Эхо: {message2}"