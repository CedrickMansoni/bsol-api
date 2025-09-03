from rest_framework.response import Response
from django.http import Http404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework import status

from .models import *
from .serializers import *
from datetime import datetime
from rest_framework.pagination import PageNumberPagination
# from .pagination import FixedPageNumberPagination  # Importa a classe personalizada


@api_view(['POST'])
def Cadastrar_Patrimonio(request):
    if request.method == 'POST':
        serializer = PatrimonioSerializer(data=request.data)
        
        # Validar os dados recebidos
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# ================================================ LOGISTICA =====================================

@api_view(['POST'])
def Cadastrar_Entrada(request):
    if request.method == 'POST':
        serializer = EntradaSerializer(data=request.data)
        
        # Validar os dados recebidos
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# ================= MANUTENÇÃO ===================

@api_view(['POST'])
@permission_classes([AllowAny])
def Cadastrar_OrdemServico(request):
    serializer = OrdemServicoSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([AllowAny])
def Listar_OrdemServico(request):
    ordens = OrdemServico.objects.all().order_by('-data_criacao')
    serializer = OrdemServicoSerializer(ordens, many=True)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([AllowAny])
def Cadastrar_PlanoExecucao(request):
    serializer = PlanoExecucaoSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([AllowAny])
def Listar_PlanoExecucao(request):
    planos = PlanoExecucao.objects.all().order_by('-data_criacao')
    serializer = PlanoExecucaoSerializer(planos, many=True)
    return Response(serializer.data)
