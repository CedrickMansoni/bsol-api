from django.urls import path
from . import views

urlpatterns = [
    path('cadastrar/', views.Entidade_create, name='Entidade_create'),
    path('fornecedores/list/', views.Fornecedores_list, name='Fornecedores_list'),
    path('fornecedores/consulta/csi/', views.Fornecedores_Consulta_CSI, name='Fornecedores_list'),
    path('fornecedores/delete/<str:pk>/', views.Fornecedores_delete, name='fornecedores_delete'),

]

