from django.db import models
from django.utils import timezone
from utilizador.models import Funcionario
from utilizador.utils import registrar_notificacao 
from django.conf import settings
import os

class Cliente(models.Model):
    NumeroConta = models.IntegerField()
    CodigoConta = models.CharField(max_length=100)
    DataAberturaConta = models.DateField()
    CodigoBalcao = models.CharField(max_length=100)
    NIF = models.CharField(max_length=100,primary_key=True) # chave primaria
    BairroFiscal = models.CharField(max_length=100)
    RuaNacional=models.CharField(max_length=100)
    Bairro= models.CharField(max_length=100)
    Municipio = models.CharField(max_length=100)
    Provincia = models.CharField(max_length=100)
    Pais = models.CharField(max_length=100) # Nao tem campo no Html


    class Meta:
        abstract = True

TIPO_FICHA_CHOICES = [ # Tipo de ficha fisica ou juridica
        ('Inicial', 'Inicial'),
        ('Substituição', 'Substituição'),
        ('Complementar', 'Complementar'),
    ]

TITULO_HONORIFICO_CHOICES = [ #Titulo
        ('Sr.', 'Sr.'),
        ('Sr.(a)', 'Sr.(a)'),
        ('Dr.(a)', 'Dr.(a)'),
        ('Eng.º(ª)', 'Eng.º(ª)'),
        ('Outro:', 'Outro:'),
    ]

SEXO_CHOICES = [ #Genero
        ('Masculino', 'Masculino'),
        ('Feminino', 'Feminino'),
    ]

HABILITACOES_CHOICES = [
        ('Ens. Primário', 'Ens. Primário'),
        ('Bacharelato', 'Bacharelato'),
        ('Licenciatura', 'Licenciatura'),
        ('Pós-Graduação', 'Pós-Graduação'),
        ('Doutoramento', 'Doutoramento'),
    ]

ESTADO_CIVIL_CHOICES = [
        ('Casado(a)', 'Casado(a)'),
        ('Viúvo(a)', 'Viúvo(a)'),
        ('Solteiro(a)', 'Solteiro(a)'),
        ('União de Facto', 'União de Facto'),
    ]

REGIME_CASAMENTO_CHOICES = [
        ('Comunhão de Bens', 'Comunhão de Bens'),
        ('Separação de Bens', 'Separação de Bens'),
        ('Bens Adquiridos', 'Bens Adquiridos'),
    ]

TIPO_HABITACAO_CHOICES = [
        ('Própria', 'Própria'),
        ('Arrendada', 'Arrendada'),
        ('Outra', 'Outra'),
    ]

AUTOMOVEL_CHOICES = [
        ('Sim', 'Sim'),
        ('Não', 'Não'),
        ('Com Recurso a Crédito', 'Com Recurso a Crédito'),
        ('Sem Recurso a Crédito', 'Sem Recurso a Crédito'),
    ]

RESIDENCIA_CHOICES = [
        ('Residente Cambial', 'Residente Cambial'),
        ('Não Residente Cambial', 'Não Residente Cambial'),
    ]

NIVEL_RISCO_CHOICES = [ # Nível de Risco (1 - 5), onde 1 é baixo e  5 é alto
        ('Baixo', 'Baixo'),
        ('Médio', 'Médio'),
        ('Alto', 'Alto'),
    ]

MOTIVO_ABERTURA_CONTA_CHOICES = [# Motivos para abrir conta corrente.
        ('Localização', 'Localização'),
        ('Referência de Clientes', 'Referência de Clientes'),
        ('Campanha Publicitária', 'Campanha Publicitária'),
        ('Conhecimento no Banco', 'Conhecimento no Banco'),
        ('Ligação Empresa/Cliente', 'Ligação Empresa/Cliente'),
    ]

TIPO_CONTA_CHOICES = [
        ('Individual', 'Individual'),
        ('Solidária', 'Solidária'),
        ('Conjunta', 'Conjunta'),
    ]

EXTRACTO_CHOICES = [
        ('Sim', 'Sim'),
        ('Não', 'Não'),
    ]

Generico_SIM_NAO_CHOICES = [
        ('Sim', 'Sim'),
        ('Não', 'Não'),
    ]

CANAL_RECEPTOR_EXTRACTO_CHOICES = [
        ('E-mail', 'E-mail'),
        ('Endereço', 'Endereço'),
    ]

QUALIDADE_CHOICES = [
        ('Titular', 'Titular'),
        ('Procurador', 'Procurador'),
        ('Representante', 'Representante'),
    ]

