from django.urls import path
from . import views

urlpatterns = [
    path('cadastrar/bem/', views.Cadastrar_Patrimonio, name='Cadastrar_Patrimonio'),
    path('logistica/cadastrar/entrada/', views.Cadastrar_Entrada, name='Cadastrar_Entrada_Logistica'),

    # Manutenção
    path('manutencao/cadastrar/ordemservico/', views.Cadastrar_OrdemServico, name='Cadastrar_OrdemServico'),
    path('manutencao/listar/ordemservico/', views.Listar_OrdemServico, name='Listar_OrdemServico'),
    path('manutencao/cadastrar/planoexecucao/', views.Cadastrar_PlanoExecucao, name='Cadastrar_PlanoExecucao'),
    path('manutencao/listar/planoexecucao/', views.Listar_PlanoExecucao, name='Listar_PlanoExecucao'),
]