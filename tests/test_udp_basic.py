#!/usr/bin/env python3
import socket
from tests.base import BaseNetworkTest

class TestUDPBasic(BaseNetworkTest):
    """Тесты базового UDP взаимодействия"""

    def test_udp_basic_communication(self):
        """Тест базового UDP взаимодействия"""
        self.start_server('udp-server')

        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            message = "Hello, UDP!"
            sock.sendto(message.encode('utf-8'), (self.HOST, self.PORT))
            sock.settimeout(5.0)

            try:
                data, addr = sock.recvfrom(self.BUFFER_SIZE)
                response = data.decode('utf-8')
                assert response == f"Эхо: {message}"
            except socket.timeout:
                self.fail("Timeout waiting for UDP response")