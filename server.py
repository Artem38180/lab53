"""Локальный gRPC-сервер для сервиса DemoService."""

from concurrent import futures
import logging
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


class DemoServiceServicer(demo_pb2_grpc.DemoServiceServicer):
    """Реализация RPC-методов из proto/demo.proto."""

    def SayHello(self, request, context):
        name = request.name.strip() or "World"
        logging.info("SayHello called with name=%s", name)
        return demo_pb2.HelloReply(message=f"Привет, {name}! gRPC-сервер работает.")

    def Add(self, request, context):
        result = request.a + request.b
        logging.info("Add called: %s + %s = %s", request.a, request.b, result)
        return demo_pb2.AddResponse(result=result)

    def Fibonacci(self, request, context):
        count = request.count
        if count <= 0:
            context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
            context.set_details("count must be a positive integer")
            return
        logging.info("Fibonacci stream called with count=%d", count)
        a, b = 0, 1
        for idx in range(count):
            yield demo_pb2.FibonacciReply(index=idx, value=a)
            a, b = b, a + b


def serve() -> None:
    port = os.getenv("GRPC_PORT", "50051")
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    demo_pb2_grpc.add_DemoServiceServicer_to_server(DemoServiceServicer(), server)
    server.add_insecure_port(f"[::]:{port}")
    server.start()
    logging.info("gRPC server listening on port %s", port)
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        logging.info("Stopping server...")
        server.stop(grace=2)


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
    )
    serve()
