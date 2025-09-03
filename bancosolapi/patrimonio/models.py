from django.db import models

class Patrimonio(models.Model):

    ESTADO_FISICO_CHOICES = [
        ('Novo', 'Novo'),
        ('Usado', 'Usado'),
        ('Danificado', 'Danificado'),
    ]

    CATEGORIA_CHOICES = [
        ('Dinheiro', 'Dinheiro'),
        ('Joias', 'Joias'),
        ('Documentos', 'Documentos'),
        ('Eletrônicos', 'Eletrônicos'),
        ('Outros', 'Outros'),
    ]
    CLASSIFICACAO_CHOICES = [
        ('Bens Tangíveis', 'Bens Tangíveis'),
        ('Bens Intangíveis', 'Bens Intangíveis'),
    ]

    Id_patrimonio= models.CharField(max_length=100, primary_key=True, unique=True)
    descricao = models.CharField(max_length=255)
    categoria = models.CharField(max_length=100, choices=CATEGORIA_CHOICES, default='Outros')
    valorAquisicao = models.CharField(max_length=255)  # Utiliza CharField para manter o formato fornecido
    vidaUtil = models.CharField(max_length=255)
    localizacao = models.CharField(max_length=255)
    dataAquisicao = models.CharField(max_length=255)  # Utiliza CharField para manter o formato fornecido
    fornecedor = models.CharField(max_length=255)
    notaFiscal = models.CharField(max_length=255)
    estadoFisico = models.CharField(max_length=60,choices=ESTADO_FISICO_CHOICES, default='Novo')
    localArmazenamento = models.CharField(max_length=255)
    classificacao = models.CharField(max_length=100,choices=CLASSIFICACAO_CHOICES, default='Bens Tangíveis')

    class Meta:
        db_table = 'BSOL_Patrimonio'

    @staticmethod
    def generate_id():
        last_patrimonio = Patrimonio.objects.last()
        if last_patrimonio:
            last_id = int(last_patrimonio.Id_patrimonio.split("_")[-1])
            new_id = last_id + 1
        else:
            new_id = 1
        return f"BSOL_{new_id:015}"

    def save(self, *args, **kwargs):
        if not self.Id_patrimonio:
            self.Id_patrimonio = self.generate_id()
        while Patrimonio.objects.filter(Id_patrimonio=self.Id_patrimonio).exists():
            self.Id_patrimonio = self.generate_id()

        super(Patrimonio, self).save(*args, **kwargs)

class Entrada(models.Model):
    CATEGORIA_CHOICES = [
        ('Bens Tangíveis', 'Bens Tangíveis'),
        ('Bens Intangíveis', 'Bens Intangíveis'),
    ]
    
    DIRECCAO_CHOICES = [
    ('DSG', 'Direção Geral'),
    ('DTI', 'Direção de Tecnologia e Inovação'),
    ('DOQ', 'Direção de Operações'),
    ('DOP', 'Direção Comercial'),
    ('GCO', 'Direção de Compliance e Auditoria'),
    ('DTE', 'Direção de Estratégia e Planejamento'),
    ('DGR', 'Direção de Recursos Humanos'),
    ]

    Id_entrada= models.CharField(max_length=100, primary_key=True, unique=True)
    descricao = models.TextField()
    nome_bem = models.CharField(max_length=200)
    numero_serie = models.CharField(max_length=200)
    departamento = models.CharField(max_length=200, choices=DIRECCAO_CHOICES)
    categoria = models.CharField(max_length=50, choices=CATEGORIA_CHOICES)
    valor_aquisicao = models.CharField(max_length=50)
    data_aquisicao = models.DateTimeField()
    data_entrada = models.DateTimeField(auto_now_add=True)
    localizacao = models.CharField(max_length=200)
    quantidade = models.CharField(max_length=20)
    nivel_minimo = models.CharField(max_length=20)
    nivel_maximo = models.CharField(max_length=20)
    fornecedor = models.CharField(max_length=200)
    file = models.FileField(upload_to='uploads/', blank=True, null=True)

    class Meta:
        db_table = 'BSOL_Entrada'

    @staticmethod
    def generate_id():
        last_entrada = Entrada.objects.last()
        if last_entrada:
            last_id = int(last_entrada.Id_entrada.split("_")[-1])
            new_id = last_id + 1
        else:
            new_id = 1
        return f"BSOL_{new_id:015}"

    def save(self, *args, **kwargs):
        if not self.Id_entrada:
            self.Id_entrada = self.generate_id()
        while Entrada.objects.filter(Id_entrada=self.Id_entrada).exists():
            self.Id_entrada = self.generate_id()

        super(Entrada, self).save(*args, **kwargs)