VINCULO_CONTRATUAL_CHOICES = [
        ('Contrato por Tempo Indeterminado', 'Contrato por Tempo Indeterminado'),
        ('Contrato por Tempo Determinado', 'Contrato por Tempo Determinado'),
        ('Outro', 'Outro'),
    ]

TIPO_TRABALHADOR_CHOICES = [
        ('Trabalhador por Conta Própria', 'Trabalhador por Conta Própria'),
        ('Trabalhador por Conta de Outrem', 'Trabalhador por Conta de Outrem'),
    ]

class SecaoFacta(models.Model):
    CidadaoNorteAmericano = models.BooleanField()
    CidadaoNorteAmericanoTIN = models.CharField(max_length=100)
    DuplaTriplaNacionalidade = models.BooleanField()
    PassaporteNorteAmericano = models.BooleanField()
    PassaporteNorteAmericanoNumero = models.CharField(max_length=100)
    NascidoTerritorio = models.BooleanField()
    NascidoTerritorioTIN = models.CharField(max_length=100)
    RenusciouCidadaniaEUA = models.BooleanField()
    RenusciouCidadaniaEUATIN = models.CharField(max_length=100)
    ResidentePermanenteEUA = models.CharField(max_length=100)
    OpcaoF = models.BooleanField()
    OpcaoFTIN = models.CharField(max_length=100)
    OpcaoH = models.CharField(max_length=100)
    AssinaturaCliente = models.CharField(max_length=100)
    AssinaturaClienteData = models.DateField()
    CodigoResidencia = models.CharField(max_length=50,choices=RESIDENCIA_CHOICES) # Use um campo apropriado para armazenar uma lista de strings
    NivelRiscoCliente = models.CharField(max_length=30,choices=NIVEL_RISCO_CHOICES,default='Baixo') # Use um campo apropriado para armazenar uma lista de strings
    EstatutoFATCA = models.BooleanField()
    AssinaturaFuncionario = models.CharField(max_length=100)
    DataAssinaturaFuncionario = models.DateField()
    NMecanograficoFuncionario = models.CharField(max_length=100)
    AssinaturaGerencia = models.CharField(max_length=100)
    DataAssinaturaGerencia = models.DateField()
    NMecanograficoGerencia = models.CharField(max_length=100)
    MotivoAberturaConta = models.CharField(max_length=50,choices=MOTIVO_ABERTURA_CONTA_CHOICES,default='Localização') # Use um campo apropriado para armazenar uma lista de strings
    TipoFicha = models.CharField(max_length=30,choices=TIPO_FICHA_CHOICES,default='Inicial') # Use um campo apropriado para armazenar uma lista de strings
    TipoConta = models.CharField(max_length=100,choices=TIPO_CONTA_CHOICES,default='Individual') # Use um campo apropriado para armazenar uma lista de strings
    ContaMistaCondicoes = models.CharField(max_length=100)
    NPesoasNaConta = models.CharField(max_length=100)
    AbonacaoAssinaturas = models.CharField(max_length=100, ) # Use um campo apropriado para armazenar uma lista de strings
    Extrato = models.CharField(max_length=30,choices=EXTRACTO_CHOICES)
    CanalRecepcaoExtrato = models.CharField(max_length=80,choices=CANAL_RECEPTOR_EXTRACTO_CHOICES) # Use um campo apropriado para armazenar uma lista de strings
    PrimeiroTitularSolNet = models.BooleanField()
    PrimeiroTitularSolApp = models.BooleanField()
    PrimeiroTitularTelefone = models.CharField(max_length=100)
    PrimeiroTitularTipoAcesso = models.CharField(max_length=100) # Use um campo apropriado para armazenar uma lista de strings
    PrimeiroTitularNContrato = models.CharField(max_length=100) # Use um campo apropriado para armazenar uma lista de strings
    SegundoTitularSolNet = models.BooleanField()
    SegundoTitularSolApp = models.BooleanField()
    SegundoTitularTelefone = models.CharField(max_length=100)
    SegundoTitularTipoAcesso = models.CharField(max_length=100) # Use um campo apropriado para armazenar uma lista de strings
    SegundoTitularTipoNContrato = models.CharField(max_length=100) # Use um campo apropriado para armazenar uma lista de strings
    PrimeiroTitularTipoCartao = models.CharField(max_length=100) # Use um campo apropriado para armazenar uma lista de strings
    PrimeiroTitularNumeroCartao = models.CharField(max_length=100)
    PrimeiroTitularValorDepositar = models.DecimalField(max_digits=12, decimal_places=3)
    PrimeiroTitularNomeCartao = models.CharField(max_length=100)
    SegundoTitularTipoCartao = models.CharField(max_length=100) # Use um campo apropriado para armazenar uma lista de strings
    SegundoTitularNumeroCartao = models.CharField(max_length=100)
    SegundoTitularValorDepositar = models.DecimalField(max_digits=10, decimal_places=2)
    SegundoTitularNomeCartao = models.CharField(max_length=100)
    AssinaturaPT = models.CharField(max_length=100) # Use um campo apropriado para armazenar uma lista de strings
    AssinaturaST = models.CharField(max_length=100) # Use um campo apropriado para armazenar uma lista de strings
    class Meta:
        abstract = True

