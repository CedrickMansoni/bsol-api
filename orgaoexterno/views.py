from rest_framework.response import Response
from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework import status
from .models import *
from .serializers import *
from datetime import datetime

from rest_framework.pagination import PageNumberPagination
from django.db.models import Q


#================================================= Paginacao =======================

class FixedPageNumberPagination(PageNumberPagination):
    page_size = 20  # Número fixo de registros por página
    page_size_query_param = None  # Desabilita o ajuste do tamanho da página via query param
    max_page_size = 20  # Define o máximo como 25 para garantir o tamanho fixo

#=====================================================================================

# Create your views here.
@api_view(['POST'])
def Entidade_create(request):
    if request.method == 'POST':
        serializer = EntidadeSerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def Fornecedores_list(request):
    # Buscando todas as entidades
    pessoas = Entidade.objects.all()
        # Usando o paginator
    paginator = FixedPageNumberPagination()
    paginated_pessoas = paginator.paginate_queryset(pessoas, request)
    
    # Serializando os dados
    serializer = EntidadeSerializer(paginated_pessoas, many=True)
    
    # Retornando a resposta paginada
    return paginator.get_paginated_response(serializer.data)

@api_view(['DELETE'])
def Fornecedores_delete(request, pk):
    try:
        fornecedor = Fornecedores.objects.get(pk=pk)
    except Fornecedores.DoesNotExist:
        return Response({'error': 'Fornecedor não encontrado'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'DELETE':
        fornecedor.delete()
        return Response({'message': 'Fornecedor deletado com sucesso'}, status=status.HTTP_204_NO_CONTENT)

@api_view(['GET'])
def Fornecedores_Consulta_CSI(request):
    # Pegando o parâmetro de consulta (query)
    search_query = request.GET.get('search', None)

    # Filtrando os fornecedores
    fornecedores = Entidade.objects.filter(tipo_entidade='Fornecedor')

    # Se houver um parâmetro de busca (search), filtramos por ele em vários campos
    if search_query:
        fornecedores = fornecedores.filter(
            Q(Id_Entidade__icontains=search_query) | 
            Q(nif__icontains=search_query) | 
            Q(nome__icontains=search_query) | 
            Q(telefone__icontains=search_query) | 
            Q(email__icontains=search_query)
        )
        # Ordenar os fornecedores, por exemplo, por nome
    fornecedores = fornecedores.order_by('nome')
    
    # Serializando os dados
    serializer = EntidadeSerializer(fornecedores, many=True)

    # Retornando a resposta sem paginação
    return Response(serializer.data)