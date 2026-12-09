# Imagen del servidor MCP de trenes de Suiza: Python 3.12 "slim" (pequeña) con solo lo necesario
FROM python:3.12-slim

WORKDIR /app

# 1) Primero las dependencias: si no cambian, Docker reutiliza esta capa y el build tarda segundos
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2) Después el código
COPY server.py .

# En la nube el servidor habla por HTTP (en local, por STDIO)
ENV MCP_TRANSPORT=http PORT=8000
EXPOSE 8000

# Nunca como root dentro del contenedor
RUN useradd --create-home app
USER app

CMD ["python", "server.py"]
