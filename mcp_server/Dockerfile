FROM python:3.11-slim

# Instalación de dependencias necesarias para MCP + Node.js
RUN apt-get update && apt-get install -y \
    curl gcc libffi-dev libssl-dev gnupg ca-certificates \
    && curl -fsSL https://deb.nodesource.com/setup_18.x | bash - \
    && apt-get install -y nodejs \
    && npm install -g npm \
    && apt-get clean

# Instalar el Inspector MCP globalmente
RUN npm install -g @modelcontextprotocol/inspector

WORKDIR /app

# Instalar dependencias de Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código fuente
COPY . .

# Exponer puertos necesarios
#EXPOSE 6274   
#EXPOSE 6277  
EXPOSE 8080  

# Ejecutar el Inspector con configuración explícita
#CMD ["npx", "@modelcontextprotocol/inspector", "weather.py", "--proxy-host=0.0.0.0", "--proxy-port=6277", "--port=6274"]
#CMD ["mcp", "dev", "weather.py"]
CMD ["python", "mcp_crypto.py"]
#CMD ["uvicorn", "weather:mcp", "--host", "0.0.0.0", "--port", "8080"]