from .models import *
from django.utils import timezone

def registrar_actividade(criador_id, tipo, titulo, actividade_id):
    """
    Função para registrar uma nova atividade no sistema.
    
    :param criador_id: ID do usuário que realizou a atividade
    :param tipo: Tipo de atividade realizada
    :param titulo: Título ou descrição da atividade
    :param actividade_id: ID da entidade criada ou modificada
    :return: Objeto da atividade log registrada
    """
    log = ActividadesLog.objects.create(
        criador_actividade_id=criador_id,
        tipo_actividade=tipo,
        titulo_actividade=titulo,
        actividade_criada_id=actividade_id,
        data_actividade=timezone.now()
    )
    return log


def registrar_notificacao(receptor_id, id_documento, id_quem_mencionou, tipo_notificacao):
    """Registra uma nova notificação."""
    notificacao = Notificacao(
        Receptor_id=receptor_id,
        Id_Documento_mencionado=id_documento,
        Id_Quem_mencionou=id_quem_mencionou,
        tipo_notificacao=tipo_notificacao
    )
    notificacao.save()
    return notificacao


