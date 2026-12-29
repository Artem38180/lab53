"""Клиент для проверки локального gRPC-сервера DemoService."""

import os
import sys

import grpc

try:
    from generated import demo_pb2, demo_pb2_grpc
except ImportError as exc:
    print(
        "Не найдены сгенерированные файлы. Сначала выполните: python generate_proto.py",
        file=sys.stderr,
    )
    raise SystemExit(1) from exc


def main() -> None:
    target = os.getenv("GRPC_TARGET", "localhost:50051")
    print(f"Подключение к gRPC-серверу: {target}")

    with grpc.insecure_channel(target) as channel:
        stub = demo_pb2_grpc.DemoServiceStub(channel)

        # 1. Unary RPC: SayHello
        hello_resp = stub.SayHello(demo_pb2.HelloRequest(name="Artem38180"))
        print(f"[SayHello]  {hello_resp.message}")

        # 2. Unary RPC: Add
        add_resp = stub.Add(demo_pb2.AddRequest(a=15.5, b=26.5))
        print(f"[Add]       15.5 + 26.5 = {add_resp.result}")

        # 3. Server Streaming RPC: Fibonacci
        print("[Fibonacci] Первые 8 чисел:")
        for item in stub.Fibonacci(demo_pb2.FibonacciRequest(count=8)):
            print(f"  F({item.index}) = {item.value}")

        # 4. Проверка обработки ошибок
        try:
            list(stub.Fibonacci(demo_pb2.FibonacciRequest(count=-1)))
        except grpc.RpcError as err:
            print(f"[Error OK]  code={err.code().name}, details={err.details()}")


if __name__ == "__main__":
    main()
