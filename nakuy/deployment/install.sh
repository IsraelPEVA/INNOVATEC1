#!/bin/bash

echo "Instalando Nakuy System..."

sudo apt update
sudo apt install -y docker docker-compose nginx

echo "Construyendo contenedores..."

docker compose up --build -d

echo "Sistema iniciado"

echo "API disponible en:"
echo "http://localhost/api"