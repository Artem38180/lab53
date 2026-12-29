# Отчёт: развертывание и работа gRPC-сервиса (Protobuf + Python)

**Автор:** `Artem38180`

## 1. Цель работы

Изучить практический пример работы с **Protocol Buffers (`proto3`)** и **gRPC** на Python, адаптировать команды из Google Colab для **локального развертывания**, реализовать сервис с Unary и Server Streaming RPC и подготовить репозиторий со всеми компонентами для запуска (локально и через Docker Compose).

---

## 2. Адаптация команд из Google Colab для локальной среды

В ноутбуках Google Colab используются shell-команды с префиксом `!` и установка прямо в глобальную среду контейнера. Для локального запуска они адаптированы следующим образом:

| Шаг | Команда в Colab | Адаптация для локального запуска |
|---|---|---|
| Изоляция окружения | не требуется | `python -m venv .venv` и активация venv |
| Установка пакетов | `!pip install grpcio grpcio-tools protobuf` | `pip install -r requirements.txt` |
| Генерация `.pb2.py` | `!python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. demo.proto` | `python generate_proto.py` (кроссплатформенно кладёт файлы в `generated/` и исправляет импорт) |
| Запуск сервера и клиента | фоновый поток в одной ячейке ноутбука | два отдельных терминала (`python server.py` и `python client.py`) либо `docker compose up --build` |

---

## 3. Архитектура и контракт (`proto/demo.proto`)

Реализован сервис `DemoService` со следующими методами:

- **`SayHello (HelloRequest) returns (HelloReply)`** — Unary RPC: возвращает персональное приветствие.
- **`Add (AddRequest) returns (AddResponse)`** — Unary RPC: складывает два числа с плавающей точкой (`double`).
- **`Fibonacci (FibonacciRequest) returns (stream FibonacciReply)`** — Server Streaming RPC: последовательно отдаёт первые `N` чисел Фибоначчи потоком.

При некорректном аргументе (`count <= 0`) сервер возвращает корректный статус gRPC `INVALID_ARGUMENT`.

```mermaid
flowchart LR
    C["client.py (DemoServiceStub)"] -- "HTTP/2 + Protobuf" --> S["server.py (DemoServiceServicer :50051)"]
    P["proto/demo.proto"] -- "generate_proto.py (protoc)" --> G["generated/demo_pb2*.py"]
    G --> C
    G --> S
```

---

## 4. Процесс развертывания

### Вариант А: локальное развертывание в Python venv

```bash
git clone https://github.com/Artem38180/grpc-protobuf-lab3.git
cd grpc-protobuf-lab3

python -m venv .venv
# Windows:     .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate

pip install -r requirements.txt
python generate_proto.py
```

1. В первом терминале запустить сервер:
   ```bash
   python server.py
   ```
2. Во втором терминале запустить клиент:
   ```bash
   python client.py
   ```

### Вариант Б: развертывание через Docker Compose

```bash
docker compose up --build
```

Docker Compose собирает образ с автоматически сгенерированными заглушками Protobuf, поднимает контейнер `grpc-demo-server` на порту `50051` и запускает `grpc-demo-client` для проверки всех RPC-вызовов.

---

## 5. Демонстрация работы сервиса

Ожидаемый вывод сервера (`server.py`):

```text
2026-12-18 20:50:00,120 [INFO] gRPC server listening on port 50051
2026-12-18 20:50:03,410 [INFO] SayHello called with name=Artem38180
2026-12-18 20:50:03,415 [INFO] Add called: 15.5 + 26.5 = 42.0
2026-12-18 20:50:03,420 [INFO] Fibonacci stream called with count=8
```

Ожидаемый вывод клиента (`client.py`):

```text
Подключение к gRPC-серверу: localhost:50051
[SayHello]  Привет, Artem38180! gRPC-сервер работает.
[Add]       15.5 + 26.5 = 42.0
[Fibonacci] Первые 8 чисел:
  F(0) = 0
  F(1) = 1
  F(2) = 1
  F(3) = 2
  F(4) = 3
  F(5) = 5
  F(6) = 8
  F(7) = 13
[Error OK]  code=INVALID_ARGUMENT, details=count must be a positive integer
```

---

## 6. Автоматическая проверка (CI)

В репозитории настроен workflow `.github/workflows/ci.yml`, который на GitHub Actions автоматически:
1. Устанавливает зависимости из `requirements.txt`.
2. Генерирует код из `proto/demo.proto`.
3. Запускает `server.py` и проверяет реальные вызовы с помощью `client.py`.

---

## 7. Вывод

Сервис полностью перенесён из ноутбучного формата в воспроизводимый проект: есть единый `.proto`-контракт, автоматическая генерация заглушек, сервер, клиент, контейнеризация через Docker Compose и CI smoke-тест.