TIPO_IDENTIFICACAO_CHOICES = [
    ('BI', 'Bilhete Identidade'),
    ('Passaporte', 'Passaporte'),
    ('Cartão de Residente', 'Cartão de Residente'),
    ('Cartão de Refugiado', 'Cartão de Refugiado'),
]

COMERCIANTE_EMPRESA_CHOICES = [
    ('Em Nome Individual', 'Em Nome Individual'),
    ('Empresario', 'Empresário (com 1 ou mais empregados)'),
    ('Domestico', 'Doméstico(a)'),
    ('Outro', 'Outro'),
]

class CPSingular(Cliente,SecaoFacta):
    TipoFichaCPS = models.CharField(max_length=20,choices=TIPO_FICHA_CHOICES)
    NomeCompleto = models.CharField(max_length=120)
    TituloHonorifico = models.CharField(max_length=10,choices=TITULO_HONORIFICO_CHOICES,default='Sr.')
    DataNascimento = models.DateField()
    Naturalidade = models.CharField(max_length=100)
    PaisNaturalidade = models.CharField(max_length=100)
    Sexo = models.CharField(max_length=10,choices=SEXO_CHOICES)
    Nacionalidade1 = models.CharField(max_length=50)
    Nacionalidade2 = models.CharField(max_length=50)
    TipoIdentificação=models.CharField(max_length=30,choices=TIPO_IDENTIFICACAO_CHOICES)
    NumeroCartaoIdentificacao = models.CharField(max_length=30)
    DataEmissao = models.DateField()
    DataValidade = models.DateField()
    Habilitacoes = models.CharField(max_length=40,choices=HABILITACOES_CHOICES)
    Estadocivil = models.CharField(max_length=30,choices=ESTADO_CIVIL_CHOICES)
    RegimeCasamento = models.CharField(max_length=30,choices=REGIME_CASAMENTO_CHOICES)
    Pai = models.CharField(max_length=100)
    Mae = models.CharField(max_length=100)
    Telefone1 = models.CharField(max_length=15)
    Telefone2 = models.CharField(max_length=15)
    Email_Pessoal = models.EmailField(max_length=80)
    Email_Servico = models.EmailField(max_length=80)
    RuaEstrangeiro = models.CharField(max_length=100) # nao tem campo no html
    BairroEstrangeiro = models.CharField(max_length=100) # nao tem campo no html
    CidadeEstrangeiro = models.CharField(max_length=100) # nao tem campo no html
    PaisEstrangeiro = models.CharField(max_length=100) # nao tem campo no html
    Trabalhador = models.CharField(max_length=40,choices=TIPO_TRABALHADOR_CHOICES) # Use um campo apropriado para armazenar uma lista de inteiros
    DataAdmissaoTrabalho = models.DateField(max_length=40) 
    Comercia_or_Empresario= models.CharField(max_length=30, choices=COMERCIANTE_EMPRESA_CHOICES)
    Profissao = models.CharField(max_length=100)
    ObjectoSocial = models.CharField(max_length=100)
    VinculoContratual = models.CharField(max_length=50,choices=VINCULO_CONTRATUAL_CHOICES) # Use um campo apropriado para armazenar uma lista de inteiros
    EntitdadePatronal = models.CharField(max_length=50)
    EntitdadePatronalBairro = models.CharField(max_length=50)
    EntitdadePatronalMunicipio = models.CharField(max_length=50)
    EntitdadePatronalProvincia = models.CharField(max_length=50)
    EntitdadePatronalPais = models.CharField(max_length=20)
    EntitdadePatronalTelefone1 = models.CharField(max_length=15) 
    EntitdadePatronalTelefone2 = models.CharField(max_length=15)
    BeneficiarioNomeCompleto = models.CharField(max_length=100)
    BeneficiarioMorada = models.CharField(max_length=100)
    BeneficiarioTelefone1 = models.CharField(max_length=15)
    BeneficiarioTelefone2 = models.CharField(max_length=15) # Falta para o Telefone 2
    BeneficiarioCargo = models.CharField(max_length=100)
    BeneficiarioOrganismo = models.CharField(max_length=100) # Falta Campo Html
    BeneficiarioDataNomeacao = models.DateField()
    BeneficiarioDataExoneracao = models.DateField()
    RendimentoLiquidoMensal = models.DecimalField(max_digits=10, decimal_places=2)
    RendimentoOutros = models.DecimalField(max_digits=10, decimal_places=2)
    RendimentoObrigacoesFiscaisEUA =models.CharField(max_length=8,choices=Generico_SIM_NAO_CHOICES)
    Habitacao = models.CharField(max_length=50,choices=TIPO_HABITACAO_CHOICES) # Use um campo apropriado para armazenar uma lista de strings
    EmprestimoHabitacao = models.CharField(max_length=8,choices=Generico_SIM_NAO_CHOICES)
    HabitacaoValorEmprestimo = models.DecimalField(max_digits=10, decimal_places=2)
    HabitacaoPrestacaoMensal = models.DecimalField(max_digits=10, decimal_places=2)
    Automovel = models.CharField(max_length=40,choices=AUTOMOVEL_CHOICES)
    AutomovelValorEmprestimo = models.DecimalField(max_digits=10, decimal_places=2)
    AutomovelPrestacaoMensal = models.DecimalField(max_digits=10, decimal_places=2)



