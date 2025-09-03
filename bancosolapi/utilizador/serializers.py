from rest_framework import serializers
from .models import Direccao, Departamento, Funcao, User, Funcionario, UserPermissionBSOL, ActividadesLog, Notificacao

class DireccaoSerializer(serializers.ModelSerializer):
    ID_Direccao = serializers.CharField(read_only=True)
    class Meta:
        model = Direccao
        fields = '__all__'

class DepartamentoSerializer(serializers.ModelSerializer):
    ID_Departamento = serializers.CharField(read_only=True)
    class Meta:
        model = Departamento
        fields = '__all__'

class FuncaoSerializer(serializers.ModelSerializer):
    ID_Funcao = serializers.CharField(read_only=True)
    class Meta:
        model = Funcao
        fields = '__all__'



class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
    
        
class FuncionarioSerializer(serializers.ModelSerializer):
    user_ptr = serializers.PrimaryKeyRelatedField(read_only=True)
    username = serializers.CharField(required=True)
    funcao = serializers.SlugRelatedField(
        slug_field='ID_Funcao', queryset=Funcao.objects.all(), required=False, allow_null=True
    )
    direccao = serializers.SlugRelatedField(
        slug_field='ID_Direccao', queryset=Direccao.objects.all(), required=False, allow_null=True
    )
    departamento = serializers.SlugRelatedField(
        slug_field='ID_Departamento', queryset=Departamento.objects.all(), required=False, allow_null=True
    )
    funcao_nome = serializers.SerializerMethodField()
    direccao_nome = serializers.SerializerMethodField()
    departamento_nome = serializers.SerializerMethodField()
    # nome_completo removido

    class Meta:
        model = Funcionario
        fields = '__all__'
        extra_kwargs = {
            'password': {'write_only': True},
            'ID_Funcionario': {'required': False},
        }

    def get_funcao_nome(self, obj):
        return obj.funcao.nome if obj.funcao else None

    def get_direccao_nome(self, obj):
        return obj.direccao.nome if obj.direccao else None

    def get_departamento_nome(self, obj):
        return obj.departamento.nome if obj.departamento else None

    def create(self, validated_data):
        password = validated_data.pop('password')
        funcionario = Funcionario(**validated_data)
        funcionario.set_password(password)
        funcionario.save()
        return funcionario

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance
class UserPermissionBSOLSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPermissionBSOL
        fields = '__all__'
    
class ActividadesLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActividadesLog
        fields = '__all__'

class NotificacaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notificacao
        fields = '__all__'

