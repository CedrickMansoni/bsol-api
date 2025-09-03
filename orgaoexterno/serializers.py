from django.db import models
from rest_framework import serializers
from orgaoexterno.models import *

class EntidadeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Entidade
        fields = '__all__'  # Inclui todos os campos do modelo Entidade
        extra_kwargs = {
                'Id_Entidade': {'required': False}  # Permitir que o campo seja opcional na entrada
            }
class FornecedoresSerializer(serializers.ModelSerializer):
    class Meta:
        model = Fornecedores
        fields = '__all__'  # Inclui todos os campos do modelo Fornecedores