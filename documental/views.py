from rest_framework.response import Response
from django.http import Http404
from rest_framework.decorators import api_view
from rest_framework import status
from .models import *
from django.db.models import Q
from .serializers import *
from django.conf import settings
import os
from datetime import datetime
from rest_framework.pagination import PageNumberPagination
from .pagination import FixedPageNumberPagination  # Importa a classe personalizada
from .services import buscar_arquivos_pdf ,buscar_arquivos_pdf_FiltroPorData,buscar_arquivos_pdf_Pesquisa
import logging
from utilizador.utils import registrar_actividade 
from asgiref.sync import sync_to_async
import asyncio
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from django.http import FileResponse

@api_view(['GET'])
def cpsingular_list(request):
    cpsingulars = CPSingular.objects.all()
    serializer = CPSingularSerializer(cpsingulars, many=True)
    return Response(serializer.data)

@api_view(['POST'])
def cpsingular_create(request):
    serializer = CPSingularSerializer(data=request.data, allow_null=True, allow_blank=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def cpsingular_por_nif(request, nif):
    try:
        cpsingular = CPSingular.objects.get(NIF=nif)
    except CPSingular.DoesNotExist:
        raise Http404

    serializer = CPSingularSerializer(cpsingular)
    return Response(serializer.data)

# FUNCIONALIDADES DE CARREGAR DOCUMENTO INTERNO NO SISTEMA
# @api_view(['POST'])
# def criar_arquivo_com_intervenientes(request):
#     if request.method == 'POST':
#         arquivo_serializer = ArquivoCarregarDocumentoInternoSerializer(data=request.data)
#         if arquivo_serializer.is_valid():
#             intervenientes_data = request.data.pop('intervenientes_arquivo', [])
#             arquivo = arquivo_serializer.save()
#             for interveniente_data in intervenientes_data:
#                 interveniente_serializer = IntervenienteSerializer(data=interveniente_data)
#                 if interveniente_serializer.is_valid():
#                     interveniente = interveniente_serializer.save()
#                     arquivo.intervenientes_arquivo.add(interveniente)
#                 else:
#                     return Response(interveniente_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
#             return Response(arquivo_serializer.data, status=status.HTTP_201_CREATED)
#         return Response(arquivo_serializer.errors, status=status.HTTP_400_BAD_REQUEST)  


@api_view(['GET'])
def visualizar_todos_arquivos_com_intervenientes(request):
    try:
        documentos = ArquivoPDF.objects.all().order_by('data_criacao')
        # dt = Processamento.objects.all().order_by('ultima_execucao')
        # documentos.delete()
        # dt.delete()
        # Log para depuração
        # print(documentos)  # Verifique se os documentos estão corretos

        paginator = FixedPageNumberPagination()
        resultado_paginado = paginator.paginate_queryset(documentos, request)
        
        # Serializar os documentos paginados
        serializer = ArquivoPDFSerializer(resultado_paginado, many=True)

        # Log para depuração
        # print(serializer.data)  # Verifique a saída aqui

        return paginator.get_paginated_response(serializer.data)
    
    except Exception as e:
        # Logando o erro para fins de depuração
        print(f"Erro: {e}")
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
@api_view(['POST'])
def visualizar_arquivos_por_intervalo_de_datas(request):
    try:
        # Recebendo datas inicial e final da solicitação
        data_inicial_str = request.GET.get('data_inicial')
        data_final_str = request.GET.get('data_final')
        
        # Convertendo strings de datas para objetos datetime, se fornecidas
        if data_inicial_str:
            data_inicial = datetime.strptime(data_inicial_str, '%Y-%m-%d').date()
        else:
            data_inicial = None
        
        if data_final_str:
            data_final = datetime.strptime(data_final_str, '%Y-%m-%d').date()
        else:
            data_final = None
        
        # Filtrando os arquivos com base nas datas, se fornecidas
        if data_inicial and data_final:
            arquivos = ArquivoCarregarDocumentoInterno.objects.filter(data_criacao__range=(data_inicial, data_final))
        elif data_inicial:
            arquivos = ArquivoCarregarDocumentoInterno.objects.filter(data_criacao__gte=data_inicial)
        elif data_final:
            arquivos = ArquivoCarregarDocumentoInterno.objects.filter(data_criacao__lte=data_final)
        else:
            # Caso nenhuma data seja fornecida, retornar uma lista vazia
            arquivos = []
    except Exception as e:
        return Response({"error": f"Erro ao recuperar arquivos: {e}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    arquivos_data = []
    
    for arquivo in arquivos:
        arquivo_serializer = ArquivoCarregarDocumentoInternoSerializer(arquivo)
        
        try:
            intervenientes = arquivo.intervenientes_arquivo.all()
        except Exception as e:
            return Response({"error": f"Erro ao recuperar intervenientes para o arquivo {arquivo.ID_arquivo}: {e}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        intervenientes_serializer = IntervenienteSerializer(intervenientes, many=True)
        
        data = {
            "arquivo": arquivo_serializer.data,
            "intervenientes": intervenientes_serializer.data
        }
        
        arquivos_data.append(data)
    
    return Response(arquivos_data, status=status.HTTP_200_OK)
    
# FIM DAS INSTRUCOES
    

@api_view(['POST'])
def cadastrar_parametrizar_documento(request):
    serializer = ParametrizarDocumentoSerializer(data=request.data)
    if serializer.is_valid():
        actividade = serializer.save()
        # Chama a função de registrar a atividade
        registrar_actividade(
            criador_id=request.data['id_criador'],  # ID do usuário que Paramentrizou, vindo do request
            tipo="Parametrizou Documento",  # Tipo de atividade
            titulo=request.data['tipo_documento'],  # Descrição da atividade
            actividade_id=actividade.codigo_doc  # ID do Paramentro criado após o sav
        )
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def visualizar_parametrizar_documento(request):
    documentos = ParametrizarDocumento.objects.all()
    serializer = ParametrizarDocumentoSerializer(documentos, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def consultar_parametrizar_documento(request):
    # Verifica se o parâmetro de consulta 'codigo' foi passado na URL
    codigo = request.GET.get('codigo')
    descricao = request.GET.get('descricao')

    # Se 'codigo' foi fornecido, filtra os documentos por código
    if codigo:
        documentos = ParametrizarDocumento.objects.filter(codigo=codigo)
    # Se 'descricao' foi fornecida, filtra os documentos por descrição (parcialmente correspondente)
    elif descricao:
        documentos = ParametrizarDocumento.objects.filter(descricao__icontains=descricao)
    # Se nenhum parâmetro foi fornecido, retorna todos os documentos
    else:
        documentos = ParametrizarDocumento.objects.all()

    serializer = ParametrizarDocumentoSerializer(documentos, many=True)
    return Response(serializer.data)

# ================================================= SOLICITACAO DA CSI =================================================

@api_view(['POST'])
def SolicitacaoCSICreateView(request):
    if request.method == 'POST':
        serializer = SolicitacaoCSISerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def SolicitacaoCSIListView(request):
    solicitacoes = SolicitacaoCSI.objects.all()
    serializer = SolicitacaoCSISerializer(solicitacoes, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def SolicitacaoCSIAprovadoListView(request):
    solicitacoes_aprovadas = SolicitacaoCSI.objects.filter(estado='aprovado')
    serializer = SolicitacaoCSISerializer(solicitacoes_aprovadas, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def SolicitacaoCSIDirecaoListView(request, direcao):
    solicitacoes_por_direcao = SolicitacaoCSI.objects.filter(direcao=direcao)
    serializer = SolicitacaoCSISerializer(solicitacoes_por_direcao, many=True)
    return Response(serializer.data)

@api_view(['PUT'])
def SolicitacaoCSIUpdateEstadoView(request, num_solicitacao):
    try:
        solicitacao = SolicitacaoCSI.objects.get(NumSolicitacao=num_solicitacao)
    except SolicitacaoCSI.DoesNotExist:
        return Response({"message": "Solicitacao not found"}, status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'PUT':
        serializer = SolicitacaoCSISerializer(solicitacao, data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# ================================================================== END =============================================
    

# ================================================================== ARQUIVOS =============================================

@api_view(['GET'])
def listar_arquivos_Storage(request):
    # Recupera todos os arquivos PDF da base de dados
    arquivos = ArquivoPDF.objects.all().order_by('data_criacao')

    # arquivos = ArquivoPDF.objects.all().order_by('data_criacao')
    # dt = Processamento.objects.all().order_by('ultima_execucao')
    # arquivos.delete()
    # dt.delete()

    # Cria uma instância de FixedPageNumberPagination
    paginator = FixedPageNumberPagination()

    # Pagina os arquivos
    resultado_paginado = paginator.paginate_queryset(arquivos, request)

    # Serializa os dados dos arquivos
    serializer = ArquivoPDFSerializer(resultado_paginado, many=True)

    # Adiciona a contagem total e dados da página atual ao resultado
    response_data = {
        'total_arquivos': arquivos.count(),  # Total de arquivos na base de dados
        'count': paginator.page.paginator.count,  # Total de arquivos na página atual
        'num_pages': paginator.page.paginator.num_pages,  # Total de páginas
        'current_page': paginator.page.number,  # Página atual
        'arquivos': serializer.data
    }

    return paginator.get_paginated_response(response_data)


# Configura o logging
logging.basicConfig(level=logging.DEBUG)

@api_view(['GET'])
def listar_arquivos_pdf_BuscaAvancada(request):
    """
    API que lista arquivos PDF com busca avançada por texto nos atributos da tabela ArquivoPDF, com paginação.
    """
    try:
        # Obter o parâmetro de busca de texto da URL
        texto_busca = request.GET.get('Texto[searchText]', '').strip()

        # Criar uma query inicial sem filtro
        query = Q()

        # Se o texto de busca foi fornecido, adicionar o filtro na query
        if texto_busca:
            query &= Q(nome__icontains=texto_busca) | Q(tipoDoc__icontains=texto_busca) | Q(id_arquivo__icontains=texto_busca) | Q(data_criacao__icontains=texto_busca)

        # Buscar arquivos PDF no banco de dados que correspondem ao filtro
        arquivos = ArquivoPDF.objects.filter(query).order_by('-data_criacao')

        # Instanciando o paginador
        paginator = FixedPageNumberPagination()

        # Paginar os arquivos
        resultado_paginado = paginator.paginate_queryset(arquivos, request)

        # Serializar os arquivos paginados
        serializer = ArquivoPDFSerializer(resultado_paginado, many=True)

        # Retornar a resposta paginada
        return paginator.get_paginated_response(serializer.data)

    except Exception as e:
        # Em caso de erro, retornar uma resposta com o erro
        return Response({'erro': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def listar_arquivos_pdf_FiltroPorData(request):
    """
    API que lista arquivos PDF filtrados por data, com paginação.
    """

    try:
        
        # Obter as datas de início e fim dos parâmetros da URL listar_arquivos_pdf_BuscaAvancada
        Texto = request.GET.get('Texto[searchText]','')  # Formato esperado: dd/mm/aaaa

        # Buscar arquivos PDF filtrados por data
        arquivos = buscar_arquivos_pdf_Pesquisa(settings.STORAGE_ROOT_URL,Texto)
        
        # Instanciando o paginador
        paginator = FixedPageNumberPagination()
        
        # Paginar os arquivos
        resultado_paginado = paginator.paginate_queryset(arquivos, request)
        
        # Serializar os arquivos paginados
        serializer = ArquivoPDFSerializer(resultado_paginado, many=True)
        
        # Retornar a resposta paginada
        return paginator.get_paginated_response(serializer.data)
    
    except Exception as e:
        return Response({'erro': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def listar_arquivos_pdf_FiltroPorData(request):
    diretorio = settings.STORAGE_ROOT  # Substitua pelo caminho do seu HD externo 

    try:
        # Obter as datas de início e fim dos parâmetros da URL
        data_inicio = request.GET.get('data_inicio')  # Formato esperado: dd/mm/aaaa
        data_fim = request.GET.get('data_fim')        # Formato esperado: dd/mm/aaaa

        # Converter as datas de string para datetime
        if data_inicio:
            dia_inicio, mes_inicio, ano_inicio = map(int, data_inicio.split('/'))
            data_inicio = timezone.datetime(ano_inicio, mes_inicio, dia_inicio)

        if data_fim:
            dia_fim, mes_fim, ano_fim = map(int, data_fim.split('/'))
            data_fim = timezone.datetime(ano_fim, mes_fim, dia_fim) + timezone.timedelta(days=1)  # Inclui o final do dia

        # Filtrar arquivos PDF no banco de dados por data
        arquivos = ArquivoPDF.objects.all()
        if data_inicio and data_fim:
            arquivos = arquivos.filter(data_criacao__gte=data_inicio, data_criacao__lt=data_fim)
        elif data_inicio:
            arquivos = arquivos.filter(data_criacao__gte=data_inicio)
        elif data_fim:
            arquivos = arquivos.filter(data_criacao__lt=data_fim)

        # Instanciando o paginador
        paginator = FixedPageNumberPagination()

        # Paginar os arquivos
        resultado_paginado = paginator.paginate_queryset(arquivos.order_by('-data_criacao'), request)

        # Serializar os arquivos paginados
        serializer = ArquivoPDFSerializer(resultado_paginado, many=True)

        # Retornar a resposta paginada
        return paginator.get_paginated_response(serializer.data)

    except Exception as e:
        # Em caso de erro, retornar uma resposta com o erro
        return Response({'erro': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



@api_view(['GET'])
def listar_arquivos_FiltroPorTipo(request):
    """
    API que lista arquivos PDF filtrados por tipo de documento, com paginação.
    """
    try:
        # Obter o tipo de documento do parâmetro da URL
        tipo_documento = request.GET.get('tipo_documento', '').strip()  # Remover espaços em branco

        # Filtrar arquivos PDF no banco de dados por tipo de documento
        arquivos = ArquivoPDF.objects.all()
        
        if tipo_documento:
            arquivos = arquivos.filter(tipoDoc__iexact=tipo_documento)  # Filtragem sem diferenciar maiúsculas e minúsculas

        # Instanciando o paginador
        paginator = FixedPageNumberPagination()

        # Paginar os arquivos
        resultado_paginado = paginator.paginate_queryset(arquivos.order_by('-data_criacao'), request)

        # Serializar os arquivos paginados
        serializer = ArquivoPDFSerializer(resultado_paginado, many=True)

        # Retornar a resposta paginada
        return paginator.get_paginated_response(serializer.data)

    except Exception as e:
        # Em caso de erro, retornar uma resposta com o erro
        return Response({'erro': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# =========================================================================================================================

# ========================================================= CRIAR DOCUMENTO ===============================================

@api_view(['POST'])
def cadastrar_criardocumento(request):
    serializer = CriarDocumentoSerializer(data=request.data)
    if serializer.is_valid():
        documento = serializer.save()
        # Chama a função de registrar a atividade
        registrar_actividade(
            criador_id=request.data['id_criador'],  # ID do usuário que criou o documento, vindo do request
            tipo="Criou Documento",  # Tipo de atividade
            titulo=request.data['tipo_documento'],  # Descrição da atividade
            actividade_id=documento.id_documento  # ID do documento criado após o save
        )
        # Cria as notificações para os intervenientes
        documento.create_notifications()  # Chama o método de criação de notificações
        
        # Gerar PDF automaticamente a partir do campo conteudo_doc (HTML)
        try:
            from weasyprint import HTML
            conteudo_html = documento.conteudo_doc
            from django.conf import settings
            pdf_dir = os.path.join(settings.MEDIA_ROOT, 'documentos_gerados')
            os.makedirs(pdf_dir, exist_ok=True)
            pdf_filename = f'{documento.id_documento}.pdf'
            pdf_path = os.path.join(pdf_dir, pdf_filename)
            HTML(string=conteudo_html).write_pdf(pdf_path)
            # Montar URL pública para o PDF
            pdf_url = settings.MEDIA_URL + 'documentos_gerados/' + pdf_filename
            from django.utils import timezone
            ArquivoPDF.objects.create(
                id_arquivo=documento.id_documento,
                nome=pdf_filename,
                caminho=pdf_url,
                data_criacao=timezone.now()
            )
        except Exception as e:
            logging.error(f'Erro ao gerar PDF: {e}')
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def listar_documentosCriados(request):
    try:
        
        documentos = CriarDocumento.objects.all().order_by('id_documento')
        # documentos.delete()
        # Instanciando o paginado
        paginator = FixedPageNumberPagination()
        
        # Paginar os documentos
        resultado_paginado = paginator.paginate_queryset(documentos, request)
        
        # Serializar os documentos paginados
        serializer = CriarDocumentoSerializer(resultado_paginado, many=True)
        
        # Retornar a resposta paginada
        return paginator.get_paginated_response(serializer.data)
    
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def listar_documentosCriadosPorMin(request):
    try:
        # Obtendo o Id do Funcionário a partir dos parâmetros da requisição
        id_funcionario = request.GET.get('Id_Funcionario')

        # Filtrando documentos com base no Id_Funcionario (ajuste o filtro conforme necessário)
        if id_funcionario:
            documentos = CriarDocumento.objects.filter(id_criador=id_funcionario).order_by('id_documento')
        else:
            return Response({"error": "Id_Funcionario não fornecido."}, status=status.HTTP_400_BAD_REQUEST)

        # Instanciando o paginador
        paginator = FixedPageNumberPagination()
        
        # Paginar os documentos
        resultado_paginado = paginator.paginate_queryset(documentos, request)
        
        # Serializar os documentos paginados
        serializer = CriarDocumentoSerializer(resultado_paginado, many=True)
        
        # Retornar a resposta paginada
        return paginator.get_paginated_response(serializer.data)
    
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# ========================================================= END ===========================================================

    # ======================================================== ANEXAR DOCUMENTO ===============================================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def download_documento(request):
    id_documento = request.GET.get('id_documento')
    if not id_documento:
        return Response({"error": "id_documento é obrigatório"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        arquivo_pdf = ArquivoPDF.objects.get(id_arquivo=id_documento)
        caminho = arquivo_pdf.caminho
        # Se for uma URL absoluta (começa com http), faça streaming
        if caminho.startswith('http://') or caminho.startswith('https://'):
            import requests
            resp = requests.get(caminho, stream=True)
            if resp.status_code == 200:
                from django.http import StreamingHttpResponse
                response = StreamingHttpResponse(resp.raw, content_type='application/pdf')
                response['Content-Disposition'] = f'attachment; filename="{arquivo_pdf.nome}"'
                return response
            return Response({"error": "Arquivo PDF não encontrado na URL"}, status=status.HTTP_404_NOT_FOUND)
        # Se for caminho relativo (MEDIA_URL), construa o caminho físico
        if caminho.startswith(settings.MEDIA_URL):
            rel_path = caminho.replace(settings.MEDIA_URL, '')
            file_path = os.path.join(settings.MEDIA_ROOT, rel_path)
        # Se for caminho absoluto no sistema
        elif caminho.startswith('/'):
            file_path = caminho
        else:
            # fallback: tenta no MEDIA_ROOT
            file_path = os.path.join(settings.MEDIA_ROOT, caminho)
        if not os.path.exists(file_path):
            return Response({"error": "Arquivo PDF não encontrado no servidor"}, status=status.HTTP_404_NOT_FOUND)
        response = FileResponse(open(file_path, 'rb'), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{arquivo_pdf.nome}"'
        return response
    except ArquivoPDF.DoesNotExist:
        return Response({"error": "Arquivo PDF não encontrado para este documento"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def documento_anexos(request):
    busca = request.GET.get('query', None)  # Obtém o parâmetro de busca

    if not busca:
        return Response({"error": "Parâmetro 'query' é necessário"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        # Filtra documentos por ID, tipo de documento ou descrição
        documentos = CriarDocumento.objects.filter(
            Q(id_documento__icontains=busca) | 
            Q(tipo_documento__icontains=busca) | 
            Q(descricao__icontains=busca)
        )

        if not documentos.exists():
            return Response({"message": "Nenhum documento encontrado."}, status=status.HTTP_404_NOT_FOUND)

        # Serializa os documentos filtrados
        serializer = CriarDocumentoSerializer(documentos, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



@api_view(['GET'])
def visualizar_documento(request):
    id_documento = request.GET.get('id_documento')
    if not id_documento:
        return Response({"error": "id_documento é obrigatório"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        arquivo_pdf = ArquivoPDF.objects.get(id_arquivo=id_documento)
        caminho = arquivo_pdf.caminho
        # Corrigir resolução do caminho
        if caminho.startswith(settings.MEDIA_URL):
            rel_path = caminho.replace(settings.MEDIA_URL, '')
            file_path = os.path.join(settings.MEDIA_ROOT, rel_path)
        elif caminho.startswith('/'):
            # Trata como relativo a MEDIA_ROOT
            file_path = os.path.join(settings.MEDIA_ROOT, caminho.lstrip('/'))
        else:
            file_path = os.path.join(settings.MEDIA_ROOT, caminho)
        if os.path.exists(file_path):
            response = FileResponse(open(file_path, 'rb'), content_type='application/pdf')
            response['Content-Disposition'] = f'inline; filename="{os.path.basename(file_path)}"'
            return response
        # Se for uma URL absoluta (http/https)
        if caminho.startswith('http://') or caminho.startswith('https://'):
            resp = requests.get(caminho, stream=True)
            if resp.status_code == 200:
                response = StreamingHttpResponse(resp.raw, content_type='application/pdf')
                response['Content-Disposition'] = f'inline; filename="{arquivo_pdf.nome}"'
                return response
        return Response({"error": "Arquivo PDF não encontrado na URL"}, status=status.HTTP_404_NOT_FOUND)
    except ArquivoPDF.DoesNotExist:
        return Response({"error": "Arquivo PDF não encontrado para este documento"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)