# ------------------ NOVOS MODELOS MANUTENÇÃO ------------------

class OrdemServico(models.Model):
    PRIORIDADE_CHOICES = [
        ('Baixa', 'Baixa'),
        ('Média', 'Média'),
        ('Alta', 'Alta'),
    ]
    STATUS_CHOICES = [
        ('Pendente', 'Pendente'),
        ('Em andamento', 'Em andamento'),
        ('Concluído', 'Concluído'),
    ]
    Id_ordem = models.CharField(max_length=100, primary_key=True, unique=True)
    empresa = models.CharField(max_length=100)
    departamento = models.CharField(max_length=100)
    numero_ordem = models.CharField(max_length=30, unique=True)
    data_emissao = models.DateField()
    responsavel_emissao = models.CharField(max_length=100)
    prioridade = models.CharField(max_length=20, choices=PRIORIDADE_CHOICES)
    codigo_patrimonio = models.CharField(max_length=100)
    data_emissao_equip = models.DateField(null=True, blank=True)
    prioridade_equip = models.CharField(max_length=20, blank=True)
    localizacao = models.CharField(max_length=100)
    fabricante = models.CharField(max_length=100, blank=True)
    modelo_serie = models.CharField(max_length=100, blank=True)
    descricao_equipamento = models.TextField(blank=True)
    tipo_manutencao = models.CharField(max_length=100, blank=True)
    prioridade_problema = models.CharField(max_length=100, blank=True)
    descricao_problema = models.TextField(blank=True)
    fotos = models.FileField(upload_to='ordemservico/fotos/', null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pendente')
    data_criacao = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'BSOL_OrdemServico'

    @staticmethod
    def generate_id():
        last_ordem = OrdemServico.objects.last()
        if last_ordem:
            last_id = int(last_ordem.Id_ordem.split("_")[-1])
            new_id = last_id + 1
        else:
            new_id = 1
        return f"BSOL_{new_id:015}"

    def save(self, *args, **kwargs):
        if not self.Id_ordem:
            self.Id_ordem = self.generate_id()
        while OrdemServico.objects.filter(Id_ordem=self.Id_ordem).exists():
            self.Id_ordem = self.generate_id()
        super(OrdemServico, self).save(*args, **kwargs)

class PlanoExecucao(models.Model):
    STATUS_CHOICES = [
        ('Pendente', 'Pendente'),
        ('Em andamento', 'Em andamento'),
        ('Concluído', 'Concluído'),
    ]
    Id_plano = models.CharField(max_length=100, primary_key=True, unique=True)
    ordem_servico = models.ForeignKey(OrdemServico, on_delete=models.CASCADE, related_name='planos')
    data_inicio = models.DateField()
    data_conclusao = models.DateField(null=True, blank=True)
    equipa = models.CharField(max_length=100)
    materiais = models.TextField(blank=True)
    procedimentos = models.TextField(blank=True)
    anexos = models.FileField(upload_to='planoexecucao/anexos/', null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pendente')
    data_criacao = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'BSOL_PlanoExecucao'

    @staticmethod
    def generate_id():
        last_plano = PlanoExecucao.objects.last()
        if last_plano:
            last_id = int(last_plano.Id_plano.split("_")[-1])
            new_id = last_id + 1
        else:
            new_id = 1
        return f"BSOL_{new_id:015}"

    def save(self, *args, **kwargs):
        if not self.Id_plano:
            self.Id_plano = self.generate_id()
        while PlanoExecucao.objects.filter(Id_plano=self.Id_plano).exists():
            self.Id_plano = self.generate_id()
        super(PlanoExecucao, self).save(*args, **kwargs)

    