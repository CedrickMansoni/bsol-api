from rest_framework import status
from rest_framework.response import Response
from rest_framework import viewsets
from .models import Direccao, Departamento, Funcao
from .serializers import DireccaoSerializer, DepartamentoSerializer, FuncaoSerializer

class DireccaoViewSet(viewsets.ModelViewSet):
    queryset = Direccao.objects.all()
    serializer_class = DireccaoSerializer

class DepartamentoViewSet(viewsets.ModelViewSet):
    queryset = Departamento.objects.all()
    serializer_class = DepartamentoSerializer

class FuncaoViewSet(viewsets.ModelViewSet):
    queryset = Funcao.objects.all()
    serializer_class = FuncaoSerializer

from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes
from django.contrib.auth import authenticate, login
from rest_framework.authtoken.models import Token
from django.contrib.auth.hashers import make_password
from .serializers import *
from .models import *
from django.contrib import messages
from rest_framework.permissions import IsAuthenticated
from django.core.exceptions import ObjectDoesNotExist
from twilio.rest import Client
from django.utils.crypto import get_random_string
from django.db.models import Q
import os

codigo_autenticacao_gerado = None

# Função para enviar SMS usando Twilio
def enviar_sms(telefone, codigo_autenticacao):
    account_sid = os.getenv('TWILIO_ACCOUNT_SID')
    auth_token = os.getenv('TWILIO_AUTH_TOKEN')
    client = Client(account_sid, auth_token)
# ESTOU USANDO O NUMERO DO CEO NA CONTA KIZAIDI2024
    message = client.messages.create(
      from_=os.getenv('TWILIO_PHONE_NUMBER'), 
      body=f'Seu código de autenticação para Arquivo Digital-Banco Sol é: {codigo_autenticacao}. Use este código para acessar sua conta. Obrigado!',
      to='+244923652110'
    )

@api_view(['POST'])
def login(request):
    # Dentro da função de login
    global codigo_autenticacao_gerado
    if request.method == 'POST':
        email = request.data.get('email')
        password = request.data.get('password')
        telefone = request.data.get('telefone')
        # DEPURAÇÃO
        print("LOGIN DEBUG - EMAIL:", email)
        print("LOGIN DEBUG - PASSWORD:", password)
        print("LOGIN DEBUG - TELEFONE:", telefone)

        # print(telefone)
        # Autentica o usuário com as credenciais fornecidas
        # Tenta autenticar por telefone e senha
        authenticated_user = authenticate(telefone=telefone, password=password)
        # Se falhar, tenta autenticar por email e senha
        if not authenticated_user:
            authenticated_user = authenticate(username=email, password=password)
        print("LOGIN DEBUG - AUTHENTICATED_USER:", authenticated_user)

        if authenticated_user:
            # Gera um token de acesso
            token, _ = Token.objects.get_or_create(user=authenticated_user)
            
            # Gera um código de autenticação de 5 dígitos
            # codigo_autenticacao = get_random_string(length=5, allowed_chars='1234567890')

            # Envia o código de autenticação por SMS
            # enviar_sms('+244938929116', codigo_autenticacao)
            # print(codigo_autenticacao)
            # codigo_autenticacao_gerado = codigo_autenticacao
            # print(codigo_autenticacao)

            # Filtra o Funcionario pelo telefone do User
            #funcionario = Funcionario.objects.get(telefone=telefone)

            try:
                # Busca o Funcionario pelo telefone
                funcionario = Funcionario.objects.get(telefone=telefone)
                # Busca a lista de permissões com base no ID do Funcionario encontrado
                listaDePermissoes = UserPermissionBSOL.objects.filter(ID_Funcionario=funcionario.ID_Funcionario)

            except Funcionario.DoesNotExist:
                # Se não encontrar o Funcionario, define a variável como None ou um objeto vazio
                funcionario = None
                # Busca permissões utilizando o telefone como fallback
                listaDePermissoes = UserPermissionBSOL.objects.filter(ID_Funcionario=telefone)

            # Serializa a lista de permissões
            serializer = UserPermissionBSOLSerializer(listaDePermissoes, many=True)

            # return Response({
            #     'id': funcionario.ID_Funcionario,
            #     'username': funcionario.username,
            #     'departamento': funcionario.direccao,
            #     'email': authenticated_user.email,
            #     'listaDePermissoes': serializer.data,
            #     'logged_in': True,
            #     'token': token.key,
            # }, status=status.HTTP_200_OK)
        
        # Retorna a resposta, adaptando para o caso onde `funcionario` pode ser None
            if funcionario:
                return Response({
                    'id': funcionario.ID_Funcionario,
                    'username': funcionario.username,
                    'direccao': funcionario.direccao.ID_Direccao if funcionario.direccao else None,
                    'direccao_nome': funcionario.direccao.nome if funcionario.direccao else None,
                    'departamento': funcionario.departamento.ID_Departamento if funcionario.departamento else None,
                    'departamento_nome': funcionario.departamento.nome if funcionario.departamento else None,
                    'funcao': funcionario.funcao.ID_Funcao if funcionario.funcao else None,
                    'funcao_nome': funcionario.funcao.nome if funcionario.funcao else None,
                    'email': authenticated_user.email,
                    'listaDePermissoes': serializer.data,
                    'logged_in': True,
                    'token': token.key,
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    'id': telefone,  # Usa o telefone como fallback, já que não encontrou o Funcionario
                    'username': 'ADMIN',
                    'direccao': None,
                    'departamento': None,
                    'funcao': None,
                    'email': authenticated_user.email,
                    'listaDePermissoes': serializer.data,
                    'logged_in': True,
                    'token': token.key,
                }, status=status.HTTP_200_OK)
        else:
            # Se as credenciais forem inválidas, retorna um erro de não autorizado
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

