#!/usr/bin/env python3
import socket
import time
from tests.base import BaseNetworkTest

class TestTCPLargeMessages(BaseNetworkTest):
    """Тесты передачи больших сообщений по TCP"""

    def test_tcp_large_message(self):
        """Тест передачи большого сообщения (>20KB)"""
        self.start_server('tcp-server')
        time.sleep(2)

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(30.0)
            sock.connect((self.HOST, self.PORT))


            large_message = "X" * (25 * 1024)
            data = large_message.encode('utf-8')


            sock.sendall(len(data).to_bytes(4, byteorder='big'))
            sock.sendall(data)


            length_data = b''
            start_time = time.time()
            while len(length_data) < 4 and (time.time() - start_time) < 30:
                try:
                    chunk = sock.recv(4 - len(length_data))
                    if not chunk:
                        break
                    length_data += chunk
                except socket.timeout:
                    continue

            if len(length_data) < 4:
                self.fail(f"Не удалось получить длину ответа. Получено {len(length_data)}/4 байт")

            response_length = int.from_bytes(length_data, byteorder='big')


            received_data = b''
            start_time = time.time()
            while len(received_data) < response_length and (time.time() - start_time) < 30:
                try:
                    remaining = response_length - len(received_data)
                    chunk_size = min(self.BUFFER_SIZE, remaining)
                    chunk = sock.recv(chunk_size)
                    if not chunk:
                        break
                    received_data += chunk
                except socket.timeout:
                    continue

            response = received_data.decode('utf-8')
            assert response == f"Эхо: {large_message}", f"Ожидалось {len(f'Эхо: {large_message}')} байт, получено {len(response)} байт"

    def test_tcp_very_large_message(self):
        """Тест передачи очень большого сообщения (50KB)"""
        self.start_server('tcp-server')
        time.sleep(2)

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(30.0)
            sock.connect((self.HOST, self.PORT))


            large_message = "L" * (50 * 1024)
            data = large_message.encode('utf-8')


            sock.sendall(len(data).to_bytes(4, byteorder='big'))
            sock.sendall(data)


            length_data = b''
            start_time = time.time()
            while len(length_data) < 4 and (time.time() - start_time) < 30:
                try:
                    chunk = sock.recv(4 - len(length_data))
                    if not chunk:
                        break
                    length_data += chunk
                except socket.timeout:
                    continue

            if len(length_data) < 4:
                self.fail(f"Не удалось получить длину ответа. Получено {len(length_data)}/4 байт")

            response_length = int.from_bytes(length_data, byteorder='big')


            received_data = b''
            start_time = time.time()
            while len(received_data) < response_length and (time.time() - start_time) < 30:
                try:
                    remaining = response_length - len(received_data)
                    chunk_size = min(self.BUFFER_SIZE, remaining)
                    chunk = sock.recv(chunk_size)
                    if not chunk:
                        break
                    received_data += chunk
                except socket.timeout:
                    continue

            response = received_data.decode('utf-8')
            expected_response = f"Эхо: {large_message}"
            assert response == expected_response, f"Ожидалось {len(expected_response)} байт, получено {len(response)} байт"
            assert len(response) == len(expected_response)