# ЛР-3: Protobuf и gRPC (локальное развертывание)

Репозиторий с реализацией gRPC-сервиса на Python с контрактом Protocol Buffers (`proto3`), адаптированный из Google Colab для локального запуска и развертывания в Docker Compose.

- **Отчет с описанием развертывания и работы:** [REPORT.md](REPORT.md)

## Структура проекта

- `proto/demo.proto` — описание сообщений и сервиса `DemoService` (Unary + Server Streaming RPC)
- `generate_proto.py` — генерация Python-заглушек в `generated/` через `grpc_tools.protoc`
- `server.py` — gRPC-сервер (`SayHello`, `Add`, `Fibonacci`)
- `client.py` — тестовый клиент, проверяющий все RPC-методы и обработку ошибок
- `requirements.txt` — зависимости (`grpcio`, `grpcio-tools`, `protobuf`)
- `Dockerfile` и `docker-compose.yml` — контейнеризация и запуск одной командой
- `.github/workflows/ci.yml` — автоматический smoke-тест сервера и клиента в GitHub Actions

## Быстрый старт (локально)

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux / macOS:      source .venv/bin/activate

pip install -r requirements.txt
python generate_proto.py
```

Запуск в двух терминалах:

```bash
# Терминал 1
python server.py

# Терминал 2
python client.py
```

## Запуск через Docker Compose

```bash
docker compose up --build
```
