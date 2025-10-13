#!/usr/bin/env python3
import socket
from tests.base import BaseNetworkTest

class TestUDPMultiple(BaseNetworkTest):
    """Тесты множественных UDP сообщений"""

    def test_udp_multiple_messages(self):
        """Тест множественных UDP сообщений"""
        self.start_server('udp-server')

        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(5.0)

            messages = ["First", "Second", "Third"]
            for message in messages:
                sock.sendto(message.encode('utf-8'), (self.HOST, self.PORT))

                try:
                    data, addr = sock.recvfrom(self.BUFFER_SIZE)
                    response = data.decode('utf-8')
                    assert response == f"Эхо: {message}"
                except socket.timeout:
                    self.fail(f"Timeout waiting for UDP response to: {message}")

    def test_udp_bidirectional_communication(self):
        """Тест двусторонней передачи данных UDP"""
        self.start_server('udp-server')

        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(5.0)

            messages = ["Первое UDP сообщение", "Второе UDP сообщение", "Третье UDP сообщение"]

            for i, message in enumerate(messages):
                sock.sendto(message.encode('utf-8'), (self.HOST, self.PORT))

                try:
                    data, addr = sock.recvfrom(self.BUFFER_SIZE)
                    response = data.decode('utf-8')
                    assert response == f"Эхо: {message}"
                except socket.timeout:
                    self.fail(f"Timeout waiting for UDP response to message {i+1}")