from rest_framework.response import Response
from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework import status

from .models import *
from .serializers import *
from datetime import datetime

# ================================================================== MODULO REUNIAO ==================================

@api_view(['POST'])
def SalaCreateView(request):
    if request.method == 'POST':
        serializer = RegistroSalaReuniaoSerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def SalaListView(request):
    if request.method == 'GET':
        salas = RegistroSalaReuniao.objects.all()
        serializer = RegistroSalaReuniaoSerializer(salas, many=True)
        return Response(serializer.data)

@api_view(['PUT', 'PATCH'])
def SalaUpdateView(request, id_sala):
    try:
        sala = RegistroSalaReuniao.objects.get(id_sala=id_sala)
    except RegistroSalaReuniao.DoesNotExist:
        return Response({"error": "Sala não encontrada"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'PUT':
        serializer = RegistroSalaReuniaoSerializer(sala, data=request.data)
    elif request.method == 'PATCH':
        serializer = RegistroSalaReuniaoSerializer(sala, data=request.data, partial=True)
    
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
def SalaDeleteView(request, id_sala):
    try:
        sala = RegistroSalaReuniao.objects.get(id_sala=id_sala)
    except RegistroSalaReuniao.DoesNotExist:
        return Response({"error": "Sala não encontrada"}, status=status.HTTP_404_NOT_FOUND)

    sala.delete()
    return Response({"message": "Sala excluída com sucesso"}, status=status.HTTP_204_NO_CONTENT)


@api_view(['POST'])
def criar_reuniao_com_intervenientes(request):
    if request.method == 'POST':
        reuniao_serializer = ReuniaoRegistroSerializer(data=request.data.get('reuniao', {}))
        
        if reuniao_serializer.is_valid():
            reuniao = reuniao_serializer.save()
            reuniao_id = reuniao.id_reuniao  # Obter o id_reuniao da ReuniaoRegistro criada
            intervenientes_data = request.data.get('intervenientes', [])
            
            for interveniente_data in intervenientes_data:
                interveniente_data['id_reuniao'] = reuniao_id  # Associar o interveniente à ReuniaoRegistro recém-criada
                interveniente_serializer = IntervenienteReuniaoSerializer(data=interveniente_data)
                
                if interveniente_serializer.is_valid():
                    interveniente_serializer.save()
                else:
                    # Se um dos Intervenientes não for válido, exclua a ReuniaoRegistro e retorne os erros
                    reuniao.delete()
                    return Response(interveniente_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            
            return Response(reuniao_serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(reuniao_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def listar_reunioes_intervenientes(request):
    if request.method == 'GET':
        reunioes = ReuniaoRegistro.objects.all()
        reunioes_serializer = ReuniaoRegistroSerializer(reunioes, many=True)
        return Response(reunioes_serializer.data)

# ================================================================== FIM DO MODULO ==================================
