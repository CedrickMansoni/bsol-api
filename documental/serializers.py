from django.db import models
from rest_framework import serializers
from documental.models import *

class ArquivoPDFSerializer(serializers.Serializer):
    class Meta:
        model = ArquivoPDF
        fields = '__all__'
        extra_kwargs = {
            'id_arquivo': {'required': False},
        }

    def create(self, validated_data):
        # Cria e retorna um novo objeto ArquivoPDF
        validated_data.pop('data_criacao', None)  # Remove se não deve ser passado
        return ArquivoPDF.objects.create(**validated_data)
    
class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = '__all__'

class SecaoFactaSerializer(serializers.ModelSerializer):
    class Meta:
        model = SecaoFacta
        fields = '__all__'

class CPSingularSerializer(serializers.ModelSerializer):
    class Meta:
        model = CPSingular
        fields = '__all__'
        allow_null = True
        allow_blank = True

class ParametrizarDocumentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ParametrizarDocumento
        fields = '__all__'
        extra_kwargs = {
            'codigo_doc': {'required': False},
        }
    def to_internal_value(self, data):
        # Filtra apenas os campos definidos no serializador
        allowed = set(self.fields)
        data = {key: value for key, value in data.items() if key in allowed}
        return super().to_internal_value(data)

# class IntervenienteSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = IntervenienteCarregarDocumentoInterno
#         fields = ['ID_Interveniente', 'Data_Intervencao']

# class ArquivoCarregarDocumentoInternoSerializer(serializers.ModelSerializer):
#     intervenientes_arquivo = IntervenienteSerializer(many=True)

#     class Meta:
#         model = ArquivoCarregarDocumentoInterno
#         fields = ['ID_arquivo', 'data_carregar', 'descricao_arquivo', 'tipo_Carregar_Interno', 'local_Carregar_Interno', 'arquivo', 'intervenientes_arquivo']

#     def create(self, validated_data):
#         intervenientes_data = validated_data.pop('intervenientes_arquivo')
#         arquivo = ArquivoCarregarDocumentoInterno.objects.create(**validated_data)
#         for interveniente_data in intervenientes_data:
#             IntervenienteCarregarDocumentoInterno.objects.create(**interveniente_data)
#         return arquivo


class SolicitacaoCSISerializer(serializers.ModelSerializer):
    class Meta:
        model = SolicitacaoCSI
        fields = '__all__'  # Isso incluirá todos os campos do modelo

class IntervenienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Interveniente
        fields = '__all__' 


class AnexoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Anexo
        fields = '__all__' 


class CriarDocumentoSerializer(serializers.ModelSerializer):
    intervenientes = IntervenienteSerializer(many=True, required=False)
    anexos = AnexoSerializer(many=True, required=False)
    pdf_url = serializers.SerializerMethodField()

    class Meta:
        model = CriarDocumento
        fields = ['id_documento', 'conteudo_doc', 'parecer', 'id_criador', 'status_doc', 'tipo_documento', 'descricao', 'intervenientes', 'anexos', 'pdf_url']
        extra_kwargs = {
            'id_documento': {'required': False},
        }

    def get_pdf_url(self, obj):
        try:
            from documental.models import ArquivoPDF
            arquivo = ArquivoPDF.objects.get(id_arquivo=obj.id_documento)
            return arquivo.caminho
        except ArquivoPDF.DoesNotExist:
            return None

    def create(self, validated_data):
        intervenientes_data = validated_data.pop('intervenientes', [])
        anexos_data = validated_data.pop('anexos', [])

        documento = CriarDocumento.objects.create(**validated_data)

        for interveniente_data in intervenientes_data:
            interveniente = Interveniente.objects.create(**interveniente_data)
            documento.intervenientes.add(interveniente)

        for anexo_data in anexos_data:
            anexo = Anexo.objects.create(**anexo_data)
            documento.anexos.add(anexo)

        return documento

    def update(self, instance, validated_data):
        intervenientes_data = validated_data.pop('intervenientes', [])
        anexos_data = validated_data.pop('anexos', [])

        # Atualiza os campos do documento
        instance.conteudo_doc = validated_data.get('conteudo_doc', instance.conteudo_doc)
        instance.tipo_documento = validated_data.get('tipo_documento', instance.tipo_documento)
        instance.parecer = validated_data.get('parecer', instance.parecer)
        instance.id_criador = validated_data.get('id_criador', instance.id_criador)
        instance.status_doc = validated_data.get('status_doc', instance.status_doc)
        instance.descricao = validated_data.get('descricao', instance.descricao)
        instance.save()

        # Atualiza intervenientes
        instance.intervenientes.clear()
        for interveniente_data in intervenientes_data:
            interveniente = Interveniente.objects.create(**interveniente_data)
            instance.intervenientes.add(interveniente)

        # Atualiza anexos
        instance.anexos.clear()
        for anexo_data in anexos_data:
            anexo = Anexo.objects.create(**anexo_data)
            instance.anexos.add(anexo)

        return instance
    
    def to_internal_value(self, data):
        # Filtra apenas os campos definidos no serializador
        allowed = set(self.fields)
        data = {key: value for key, value in data.items() if key in allowed}
        return super().to_internal_value(data)