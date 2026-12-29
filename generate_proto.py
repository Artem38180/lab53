"""Кроссплатформенная генерация Python-кода из .proto файла.

Замена ячейки Colab:
    !python -m grpc_tools.protoc -I./proto --python_out=. --grpc_python_out=. ./proto/demo.proto
"""

from pathlib import Path
import subprocess
import sys


def main() -> int:
    root = Path(__file__).resolve().parent
    proto_dir = root / "proto"
    out_dir = root / "generated"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "__init__.py").touch(exist_ok=True)

    proto_file = proto_dir / "demo.proto"
    cmd = [
        sys.executable,
        "-m",
        "grpc_tools.protoc",
        f"-I{proto_dir}",
        f"--python_out={out_dir}",
        f"--grpc_python_out={out_dir}",
        str(proto_file),
    ]
    print("Running:", " ".join(cmd))
    result = subprocess.run(cmd, check=False)
    if result.returncode != 0:
        print("Failed to generate protobuf stubs.", file=sys.stderr)
        return result.returncode

    # Исправляем абсолютный импорт внутри demo_pb2_grpc.py для работы как пакета `generated`
    grpc_file = out_dir / "demo_pb2_grpc.py"
    if grpc_file.exists():
        content = grpc_file.read_text(encoding="utf-8")
        content = content.replace(
            "import demo_pb2 as demo__pb2",
            "from . import demo_pb2 as demo__pb2",
        )
        grpc_file.write_text(content, encoding="utf-8")

    print(f"Generated stubs in: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