@api_view(['POST'])
def verificar_autenticacao(request):
    global codigo_autenticacao_gerado
    if request.method == 'POST':
        codigo_digitado = request.data.get('codeAutenticate')
        # print(codigo_digitado)
        if codigo_digitado == codigo_autenticacao_gerado:
            return Response({'message': 'Código de autenticação correto'}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Código de autenticação incorreto'}, status=status.HTTP_400_BAD_REQUEST)


# Função para reenviar o código de autenticação
@api_view(['POST'])
def reenviar_codigo(request):
    if request.method == 'POST':
        telefone = '+244923652110'

        # Verifica se um código de autenticação foi gerado anteriormente
        if codigo_autenticacao_gerado:
            # Reenvia o código de autenticação
            enviar_sms(telefone, codigo_autenticacao_gerado)
            return Response({'message': 'Código de autenticação reenviado'}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Nenhum código de autenticação gerado anteriormente'}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    if request.method == 'POST':
        try:
            # Verifica se o usuário possui um token antes de deletá-lo
            if hasattr(request.user, 'auth_token'):
                request.user.auth_token.delete()
                return Response({'message': 'Successfully logged out.'}, status=status.HTTP_200_OK)
            else:
                return Response({'error': 'User does not have a token'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
def create_funcionario(request):
    if request.method == 'POST':
        serializer = FuncionarioSerializer(data=request.data)
        
        # Validar os dados recebidos
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def list_funcionarios(request):
    funcionarios = Funcionario.objects.all()
    # ur=User.objects.all()
    # ID_Funcionario='BSOL_000000000000001'

    # Funcionario.objects.filter(ID_Funcionario=ID_Funcionario).delete()
    # funcionarios.delete()
    # ur.delete()
    # UserPermissionBSOL.objects.filter(ID_Funcionario=ID_Funcionario).delete()

    serializer = FuncionarioSerializer(funcionarios, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def list_users(request):
    """
    List all users with username and email.
    """
    users = User.objects.all()
    serializer = UserSerializer(users, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def funcionario_interveniente(request):
    busca = request.GET.get('query', None)

    if not busca:
        return Response({"error": "Parâmetro 'busca' é necessário"}, status=status.HTTP_400_BAD_REQUEST)

    # Tenta buscar por ID, nome, número de documento ou telefone
    funcionarios = Funcionario.objects.filter(
        Q(ID_Funcionario__icontains=busca) | 
        Q(username__icontains=busca) | 
        Q(num_documento__icontains=busca) | 
        Q(telefone__icontains=busca)
    )

    serializer = FuncionarioSerializer(funcionarios, many=True)
    return Response(serializer.data)

@api_view(['PUT'])
def update_senha_funcionario(request):
    # Obter o ID do funcionário e a nova senha via parâmetros de consulta (query params)
    funcionario_id = request.GET.get('funcionario_id', None)
    nova_senha = request.GET.get('password', None)

    # Verificar se os parâmetros necessários foram fornecidos
    if not funcionario_id or not nova_senha:
        return Response({"erro": "Parâmetros incompletos."}, status=status.HTTP_400_BAD_REQUEST)

    try:
        # Obter o funcionário pelo ID fornecido
        funcionario = Funcionario.objects.get(ID_Funcionario=funcionario_id)
    except Funcionario.DoesNotExist:
        return Response({"erro": "Funcionário não encontrado."}, status=status.HTTP_404_NOT_FOUND)

    # Atualizar a senha do funcionário
    funcionario.set_password(nova_senha)  # Criptografa a nova senha
    funcionario.save(update_fields=['password'])  # Salva apenas a senha

    # Retornar uma resposta de sucesso
    return Response({"mensagem": "Senha atualizada com sucesso!"}, status=status.HTTP_200_OK)

# ========================================================== PERMISSOES ===================================

@api_view(['PUT'])
def funcionario_atualizar_permissao(request, id):
    try:
        # Obtém o registro existente com o ID_Funcionario
        user_permission = UserPermissionBSOL.objects.get(ID_Funcionario=id)
    except UserPermissionBSOL.DoesNotExist:
        return Response({'error': 'ID_Funcionario não encontrado'}, status=status.HTTP_404_NOT_FOUND)
    
    serializer = UserPermissionBSOLSerializer(user_permission, data=request.data, partial=True)
    
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def funcionario_consulta(request, id):
    """
    Consulta um único funcionário pelo ID.
    """
    try:
        # Consulta por ID: retorna um único funcionário
        funcionario = UserPermissionBSOL.objects.get(ID_Funcionario=id)
        serializer = UserPermissionBSOLSerializer(funcionario)
        return Response(serializer.data)
    except UserPermissionBSOL.DoesNotExist:
        return Response({"error": "Funcionário não encontrado"}, status=status.HTTP_404_NOT_FOUND)

# ============================================================= ACTIVIDADES ===================================

@api_view(['GET'])
def listar_actividades(request):
    criador_atividade_id = request.query_params.get('ID_User', None)
    
    if criador_atividade_id is not None:
        # Filtra as atividades pelo criador e ordena da mais recente para a mais antiga
        atividades = ActividadesLog.objects.filter(criador_actividade_id=criador_atividade_id).order_by('-data_actividade')
    else:
        # Se não houver um criador especificado, retorna todas as atividades
        atividades = ActividadesLog.objects.all().order_by('-data_actividade')

    serializer = ActividadesLogSerializer(atividades, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)

# ==============================================================END============================================


# ============================================================= NOTIFICACOES ===================================

@api_view(['GET'])
def listar_notificacoes(request):
    Id = request.query_params.get('ID_User', None)
    
    if Id is not None:
        # Filtra as notificações pelo receptor e ordena da mais recente para a mais antiga
        notificacoes = Notificacao.objects.filter(Receptor_id=Id).order_by('-created_at')
    else:
        # Se não houver um ID de usuário especificado, retorna todas as notificações
        notificacoes = Notificacao.objects.all().order_by('-created_at')

    # Preparando os dados para adicionar o nome do quem mencionou
    notificacoes_completas = []
    
    for notificacao in notificacoes:
        # Tenta buscar o nome do funcionário que mencionou com base no Id_Quem_mencionou
        try:
            funcionario = Funcionario.objects.get(ID_Funcionario=notificacao.Id_Quem_mencionou)
            nome_quem_mencionou = funcionario.username
        except Funcionario.DoesNotExist:
            nome_quem_mencionou = "Desconhecido"  # Caso o funcionário não seja encontrado

        # Adiciona o campo 'nome_quem_mencionou' ao dicionário de resposta
        notificacao_dict = {
            'Receptor_id': notificacao.Receptor_id,
            'Id_Documento_mencionado': notificacao.Id_Documento_mencionado,
            'Id_Quem_mencionou': notificacao.Id_Quem_mencionou,
            'nome_quem_mencionou': nome_quem_mencionou,  # Nome do funcionário mencionado
            'tipo_notificacao': notificacao.tipo_notificacao,
            'is_read': notificacao.is_read,
            'created_at': notificacao.created_at,
            'read_at': notificacao.read_at
        }
        
        notificacoes_completas.append(notificacao_dict)

    return Response(notificacoes_completas, status=status.HTTP_200_OK)

# ==============================================================END============================================
