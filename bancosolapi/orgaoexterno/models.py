from django.db import models,transaction
from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.utils import timezone


class Entidade(models.Model):
    TIPO_ENTIDADE_CHOICES = [
        ('Reguladora', 'Reguladora'),
        ('Banco', 'Banco'),
        ('Fornecedor', 'Fornecedor'),
        ('Agente Externo', 'Agente Externo'),
    ]

    TIPO_BANCO_CHOICES = [
        ('Público', 'Público'),
        ('Privado', 'Privado'),
        ('Misto', 'Misto'),
    ]

    TIPO_AGENTE_CHOICES = [
        ('Comercial', 'Comercial'),
        ('Financeiro', 'Financeiro'),
        ('Logístico', 'Logístico'),
        ('Solicitadores', 'Solicitadores'),
        ('Advogados', 'Advogados'),
        ('Outro', 'Outro'),
    ]

    Id_Entidade=models.CharField(max_length=255, primary_key=True , unique=True)
    nif = models.CharField(max_length=20, unique=True)
    nome = models.CharField(max_length=255)
    tipo_entidade = models.CharField(max_length=90,choices=TIPO_ENTIDADE_CHOICES, default=0)
    tipo_banco = models.CharField(max_length=50, choices=TIPO_BANCO_CHOICES, blank=True, null=True)
    tipo_agente = models.CharField(max_length=50, choices=TIPO_AGENTE_CHOICES, blank=True, null=True)
    telefone = models.CharField(max_length=20)
    email = models.EmailField()
    data_cadastro = models.DateField(auto_now_add=True)
    natureza = models.CharField(max_length=255, blank=True, null=True)
    parecer = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'BSOL_OrgaoExterno'
    
    @staticmethod
    def generate_id():
    
        # Obtém o último ID do ano atual
        last_orgao = Entidade.objects.filter(Id_Entidade__startswith=f"BSOL_").order_by('Id_Entidade').last()
        if last_orgao:
            try:
                last_id = int(last_orgao.Id_Entidade.split("_")[-1])
            except ValueError:
                last_id = 0
        else:
            last_id = 0
        new_id = last_id + 1
        return f"BSOL_{new_id:015}"

    def save(self, *args, **kwargs):
        if not self.Id_Entidade:
            self.Id_Entidade = self.generate_id()
        # Verifica a exclusividade do ID antes de salvr
        with transaction.atomic():
            while Entidade.objects.filter(Id_Entidade=self.Id_Entidade).exists():
                self.Id_Entidade = self.generate_id()
            super(Entidade, self).save(*args, **kwargs)

class Fornecedores(Entidade):
    STATUS_CHOICES = [
        ('Activo', 'Activo'),
        ('Inativo', 'Inativo'),
        ('Pendente', 'Pendente'),
    ]
    
    # Campos adicionais para análise de dados
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Pendente')
    data_ultima_compra = models.DateField(blank=True, null=True)  # Data da última compra
    volume_transacoes = models.DecimalField(max_digits=15, decimal_places=2, blank=True, null=True)  # Valor total das transações
    numero_transacoes = models.PositiveIntegerField(blank=True, null=True)  # Número total de transações
    avaliacao = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)  # Avaliação do fornecedor
    categoria = models.CharField(max_length=255, blank=True, null=True)  # Categoria do fornecedor

    class Meta:
        db_table = 'BSOL_Fornecedores'