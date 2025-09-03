from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'user/direccoes', views.DireccaoViewSet)
router.register(r'user/departamentos', views.DepartamentoViewSet)
router.register(r'user/funcoes', views.FuncaoViewSet)

urlpatterns = [
    # path('user/autenticado/<int:id>/', views.usuario_autenticado_id, name='usuario_autenticado_id'),
    # path('user/por-id/<str:id>/', views.usuario_por_id, name='usuario_por_id'),
    # path('user/autenticado/', views.usuario_autenticado, name='usuario_autenticado'),
    path('', include(router.urls)),

    path('login/', views.login, name='fazer_login'),
    path('logout/', views.logout, name='logout'),
    path('user/register/', views.create_funcionario, name='Cadastrar_funcionario'),
    path('user/list/', views.list_funcionarios, name='listar_funcionarios'),
    path('funcionario/atualizar_senha/', views.update_senha_funcionario, name='atualizar_senha_funcionario'),


    path('user/verificar_autenticacao/', views.verificar_autenticacao, name='verificar_autenticacao'),
    path('user/reenviar_codigo/', views.reenviar_codigo, name='reenviar_codigo'),

    path('funcionarios/update/permissao/<str:id>/', views.funcionario_atualizar_permissao, name='funcionario_atualizar_permissao'),  # Consulta todos os funcionários
    path('funcionarios/listar/permissao/<str:id>/', views.funcionario_consulta, name='funcionario_consulta'),  # Consulta por ID

    path('funcionarios/documental/interveniente/', views.funcionario_interveniente, name='funcionario_interveniente'),

    path('funcionario/actividades/listar/', views.listar_actividades, name='listar_actividades'),

    path('funcionario/notificacoes/listar/', views.listar_notificacoes, name='listar_notificacoes'),


]