FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY proto ./proto
COPY generate_proto.py server.py client.py ./

RUN python generate_proto.py

EXPOSE 50051

CMD ["python", "server.py"]
