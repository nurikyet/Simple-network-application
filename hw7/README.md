# Сетевое приложение TCP/UDP с поддержкой TLS и логированием сессионных ключей

Этот проект реализует сетевое приложение, работающее в четырёх режимах:

* **TCP-сервер**
* **TCP-клиент**
* **UDP-сервер**
* **UDP-клиент**

Формат TCP-протокола:
**4 байта длины (big endian) + полезные данные**.

---

# Требования

* Python **3.8+** (важно для поддержки `SSLKEYLOGFILE`)
* OpenSSL установлен в системе (для генерации сертификатов)
* Wireshark (для расшифровки TLS)
* tcpdump / dumpcap (для записи pcap-трассы)

---

# Генерация сертификата и ключа для TLS-сервера

Запустите в терминале:

```bash
openssl req -x509 -newkey rsa:2048 -keyout key.pem -out cert.pem -days 365 -nodes -subj "/CN=localhost"
```

После выполнения появятся файлы:

* **cert.pem** — сертификат
* **key.pem** — приватный ключ

---

# Включение логирования сессионных ключей (SSLKEYLOGFILE)

Чтобы Wireshark мог расшифровать запись TLS, необходимо включить экспорт ключей.

```bash
export SSLKEYLOGFILE="$PWD/sslkeys.log"
```
Файл `sslkeys.log` появится автоматически после установления TLS-соединения.

---

# Запуск

Основной файл: **network_app_tls.py**

## Общие параметры

```
--mode {tcp-server,tcp-client,udp-server,udp-client}
--host <адрес>
--port <порт>
```

### Параметры TLS:

```
--tls               включить TLS поверх TCP
--cert cert.pem     сертификат сервера
--key key.pem       приватный ключ сервера
--insecure          (клиент) не проверять сертификат сервера
```

---

# Запуск TLS TCP сервера

```bash
python3 network_app_tls.py \
    --mode tcp-server \
    --host 127.0.0.1 \
    --port 8888 \
    --tls \
    --cert cert.pem \
    --key key.pem
```

---

# Запуск TLS TCP клиента

```bash
python3 network_app_tls.py \
    --mode tcp-client \
    --host 127.0.0.1 \
    --port 8888 \
    --tls \
    --insecure
```

`--insecure` нужен при использовании самоподписанных сертификатов.

---

# Запуск UDP сервер/клиента (без TLS, задание №2)

UDP сервер:

```bash
python3 network_app_tls.py --mode udp-server --port 9999
```

UDP клиент:

```bash
python3 network_app_tls.py --mode udp-client --port 9999
```
