from django.urls import path
from . import views

urlpatterns = [
    
    # ============================================ Reuniao ================================================

    path('listar_salas/', views.SalaListView, name='listar_salas'),
    path('criar_sala/', views.SalaCreateView, name='criar_sala'),
    path('atualizar_sala/<str:id_sala>/', views.SalaUpdateView, name='atualizar_sala'),
    path('excluir_sala/<str:id_sala>/', views.SalaDeleteView, name='excluir_sala'),
    path('marcar_reuniao/', views.criar_reuniao_com_intervenientes, name='criar_reuniao_com_intervenientes'),
    path('listar_reuniao/', views.listar_reunioes_intervenientes, name='listar_reunioes_intervenientes'),
   
    # ============================================ end ======================================================

]