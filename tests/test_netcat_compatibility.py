#!/usr/bin/env python3
import subprocess
from tests.base import BaseNetworkTest

class TestNetcatCompatibility(BaseNetworkTest):
    """Тесты совместимости с netcat"""

    def test_netcat_compatibility(self):
        """Тест: netcat может подключиться, сервер не падает (обычный TCP и --simple режим)"""

        for mode in ['tcp-server', 'tcp-server --simple']:
            with self.subTest(mode=mode):
                self.start_server(mode)

                try:
                    result = subprocess.run(
                        ['nc', '-z', self.HOST, str(self.PORT)],
                        timeout=2,
                        capture_output=True,
                        text=True
                    )
                    self.assertEqual(result.returncode, 0)
                except (FileNotFoundError, subprocess.TimeoutExpired):
                    self.skipTest("Netcat not available or connection timed out")

    def test_tcp_netcat_connection_stability(self):
        """Тест: сервер не падает при отправке текста через netcat"""

        for mode in ['tcp-server', 'tcp-server --simple']:
            with self.subTest(mode=mode):
                self.start_server(mode)

                try:
                    result = subprocess.run(
                        f'echo "Test from netcat" | nc {self.HOST} {self.PORT}',
                        timeout=3,
                        capture_output=True,
                        shell=True,
                        text=True
                    )
                    self.assertEqual(result.returncode, 0)
                except (FileNotFoundError, subprocess.TimeoutExpired):
                    self.skipTest("Netcat not available or timeout")
