# Сетевое приложение TCP/UDP

Простое сетевое приложение для обмена сообщениями по протоколам TCP и UDP.

## Установка

1. Клонируйте репозиторий:
```bash
git clone <url репозитория>
cd network_app
```

## Использование

### TCP Сервер (стандартный режим)
```bash
python3 network_app.py --mode tcp-server
```

### TCP Сервер (простой режим для netcat)
```bash
python3 network_app.py --mode tcp-server --simple
```

### TCP Клиент
```bash
python3 network_app.py --mode tcp-client
```

### UDP Сервер
```bash
python3 network_app.py --mode udp-server
```

### UDP Клиент
```bash
python3 network_app.py --mode udp-client
```

## Дополнительные параметры

- `--host` - хост (по умолчанию: localhost)
- `--port` - порт (по умолчанию: 8888)


## Тестирование

Запуск тестов:
```bash
pytest tests/ -v
```

## Особенности

- Поддержка больших сообщений (>20KB)
- Совместимость с netcat
- Двусторонняя связь
- Обработка множественных клиентов
