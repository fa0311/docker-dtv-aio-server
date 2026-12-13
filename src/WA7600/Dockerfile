FROM python:3.13-slim

WORKDIR /app
RUN pip install --no-cache-dir pydtcpip

COPY wa7600-dtcp/wa7600.py /app/wa7600.py

CMD ["python", "/app/wa7600.py", "serve"]