class ParametrizarDocumento(models.Model):
    codigo_doc = models.CharField(max_length=40, primary_key=True,unique=True)
    tipo_documento = models.CharField(max_length=80)
    data_criacao = models.DateField(auto_now_add=True)
    descricao = models.TextField()
    class Meta:
        db_table = 'BSOL_ParametrizacaoDocumental'

    @staticmethod
    def generate_id():
        last_codigo_doc = ParametrizarDocumento.objects.last()
        if last_codigo_doc:
            last_id = int(last_codigo_doc.codigo_doc.split("_")[-1])
            new_id = last_id + 1
        else:
            new_id = 1
        return f"BSOL_{new_id:05}"

    def save(self, *args, **kwargs):
        if not self.codigo_doc:
            self.codigo_doc = self.generate_id()
        while ParametrizarDocumento.objects.filter(codigo_doc=self.codigo_doc).exists():
            self.codigo_doc = self.generate_id()
        super(ParametrizarDocumento, self).save(*args, **kwargs)

# ================================================================ CRIACAO DE DOCUMENTO =================================================

class CriarDocumento(models.Model):
    STATUS_CHOICES = [
        ('Pendente', 'Pendente'),
        ('Aprovado', 'Aprovado'),
        ('Rejeitado', 'Rejeitado'),
        ('Em Andamento', 'Em Andamento'),
        ('Finalizado', 'Finalizado'),
    ]

    id_documento = models.CharField(max_length=40, primary_key=True, unique=True)
    data_criacao = models.DateTimeField(auto_now_add=True)
    conteudo_doc = models.TextField()
    tipo_documento = models.CharField(max_length=100)
    descricao = models.CharField(max_length=255)
    parecer = models.TextField(null=True, blank=True)
    id_criador = models.CharField(max_length=80)
    status_doc = models.CharField(max_length=30, choices=STATUS_CHOICES, default='Em Andamento')

    intervenientes = models.ManyToManyField('Interveniente', blank=True)
    anexos = models.ManyToManyField('Anexo', blank=True)

    class Meta:
        db_table = 'BSOL_CriarDocumento'

    @staticmethod
    def generate_id():
        last_id_documento = CriarDocumento.objects.last()
        if last_id_documento:
            last_id = int(last_id_documento.id_documento.split("_")[-1])
            new_id = last_id + 1
        else:
            new_id = 1
        return f"BSOL_{new_id:015}"

    def save(self, *args, **kwargs):
        if not self.id_documento:
            self.id_documento = self.generate_id()
        while CriarDocumento.objects.filter(id_documento=self.id_documento).exists():
            self.id_documento = self.generate_id()
        super(CriarDocumento, self).save(*args, **kwargs)

    
    def create_notifications(self):
        for interveniente in self.intervenientes.all():
            # Chama a função para registrar a notificação para cada interveniente
            registrar_notificacao(
                receptor_id=interveniente.id_interveniente,  # ID do usuário receptor
                id_documento=self.id_documento,
                id_quem_mencionou=self.id_criador,
                tipo_notificacao='MENCIONADO'  # Tipo de notificação
            )

