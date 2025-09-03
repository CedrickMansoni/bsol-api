from rest_framework import serializers
from .models import *

class PatrimonioSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Patrimonio
        fields = '__all__'
        extra_kwargs = {
            'Id_patrimonio': {'required': False},
        }

class EntradaSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Entrada
        fields = '__all__'
        extra_kwargs = {
            'Id_entrada': {'required': False},
        }
    

class OrdemServicoSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrdemServico
        fields = '__all__'
        extra_kwargs = {
            'Id_ordem': {'required': False},
        }

class PlanoExecucaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlanoExecucao
        fields = '__all__'
        extra_kwargs = {
            'Id_plano': {'required': False},
        }