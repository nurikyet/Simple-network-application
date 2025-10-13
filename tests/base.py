#!/usr/bin/env python3
import subprocess
import sys
import time
import socket
import unittest

class BaseNetworkTest(unittest.TestCase):
    HOST = 'localhost'
    PORT = None
    BUFFER_SIZE = 4096

    def setUp(self):
        """Настройка перед каждым тестом"""
        self.server_process = None
        self.port = self.get_free_port()
        type(self).PORT = self.port

    def tearDown(self):
        """Очистка после каждого теста"""
        if self.server_process:
            self.server_process.terminate()
            self.server_process.wait(timeout=5)

    def get_free_port(self):
        """Получение свободного порта"""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('', 0))
            return s.getsockname()[1]

    def start_server(self, mode):
        """Запуск сервера в указанном режиме"""
        print(f"Запуск сервера на порту {self.port} в режиме {mode}")


        args = [sys.executable, 'network_app.py', '--host', self.HOST, '--port', str(self.port)]

        if '--simple' in mode:
            args.extend(['--mode', 'tcp-server', '--simple'])
        else:
            args.extend(['--mode', mode])

        self.server_process = subprocess.Popen(
            args,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )


        if 'udp' in mode:

            time.sleep(2)
            if self.server_process.poll() is not None:

                stdout, stderr = self.server_process.communicate()
                print(f"UDP сервер завершился с ошибкой:\nSTDOUT: {stdout}\nSTDERR: {stderr}")
                self.fail(f"UDP сервер не запустился (режим: {mode})")
            return


        for _ in range(50):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                    sock.settimeout(0.1)
                    result = sock.connect_ex((self.HOST, self.port))
                    if result == 0:
                        time.sleep(0.5)
                        return
            except:
                pass
            time.sleep(0.2)


        if self.server_process.poll() is not None:
            stdout, stderr = self.server_process.communicate()
            print(f"Сервер завершился с ошибкой:\nSTDOUT: {stdout}\nSTDERR: {stderr}")

        self.fail(f"Сервер не запустился за 10 секунд (режим: {mode})")