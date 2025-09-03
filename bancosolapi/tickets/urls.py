from django.urls import path
from . import views

urlpatterns = [
    
    # ============================================ Ticket ================================================

    path('registrar/', views.Registro_Ticket, name='Registro_Ticket'),
    path('listar/geral/', views.listar_documentosCriados, name='listar_documentosCriados'),
    path('listar/ultimas/', views.listar_ultimos_7_tickets, name='listar_ultimos_7_tickets'),
    path('update/<str:id>/', views.Atualizar_Ticket, name='Atualizar_Ticket'),
    path('deletar/<str:id>/', views.Deletar_Ticket, name='Deletar_Ticket'),
    path('busca/periodo/', views.consultar_tickets_por_periodo, name='buscar_tickets_periodo'),
    path('busca/tipo/', views.consultar_tickets_por_tipo, name='buscar_tickets_tipo'),
    path('busca/avancada/', views.buscar_tickets_por_texto, name='busca_avancada_tickets'),
   
    # ============================================ end ======================================================

]