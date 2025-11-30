# Сетевое приложение TCP/UDP с поддержкой TLS и логированием сессионных ключей

## Возможности

* **TCP-сервер** с поддержкой TLS
* **TCP-клиент** с проверкой сертификатов
* **UDP-сервер** (без TLS)
* **UDP-клиент** (без TLS)

## Генерация сертификатов

### Простой самоподписанный сертификат (для тестирования):
```bash
openssl req -x509 -newkey rsa:2048 -keyout key.pem -out cert.pem -days 365 -nodes -subj "/CN=localhost"
```

### Создание корневого CA и серверного сертификата (рекомендуется):
```bash
# Генерация корневого CA
openssl req -x509 -newkey rsa:2048 -keyout ca_key.pem -out ca_cert.pem -days 365 -nodes -subj "/CN=MyRootCA"

# Генерация запроса на сертификат для сервера
openssl req -new -newkey rsa:2048 -keyout server_key.pem -out server_request.pem -nodes -subj "/CN=localhost"

# Подписание серверного сертификата CA
openssl x509 -req -in server_request.pem -CA ca_cert.pem -CAkey ca_key.pem -CAcreateserial -out server_cert.pem -days 365
```

## Логирование сессионных ключей

```bash
export SSLKEYLOGFILE="$PWD/sslkeys.log"
```

## Использование

### Запуск TLS TCP сервера:
```bash
python3 network_app_tls.py --mode tcp-server --tls --cert server_cert.pem --key server_key.pem
```

### Запуск TLS TCP клиента с проверкой сертификата:
```bash
python3 network_app_tls.py --mode tcp-client --tls --ca-certs ca_cert.pem
```

### Запуск TLS TCP клиента без проверки (НЕБЕЗОПАСНО):
```bash
python3 network_app_tls.py --mode tcp-client --tls --insecure
```

### UDP сервер/клиент:
```bash
python3 network_app_tls.py --mode udp-server --port 9999
python3 network_app_tls.py --mode udp-client --port 9999
```

## Расшифровка трафика в Wireshark

В Wireshark укажите путь к файлу `sslkeys.log` в настройках:
`Preferences → Protocols → TLS → (Pre)-Master-Secret log filename`
```