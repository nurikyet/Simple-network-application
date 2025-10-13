#!/usr/bin/env python3
import socket
import sys
import argparse
import threading
import time

class NetworkApp:
    def __init__(self):
        self.buffer_size = 65536
        self.host = 'localhost'
        self.port = 8888

    def run_tcp_server(self):
        """Запуск TCP сервера"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
                server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                server_socket.bind((self.host, self.port))
                server_socket.listen(1)
                print(f"TCP сервер запущен на {self.host}:{self.port}")
                print("Нажмите Ctrl+C для остановки сервера")

                while True:
                    try:
                        print("Ожидание подключения...")
                        client_socket, client_address = server_socket.accept()
                        print(f"Подключен клиент: {client_address}")



                        self.handle_tcp_client(client_socket, client_address)

                    except KeyboardInterrupt:
                        print("\nПолучен сигнал завершения. Остановка сервера...")
                        break
                    except Exception as e:
                        print(f"Ошибка при обработке подключения: {e}")
                        continue

        except Exception as e:
            print(f"Ошибка TCP сервера: {e}")
            sys.exit(1)

    def handle_tcp_client(self, client_socket, client_address):
        """Обработка TCP клиента"""
        try:
            with client_socket:

                client_socket.settimeout(30.0)

                while True:

                    length_data = b''
                    while len(length_data) < 4:
                        try:
                            chunk = client_socket.recv(4 - len(length_data))
                            print(f"Получен chunk длины: {len(chunk)} байт от {client_address}")
                            if not chunk:
                                print(f"Клиент {client_address} закрыл соединение при чтении длины")
                                return
                            length_data += chunk
                        except socket.timeout:
                            print(f"Таймаут при чтении длины сообщения от {client_address}")
                            return

                    message_length = int.from_bytes(length_data, byteorder='big')
                    print(f"Получена длина сообщения от {client_address}: {message_length} байт")


                    if message_length > 100 * 1024 * 1024:
                        print(f"Слишком большое сообщение от {client_address}: {message_length} байт")

                        error_response = "Ошибка: слишком большое сообщение"
                        error_data = error_response.encode('utf-8')
                        try:
                            client_socket.sendall(len(error_data).to_bytes(4, byteorder='big'))
                            client_socket.sendall(error_data)
                        except:
                            pass
                        return


                    received_data = b''
                    while len(received_data) < message_length:
                        try:
                            chunk = client_socket.recv(min(self.buffer_size,
                                                         message_length - len(received_data)))
                            print(f"Получен chunk данных: {len(chunk)} байт от {client_address} (данные: {chunk})")
                            if not chunk:
                                print(f"Клиент {client_address} оборвал соединение при чтении данных")
                                return
                            received_data += chunk
                        except socket.timeout:
                            print(f"Таймаут при чтении данных от {client_address}")
                            return


                    if not received_data:
                        print(f"Получено пустое сообщение от {client_address}")

                        error_response = "Ошибка: пустое сообщение"
                        error_data = error_response.encode('utf-8')
                        try:
                            client_socket.sendall(len(error_data).to_bytes(4, byteorder='big'))
                            client_socket.sendall(error_data)
                        except:
                            pass
                        continue

                    try:
                        message = received_data.decode('utf-8')
                        print(f"Получено от {client_address}: {len(message)} байт")
                    except UnicodeDecodeError as e:
                        print(f"Ошибка декодирования сообщения от {client_address}: {e}")

                        error_response = "Ошибка: некорректная кодировка сообщения"
                        error_data = error_response.encode('utf-8')
                        try:
                            client_socket.sendall(len(error_data).to_bytes(4, byteorder='big'))
                            client_socket.sendall(error_data)
                        except:
                            pass
                        continue


                    response = f"Эхо: {message}"
                    response_data = response.encode('utf-8')
                    print(f"Подготовка ответа для {client_address}: {len(response_data)} байт")


                    try:
                        client_socket.sendall(len(response_data).to_bytes(4, byteorder='big'))
                        print(f"Отправлена длина ответа для {client_address}: {len(response_data)} байт")
                        client_socket.sendall(response_data)
                        print(f"Отправлен ответ для {client_address}: {response}")

                        time.sleep(0.01)
                    except (ConnectionResetError, BrokenPipeError):
                        print(f"Клиент {client_address} разорвал соединение при отправке ответа")
                        return
                    except Exception as e:
                        print(f"Ошибка при отправке ответа клиенту {client_address}: {e}")

                        error_response = "Ошибка сервера при отправке ответа"
                        error_data = error_response.encode('utf-8')
                        try:
                            client_socket.sendall(len(error_data).to_bytes(4, byteorder='big'))
                            client_socket.sendall(error_data)
                        except:
                            pass
                        return

        except (ConnectionResetError, BrokenPipeError):
            print(f"Клиент {client_address} разорвал соединение")
        except socket.timeout:
            print(f"Таймаут при работе с клиентом {client_address}")
        except Exception as e:
            print(f"Ошибка при работе с клиентом {client_address}: {e}")

    def run_tcp_client(self):
        """Запуск TCP клиента"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
                client_socket.settimeout(30.0)
                client_socket.connect((self.host, self.port))
                print(f"Подключено к TCP серверу {self.host}:{self.port}")
                print("Введите сообщения (Ctrl+C для выхода):")

                while True:
                    try:
                        message = input("> ")
                        if not message:
                            continue

                        message_data = message.encode('utf-8')


                        client_socket.sendall(len(message_data).to_bytes(4, byteorder='big'))

                        client_socket.sendall(message_data)


                        length_data = b''
                        while len(length_data) < 4:
                            chunk = client_socket.recv(4 - len(length_data))
                            if not chunk:
                                break
                            length_data += chunk

                        if len(length_data) < 4:
                            break

                        response_length = int.from_bytes(length_data, byteorder='big')


                        received_data = b''
                        while len(received_data) < response_length:
                            chunk = client_socket.recv(min(self.buffer_size,
                                                         response_length - len(received_data)))
                            if not chunk:
                                break
                            received_data += chunk

                        if received_data:
                            print(f"Ответ сервера: {received_data.decode('utf-8')}")

                    except KeyboardInterrupt:
                        print("\nОтключение...")
                        break
                    except EOFError:
                        break
                    except socket.timeout:
                        print("Таймаут при ожидании ответа")
                        break

        except Exception as e:
            print(f"Ошибка TCP клиента: {e}")
            sys.exit(1)

    def run_udp_server(self):
        """Запуск UDP сервера"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server_socket:
                server_socket.bind((self.host, self.port))
                print(f"UDP сервер запущен на {self.host}:{self.port}")
                print("Ожидание сообщений...")

                while True:
                    try:
                        data, client_address = server_socket.recvfrom(self.buffer_size)
                        print(f"Получены данные от {client_address}: {len(data)} байт")


                        if not data:
                            print(f"Получено пустое сообщение от {client_address}")
                            error_response = "Ошибка: пустое сообщение"
                            server_socket.sendto(error_response.encode('utf-8'), client_address)
                            continue


                        try:
                            message = data.decode('utf-8')
                            print(f"Получено от {client_address}: {message}")
                        except UnicodeDecodeError as e:
                            print(f"Ошибка декодирования сообщения от {client_address}: {e}")
                            error_response = "Ошибка: некорректная кодировка сообщения"
                            server_socket.sendto(error_response.encode('utf-8'), client_address)
                            continue

                        response = f"Эхо: {message}"
                        print(f"Отправка ответа клиенту {client_address}: {response}")
                        server_socket.sendto(response.encode('utf-8'), client_address)
                        print(f"Ответ отправлен клиенту {client_address}")

                    except KeyboardInterrupt:
                        print("\nЗавершение работы сервера...")
                        break
                    except Exception as e:
                        print(f"Ошибка при обработке UDP сообщения: {e}")

                        try:
                            error_response = "Ошибка сервера при обработке сообщения"
                            server_socket.sendto(error_response.encode('utf-8'), client_address)
                        except:
                            pass

        except Exception as e:
            print(f"Ошибка UDP сервера: {e}")
            sys.exit(1)

    def run_udp_client(self):
        """Запуск UDP клиента"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client_socket:
                print(f"UDP клиент готов к отправке сообщений на {self.host}:{self.port}")
                print("Введите сообщения (Ctrl+C для выхода):")

                while True:
                    try:
                        message = input("> ")
                        if not message:
                            continue

                        client_socket.sendto(message.encode('utf-8'), (self.host, self.port))

                        client_socket.settimeout(5.0)
                        try:
                            data, server_address = client_socket.recvfrom(self.buffer_size)
                            print(f"Ответ сервера: {data.decode('utf-8')}")
                        except socket.timeout:
                            print("Таймаут ожидания ответа")

                    except KeyboardInterrupt:
                        print("\nЗавершение работы...")
                        break
                    except EOFError:
                        break

        except Exception as e:
            print(f"Ошибка UDP клиента: {e}")
            sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description='Сетевое приложение TCP/UDP')
    parser.add_argument('--mode', required=True,
                       choices=['tcp-server', 'tcp-client', 'udp-server', 'udp-client'],
                       help='Режим работы приложения')
    parser.add_argument('--host', default='localhost',
                       help='Хост для подключения (по умолчанию: localhost)')
    parser.add_argument('--port', type=int, default=8888,
                       help='Порт для подключения (по умолчанию: 8888)')

    args = parser.parse_args()

    app = NetworkApp()
    app.host = args.host
    app.port = args.port

    if args.mode == 'tcp-server':
        app.run_tcp_server()
    elif args.mode == 'tcp-client':
        app.run_tcp_client()
    elif args.mode == 'udp-server':
        app.run_udp_server()
    elif args.mode == 'udp-client':
        app.run_udp_client()

if __name__ == '__main__':
    main()