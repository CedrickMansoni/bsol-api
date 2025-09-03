from django.contrib import admin
from .models import Direccao, Departamento, Funcao

@admin.register(Direccao)
class DireccaoAdmin(admin.ModelAdmin):
    list_display = ('ID_Direccao', 'nome')
    search_fields = ('ID_Direccao', 'nome')

@admin.register(Departamento)
class DepartamentoAdmin(admin.ModelAdmin):
    list_display = ('ID_Departamento', 'nome', 'direccao')
    search_fields = ('ID_Departamento', 'nome')
    list_filter = ('direccao',)

@admin.register(Funcao)
class FuncaoAdmin(admin.ModelAdmin):
    list_display = ('ID_Funcao', 'nome', 'nivel_hierarquico', 'ativa')
    search_fields = ('ID_Funcao', 'nome')
    list_filter = ('ativa', 'nivel_hierarquico')


# Register your models here.
