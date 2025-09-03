from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('servico/cirardocumento/visualizar/', views.visualizar_documento, name='visualizar_documento'),
    path('servico/cirardocumento/download/', views.download_documento, name='download_documento'),

    path('arquivo/listar', views.listar_arquivos_Storage, name='listar_arquivos_Storage'),
    path('arquivo/filtro_data', views.listar_arquivos_pdf_FiltroPorData, name='listar_arquivos_pdf_Filtro_Por_Data'),
    path('arquivo/busca_avancada', views.listar_arquivos_pdf_BuscaAvancada, name='listar_arquivos_pdf_BuscaAvancada'),

    path('arquivo/filtro_por_tipo', views.listar_arquivos_FiltroPorTipo, name='listar_arquivos_FiltroPorTipo'),

    path('cpsingulars/', views.cpsingular_list, name='cpsingular_list'),
    path('cpsingulars/create/', views.cpsingular_create, name='cpsingular_create'),
    path('cpsingulars/pesquisa/<str:nif>/', views.cpsingular_por_nif, name='cpsingular_por_nif'),

    path('parametrizar_documento/cadastrar/', views.cadastrar_parametrizar_documento, name='cadastrar_parametrizar_documento'),
    path('parametrizar_documento/visualizar/', views.visualizar_parametrizar_documento, name='visualizar_parametrizar_documento'),

    path('parametrizar-documento/consultar/', views.consultar_parametrizar_documento, name='consultar_parametrizar_documento'),

    # path('criar_arquivo_com_intervenientes/cadastrar/', views.criar_arquivo_com_intervenientes, name='criar_arquivo_com_intervenientes'),
    
    path('visualizar_arquivos_por_intervalo_de_datas/pesquisasimples/', views.visualizar_arquivos_por_intervalo_de_datas, name='visualizar_arquivos_por_intervalo_de_datas'),

    path('solicitacao/criar/', views.SolicitacaoCSICreateView, name='SolicitacaoCSICreateView'),
    path('solicitacao/listar/', views.SolicitacaoCSIListView, name='SolicitacaoCSIListView'),
    path('solicitacao/listar/direcao/<str:direcao>/', views.SolicitacaoCSIDirecaoListView, name='SolicitacaoCSIDirecaoListView'),
    path('solicitacao/atualizar/estado/<str:num_solicitacao>/', views.SolicitacaoCSIUpdateEstadoView, name='SolicitacaoCSIUpdateEstadoView'),


    path('servico/cirardocumento/registrar/', views.cadastrar_criardocumento, name='cadastrar_Criar_Documento'),
    path('servico/cirardocumento/listar/', views.listar_documentosCriados, name='Listar_Documento_Criados'),
    path('servico/cirardocumento/listar/criadospormin/', views.listar_documentosCriadosPorMin, name='listar_documentosCriadosPorMin'),

    path('servico/cirardocumento/listar/anexo/', views.documento_anexos, name='documento_anexos'),


]+ static('storage_Teste/', document_root=settings.STORAGE_ROOT)
