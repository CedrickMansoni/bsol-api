from django.db import models
from rest_framework import serializers
from Reuniao.models import *

class RegistroSalaReuniaoSerializer(serializers.ModelSerializer):
    id_sala = serializers.CharField(read_only=True)
    class Meta:
        model = RegistroSalaReuniao
        fields = '__all__'  # Isso incluirá todos os campos do modelo


class IntervenienteReuniaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = IntervenienteReuniao
        fields = ['id_interveniente', 'data_intervencao', 'id_reuniao']

class ReuniaoRegistroSerializer(serializers.ModelSerializer):
    intervenientes_reuniao = IntervenienteReuniaoSerializer(many=True, read_only=True)

    class Meta:
        model = ReuniaoRegistro
        fields = ['id_reuniao', 'assunto', 'data_hora_inicio', 'data_hora_fim', 'sala','anexo', 'data_criacao', 'intervenientes_reuniao']
        read_only_fields = ('id_reuniao', 'data_criacao')