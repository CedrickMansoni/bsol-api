from django.db import models

# Create your models here.

class BaseTicket(models.Model):

    PRIORIDADE_CHOICES = [
        ('Normal', 'Normal'),
        ('Urgente', 'Urgente'),
        ('Muito Urgente', 'Muito Urgente'),
    ]

    DEPARTAMENTO_CHOICES = [
        ('DSG', 'DSG'),
        ('DTI', 'DTI'),
        ('DOQ', 'DOQ'),
        ('DOP', 'DOP'),
        ('GCO', 'GCO'),
        ('DTE', 'DTE'),
        ('DGR', 'DGR'),
    ]

    STATUS_CHOICES = [
        ('Aberto', 'Aberto'),
        ('Em Progresso', 'Em Progresso'),
        ('Fechado', 'Fechado'),
    ]

    TIPO_TICKET_CHOICES = [
        ('Suporte', 'Suporte'),
        ('Manutenção', 'Manutenção'),
        ('Consulta', 'Consulta'),
        ('Requisição', 'Requisição'),
        ('Incidente', 'Incidente'),
        ('Solicitação', 'Solicitação'),
    ]

    id_ticket = models.CharField( max_length=70, primary_key=True,unique=True, db_index=True )
    titulo = models.CharField(max_length=50)
    descricao = models.TextField()
    prioridade = models.CharField(max_length=20,choices=PRIORIDADE_CHOICES,default='Normal')
    data_abertura = models.DateTimeField(auto_now_add=True)
    departamento = models.CharField(max_length=4,choices=DEPARTAMENTO_CHOICES)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES,default='Aberto' )
    tipo_ticket = models.CharField( max_length=20,choices=TIPO_TICKET_CHOICES,default='Suporte')
    documento = models.FileField( upload_to='documentos/',null=True, blank=True)
    atualizado_em = models.DateTimeField(null=True, blank=True)
    criado_por = models.CharField(max_length=70,null=True, blank=True)

    class Meta:
        # Defina o nome da tabela personalizado
        db_table = 'BSOL_Ticket'
    
    @staticmethod
    def generate_id():
        last_id_ticket = BaseTicket.objects.last()
        if last_id_ticket:
            last_id = int(last_id_ticket.id_ticket.split("_")[-1])
            new_id = last_id + 1
        else:
            new_id = 1
        return f"BSOL_{new_id:05}"

    def save(self, *args, **kwargs):
        if not self.id_ticket:
            self.id_ticket = self.generate_id()
        while BaseTicket.objects.filter(id_ticket=self.id_ticket).exists():
            self.id_ticket = self.generate_id()
        super(BaseTicket, self).save(*args, **kwargs)
