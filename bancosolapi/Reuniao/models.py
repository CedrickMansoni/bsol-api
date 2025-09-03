from django.db import models

class RegistroSalaReuniao(models.Model):
    id_sala = models.CharField(primary_key=True, max_length=10, unique=True)
    designacao = models.CharField(max_length=100)
    parecer = models.CharField(max_length=255,blank=True, null=True)
    capacidade_maxima = models.IntegerField()
    tipo_sala = models.CharField(max_length=50)
    categoria_sala = models.CharField(max_length=50)
    data_criacao = models.DateField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Gerar a chave primária personalizada automaticamente
        if not self.id_sala:
            ultimo_id = RegistroSalaReuniao.objects.all().order_by('id_sala').last()
            if not ultimo_id:
                self.id_sala = 'Bsol_0001'
            else:
                proximo_numero = int(ultimo_id.id_sala.split('_')[-1]) + 1
                self.id_sala = 'Bsol_{:04}'.format(proximo_numero)
        super(RegistroSalaReuniao, self).save(*args, **kwargs)

    class Meta:
        # Defina o nome da tabela personalizado
        db_table = 'BSOL_RegistroSalaReuniao'

    def __str__(self):
        return self.id_sala

class ReuniaoRegistro(models.Model):
    id_reuniao = models.CharField(primary_key=True, max_length=10, unique=True)
    assunto = models.CharField(max_length=255)
    data_hora_inicio = models.DateTimeField()
    data_hora_fim = models.DateTimeField()
    sala = models.CharField(max_length=255)
    data_criacao = models.DateTimeField(auto_now_add=True)
    anexo=models.CharField(max_length=255)
    
    def save(self, *args, **kwargs):
        # Gerar a chave primária personalizada automaticamente
        if not self.id_reuniao:
            ultimo_id = ReuniaoRegistro.objects.all().order_by('id_reuniao').last()
            if not ultimo_id:
                self.id_reuniao = 'Bsol_0001'
            else:
                proximo_numero = int(ultimo_id.id_reuniao.split('_')[-1]) + 1
                self.id_reuniao = 'Bsol_{:04}'.format(proximo_numero)
        super(ReuniaoRegistro, self).save(*args, **kwargs)

    class Meta:
        # Defina o nome da tabela personalizado
        db_table = 'BSOL_ReuniaoRegistro'

    def __str__(self):
        return self.id_reuniao  

class IntervenienteReuniao(models.Model):
    id_interveniente = models.CharField(max_length=100)  
    data_intervencao = models.DateField() 
    id_reuniao = models.ForeignKey(ReuniaoRegistro, on_delete=models.CASCADE, related_name='intervenientes_reuniao')

    class Meta:
        # Defina o nome da tabela personalizado
        db_table = 'BSOL_Intervenientes_reuniao'

    def __str__(self):
        return f"{self.id_interveniente} - {self.id_reuniao.id_reuniao}"