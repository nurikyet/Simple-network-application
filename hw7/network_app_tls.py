import socket
import sys
import argparse
import threading
import time
import ssl
import os

class NetworkApp:
    def __init__(self):
        self.buffer_size = 65536
        self.host = 'localhost'
        self.port = 8888

    def make_server_ssl_context(self, certfile, keyfile):
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(certfile=certfile, keyfile=keyfile)
        ctx.options |= ssl.OP_NO_SSLv2 | ssl.OP_NO_SSLv3
        keylog = os.environ.get('SSLKEYLOGFILE')
        if keylog:
            try:
                ctx.keylog_filename = keylog
            except Exception:
                pass
        return ctx

    def make_client_ssl_context(self, insecure=False):
        ctx = ssl.create_default_context()
        if insecure:
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
        return ctx

    def run_tcp_server(self, tls=False, certfile=None, keyfile=None):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
                server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                server_socket.bind((self.host, self.port))
                server_socket.listen(1)
                print(f"TCP сервер запущен на {self.host}:{self.port} (TLS={'on' if tls else 'off'})")
                print("Нажмите Ctrl+C для остановки сервера")

                ctx = None
                if tls:
                    if not certfile or not keyfile:
                        print("Ошибка: при включенном TLS необходимо указать --cert и --key")
                        return
                    ctx = self.make_server_ssl_context(certfile, keyfile)

                while True:
                    try:
                        print("Ожидание подключения...")
                        client_socket, client_address = server_socket.accept()
                        print(f"Подключен клиент: {client_address}")

                        if tls and ctx is not None:
                            try:
                                client_socket = ctx.wrap_socket(client_socket, server_side=True)
                                print(f"TLS: установлен защищённый канал с {client_address}")
                            except ssl.SSLError as e:
                                print(f"TLS handshake failed: {e}")
                                client_socket.close()
                                continue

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
                            print(f"Получен chunk данных: {len(chunk)} байт от {client_address}")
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

    def run_tcp_client(self, tls=False, insecure=False):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
                client_socket.settimeout(30.0)
                client_socket.connect((self.host, self.port))

                ctx = None
                if tls:
                    ctx = self.make_client_ssl_context(insecure=insecure)
                    try:
                        client_socket = ctx.wrap_socket(client_socket, server_hostname=self.host if not insecure else None)
                        print(f"TLS: установлено защищённое соединение с {self.host}:{self.port}")
                    except ssl.SSLError as e:
                        print(f"TLS handshake failed: {e}")
                        sys.exit(1)

                print(f"Подключено к TCP серверу {self.host}:{self.port} (TLS={'on' if tls else 'off'})")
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
    parser = argparse.ArgumentParser(description='Сетевое приложение TCP/UDP с опциональным TLS')
    parser.add_argument('--mode', required=True,
                       choices=['tcp-server', 'tcp-client', 'udp-server', 'udp-client'],
                       help='Режим работы приложения')
    parser.add_argument('--host', default='localhost',
                       help='Хост для подключения (по умолчанию: localhost)')
    parser.add_argument('--port', type=int, default=8888,
                       help='Порт для подключения (по умолчанию: 8888)')

    parser.add_argument('--tls', action='store_true', help='Включить TLS поверх TCP')
    parser.add_argument('--cert', help='Файл сертификата сервера (для --mode tcp-server --tls)')
    parser.add_argument('--key', help='Файл закрытого ключа сервера (для --mode tcp-server --tls)')
    parser.add_argument('--insecure', action='store_true', help='(client) не проверять сертификат сервера (для самоподписанных)')

    args = parser.parse_args()

    app = NetworkApp()
    app.host = args.host
    app.port = args.port

    if args.mode == 'tcp-server':
        app.run_tcp_server(tls=args.tls, certfile=args.cert, keyfile=args.key)
    elif args.mode == 'tcp-client':
        app.run_tcp_client(tls=args.tls, insecure=args.insecure)
    elif args.mode == 'udp-server':
        app.run_udp_server()
    elif args.mode == 'udp-client':
        app.run_udp_client()

if __name__ == '__main__':
    main()
