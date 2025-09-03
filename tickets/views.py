from rest_framework.response import Response
from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework import status
from .models import *
from .serializers import *
from datetime import datetime
from rest_framework.pagination import PageNumberPagination
from documental.pagination import FixedPageNumberPagination
import logging
from django.db.models import Q



@api_view(['POST'])
def Registro_Ticket(request):
    if request.method == 'POST':
        serializer = BaseTicketSerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def listar_documentosCriados(request):
    try:
        
        documentos = BaseTicket.objects.all().order_by('id_ticket')
        # documentos.delete()
        paginator = FixedPageNumberPagination()
        
        # Paginar os documentos
        resultado_paginado = paginator.paginate_queryset(documentos, request)
        
        # Serializar os documentos paginados
        serializer = BaseTicketSerializer(resultado_paginado, many=True)
        
        # Retornar a resposta paginada
        return paginator.get_paginated_response(serializer.data)
    
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    

@api_view(['GET'])
def listar_ultimos_7_tickets(request):
    try:
        # Buscar os 7 últimos tickets, ordenados pela data de criação de forma decrescente
        tickets = BaseTicket.objects.all().order_by('-data_abertura')[:7]
        
        # Serializar os tickets
        serializer = BaseTicketSerializer(tickets, many=True)
        
        # Retornar os 7 últimos tickets sem paginação
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['PUT'])
def Atualizar_Ticket(request, ticket_id):
    try:
        ticket = BaseTicket.objects.get(id_ticket=ticket_id)  # Buscando o ticket pelo ID
        
        serializer = BaseTicketSerializer(ticket, data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    except BaseTicket.DoesNotExist:
        return Response({"error": "Ticket não encontrado."}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['DELETE'])
def Deletar_Ticket(request, ticket_id):
    try:
        ticket = BaseTicket.objects.get(id=ticket_id)
        ticket.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    except BaseTicket.DoesNotExist:
        return Response({"error": "Ticket não encontrado."}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
@api_view(['GET'])
def consultar_tickets_por_periodo(request):
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')

    if not start_date or not end_date:
        return Response({"error": "As datas de início e fim são necessárias."}, status=status.HTTP_400_BAD_REQUEST)

    try:
        start_date = datetime.strptime(start_date, '%Y-%m-%d')
        end_date = datetime.strptime(end_date, '%Y-%m-%d')

        # Consultar os tickets no período especificado
        tickets = BaseTicket.objects.filter(data_abertura__range=(start_date, end_date))

        # Paginação
        paginator = PageNumberPagination()
        paginator.page_size = 10  # Defina o número de tickets por página
        resultado_paginado = paginator.paginate_queryset(tickets, request)

        # Serializar os tickets
        serializer = BaseTicketSerializer(resultado_paginado, many=True)
        return paginator.get_paginated_response(serializer.data)

    except ValueError:
        return Response({"error": "Formato de data inválido. Use YYYY-MM-DD."}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def consultar_tickets_por_tipo(request):
    tipo_ticket = request.query_params.get('tipo')

    if not tipo_ticket:
        return Response({"error": "O tipo de ticket é necessário."}, status=status.HTTP_400_BAD_REQUEST)

    try:
        # Consultar os tickets pelo tipo especificado
        tickets = BaseTicket.objects.filter(tipo_ticket=tipo_ticket)

        # Paginação
        paginator = PageNumberPagination()
        paginator.page_size = 10  # Defina o número de tickets por página
        resultado_paginado = paginator.paginate_queryset(tickets, request)

        # Serializar os tickets
        serializer = BaseTicketSerializer(resultado_paginado, many=True)
        return paginator.get_paginated_response(serializer.data)

    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def buscar_tickets_por_texto(request):
    texto = request.query_params.get('texto')

    if not texto:
        return Response({"error": "Texto de busca é obrigatório."}, status=status.HTTP_400_BAD_REQUEST)

    # Filtrar tickets que contenham o texto em campos relevantes
    tickets = BaseTicket.objects.filter(
        Q(descricao__icontains=texto) | 
        Q(tipo_ticket__icontains=texto)  # Adicione mais campos se necessário
    )

    # Paginação
    paginator = PageNumberPagination()
    paginator.page_size = 10  # Defina o número de tickets por página
    resultado_paginado = paginator.paginate_queryset(tickets, request)

    # Serializar os tickets
    serializer = BaseTicketSerializer(resultado_paginado, many=True)
    return paginator.get_paginated_response(serializer.data)