# ================================================== SECCAO COMUN SERVICOS ADMINISTRATIVOS ===========================
class Interveniente(models.Model):
    id_interveniente = models.CharField(max_length=80)
    data_intervido = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'BSOL_IntervenienteDocumental'

class Anexo(models.Model):
    id_anexado = models.CharField(max_length=255)
    data_anexado = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "BSOL_AnexoDocumental"

# ====================================================================

# ================================================================= FIM =================================================================

# ============================================= CARREGAR DOCUMENTO INTERNO =====================================
class ArquivoCarregarDocumentoInterno(models.Model):
    ID_arquivo = models.CharField(max_length=80,primary_key=True)
    data_carregar = models.DateField()
    descricao_arquivo = models.CharField(max_length=255)
    tipo_Carregar_Interno = models.CharField(max_length=50)
    local_Carregar_Interno = models.CharField(max_length=100)
    arquivo = models.CharField(max_length=100)

#======================================================== END =================================================== 



class BibliotecaDocumentosAntigo(models.Model):
    ID_Documento = models.AutoField(primary_key=True)
    DataDoc = models.DateField()
    TipoDoc = models.CharField(max_length=50)
    DescricaoDoc = models.TextField(blank=True, null=True)
    arquivo = models.CharField(max_length=100)
    statusDoc = models.CharField(max_length=50, default="Fechado")
    departamentoDoc = models.CharField(max_length=50)

    class Meta:
        db_table = 'BibliotecaDocumentosAntigo'

    def __str__(self):
        return f"Documento {self.ID_Documento}: {self.TipoDoc}"
    

class SolicitacaoCSI(models.Model):
    ESTADO_CHOICES = [
    ('Pendente', 'Pendente'),
    ('em_analise', 'Em Análise'),
    ('aprovado', 'Aprovado'),
    ('rejeitado', 'Rejeitado'),
    ('processando', 'Processando'),
    ('cancelado', 'Cancelado'),
    ('pagamento_parcial', 'Pagamento Parcial'),
    ('aguardando_confirmacao', 'Aguardando Confirmação'),
    ('aguardando_aprovacao', 'Aguardando Aprovação'),
    ('finalizado', 'Finalizado'),
    ]

    NumSolicitacao=models.CharField(max_length=100,primary_key=True)
    assuntos = models.JSONField()
    valores = models.JSONField()
    designacao = models.CharField(max_length=255)
    empresa = models.CharField(max_length=255)
    estado = models.CharField(max_length=50, choices=ESTADO_CHOICES, default='Pendente')
    direcao=models.CharField(max_length=90)
    total_Solicitado=models.CharField(max_length=200)
    dataSolicitacao=models.DateTimeField(auto_now_add=True) 
    factura = models.FileField(upload_to='facturas/')

    class Meta:
        # Defina o nome da tabela personalizado
        db_table = 'BSOL_SolicitacaoCSI'

# ==================================================== STORGAE ==================================================

class Processamento(models.Model):
    ultima_execucao = models.DateTimeField()

class ArquivoPDF(models.Model):
    id_arquivo = models.CharField(max_length=40, primary_key=True, unique=True)
    nome = models.CharField(max_length=255)
    caminho = models.URLField(unique=True)
    data_criacao = models.DateField()
    atualizado_em = models.DateTimeField(auto_now=True)
    
    class Meta:
        # Defina o nome da tabela personalizado
        db_table = 'BSOL_ArquivoDigital'
    
    @staticmethod
    def generate_id():
        last_id_arquivo = ArquivoPDF.objects.last()
        if last_id_arquivo:
            last_id = int(last_id_arquivo.id_arquivo.split("_")[-1])
            new_id = last_id + 1
        else:
            new_id = 1
        return f"BSOL_{new_id:015}"

    def save(self, *args, **kwargs):
        if not self.id_arquivo:
            self.id_arquivo = self.generate_id()
        while ArquivoPDF.objects.filter(id_arquivo=self.id_arquivo).exists():
            self.id_arquivo = self.generate_id()
        super(ArquivoPDF, self).save(*args, **kwargs)

    def save(self, *args, **kwargs):
        if not self.id_arquivo:
            self.id_arquivo = self.generate_id()
        while ArquivoPDF.objects.filter(id_arquivo=self.id_arquivo).exists():
            self.id_arquivo = self.generate_id()
        super(ArquivoPDF, self).save(*args, **kwargs)
        