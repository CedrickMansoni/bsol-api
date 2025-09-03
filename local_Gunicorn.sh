#!/bin/bash

NAME="bancosolapi"                                  # Nome do aplicativo
DJANGODIR=/home/gsa-dev-kizaidi/Documentos/GSA-PROJECT-AK/Banco-Sol/NEW_VERSION_2024/bancosolapi                         # Diretório do projeto
USER=gsa-dev-kizaidi                                     # O usuário que vai rodar o gunicorn
GROUP=gsa-dev-kizaidi                                   # O grupo que vai rodar o gunicorn
NUM_WORKERS=3                                      # Número de workers do Gunicorn
DJANGO_SETTINGS_MODULE=bancosolapi.settings         # Configurações do Django
DJANGO_WSGI_MODULE=bancosolapi.wsgi                 # Módulo WSGI

echo "Iniciando $NAME como `whoami`"

cd $DJANGODIR
source /home/gsa-dev-kizaidi/Documentos/GSA-PROJECT-AK/bancosolapi/venv/bin/activate
export DJANGO_SETTINGS_MODULE=$DJANGO_SETTINGS_MODULE
export PYTHONPATH=$DJANGODIR:$PYTHONPATH

exec gunicorn ${DJANGO_WSGI_MODULE}:application \
  --name $NAME \
  --workers $NUM_WORKERS \
  --user=$USER --group=$GROUP \
  --bind=127.0.0.1:8000 \
  --log-level=debug \
  --log-file=-