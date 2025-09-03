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
        fields = ['Id_ordem', 'numero_ordem', 'empresa', 'departamento', 'data_emissao', 'responsavel_emissao', 'prioridade', 'codigo_patrimonio', 'status']
        extra_kwargs = {
            'Id_ordem': {'required': False},
        }

class PlanoExecucaoSerializer(serializers.ModelSerializer):
    ordem_servico = OrdemServicoSerializer(read_only=True)
    class Meta:
        model = PlanoExecucao
        fields = '__all__'
        extra_kwargs = {
            'Id_plano': {'required': False},
        }