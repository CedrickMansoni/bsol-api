from django.db import models
from django.utils import timezone
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils.translation import gettext as _  # Importar gettext




class Direccao(models.Model):
    ID_Direccao = models.CharField(max_length=100, primary_key=True, unique=True)
    nome = models.CharField(max_length=100, unique=True)
    class Meta:
        db_table = 'BSOL_Direccao'
    def __str__(self):
        return self.nome
    @staticmethod
    def generate_id():
        last = Direccao.objects.last()
        if last:
            last_id = int(last.ID_Direccao.split("_")[-1])
            new_id = last_id + 1
        else:
            new_id = 1
        return f"BSOL_{new_id:015}"
    def save(self, *args, **kwargs):
        if not self.ID_Direccao:
            self.ID_Direccao = self.generate_id()
        while Direccao.objects.filter(ID_Direccao=self.ID_Direccao).exists():
            self.ID_Direccao = self.generate_id()
        super().save(*args, **kwargs)
        

class Departamento(models.Model):
    ID_Departamento = models.CharField(max_length=100, primary_key=True, unique=True)
    nome = models.CharField(max_length=100, unique=True)
    direccao = models.ForeignKey('Direccao', on_delete=models.CASCADE, related_name='departamentos') 

    class Meta:
        db_table = 'BSOL_Departamento'
    def __str__(self):
        return self.nome
    @staticmethod
    def generate_id():
        last = Departamento.objects.last()
        if last:
            last_id = int(last.ID_Departamento.split("_")[-1])
            new_id = last_id + 1
        else:
            new_id = 1
        return f"BSOL_{new_id:015}"
    def save(self, *args, **kwargs):
        if not self.ID_Departamento:
            self.ID_Departamento = self.generate_id()
        while Departamento.objects.filter(ID_Departamento=self.ID_Departamento).exists():
            self.ID_Departamento = self.generate_id()
        super().save(*args, **kwargs)

class Funcao(models.Model):
    """
    Representa uma função/cargo dentro do banco, permitindo cadastro dinâmico e escalável.
    """
    ID_Funcao = models.CharField(max_length=100, primary_key=True, unique=True)
    nome = models.CharField(max_length=100, unique=True)
    descricao = models.TextField(blank=True, null=True, help_text="Descrição detalhada da função/cargo.")
    nivel_hierarquico = models.PositiveIntegerField(blank=True, null=True, help_text="Nível hierárquico para ordenação (menor = mais alto).")
    ativa = models.BooleanField(default=True, help_text="Indica se a função está ativa no banco de dados.")

    class Meta:
        db_table = 'BSOL_Funcao'

    def __str__(self):
        return self.nome

    @staticmethod
    def generate_id():
        last = Funcao.objects.last()
        if last:
            last_id = int(last.ID_Funcao.split("_")[-1])
            new_id = last_id + 1
        else:
            new_id = 1
        return f"BSOL_{new_id:015}"

    def save(self, *args, **kwargs):
        if not self.ID_Funcao:
            self.ID_Funcao = self.generate_id()
        while Funcao.objects.filter(ID_Funcao=self.ID_Funcao).exists():
            self.ID_Funcao = self.generate_id()
        super().save(*args, **kwargs)

    departamento = models.ForeignKey(Departamento, on_delete=models.CASCADE, related_name='funcoes')

    class Meta:
        db_table = 'BSOL_Funcao'
    def __str__(self):
        return self.nome
    @staticmethod
    def generate_id():
        last = Funcao.objects.last()
        if last:
            last_id = int(last.ID_Funcao.split("_")[-1])
            new_id = last_id + 1
        else:
            new_id = 1
        return f"BSOL_{new_id:015}"
    def save(self, *args, **kwargs):
        if not self.ID_Funcao:
            self.ID_Funcao = self.generate_id()
        while Funcao.objects.filter(ID_Funcao=self.ID_Funcao).exists():
            self.ID_Funcao = self.generate_id()
        super().save(*args, **kwargs)

# Definição de escolhas
DOCUMENTO_IDENTIFICACAO_CHOICES = [
    ('BI', 'Bilhete de Identidade'),
    ('NIF', 'Número de Identificação Fiscal'),
    ('Passaporte', 'Passaporte'),
]

GENERO_CHOICES = [
    ('Masculino', 'Masculino'),
    ('Feminino', 'Feminino'),
]


class UserManager(BaseUserManager):
    def create_user(self, telefone, password=None, **extra_fields):
        if not telefone:
            raise ValueError("Usuários devem ter um número de telefone")
        
        user = self.model(telefone=telefone, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, telefone, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superusuários devem ter is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superusuários devem ter is_superuser=True.')
        
        # Criar um registro de permissões para o superusuário
        UserPermissionBSOL.objects.create(
            ID_Funcionario=telefone,  # Aqui, você usa o campo 'telefone' como ID_Funcionario
            is_OrgaoExterno=True,
            is_Documental=True,
            is_Balcão=True,
            is_Direções=True,
            is_Patrimonio=True,
            is_Estatisticas=True,
            is_Reuniões=True,
            is_Logistica=True,
            is_Tickets=True,
            is_Recuperacao_de_Credito=True,
            is_Entradas_Logis=True,
            is_Manutencao=True,
            is_Planejamento_Financeiro_Orcamento=True,
            is_Criados_por_mim=True,
            is_Geral=True,
            is_Arquivados=True,
            is_Criar_Documentos=True,
            is_Carregar_Documentos=True,
            is_Carregar_Documentos_Externos=True,
            is_Parametrizar_Documentos=True,
            is_Servicos_Administrativos=True,
            is_GestDoc=True,
            is_Auditoria_e_Relatorios=True,
            is_SuperAdmin=True,
          
        )

        return self.create_user(telefone, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    telefone = models.CharField(max_length=20, unique=True)
    username = models.CharField(max_length=40, unique=True, blank=True, null=True)
    email = models.EmailField(blank=True)
    date_joined = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = 'telefone'
    REQUIRED_FIELDS = ['email', 'username']

    def __str__(self):
        return self.telefone

    def has_perm(self, perm, obj=None):
        return self.is_superuser

    def has_module_perms(self, app_label):
        return self.is_superuser

    class Meta:
        db_table = 'BSOL_User'



class Funcionario(User):
    ID_Funcionario = models.CharField(max_length=100, primary_key=True, unique=True)
    # nome_completo removido
    documento_identificacao = models.CharField(max_length=30, choices=DOCUMENTO_IDENTIFICACAO_CHOICES)
    num_documento = models.CharField(max_length=80)
    data_nascimento = models.DateField()
    genero = models.CharField(max_length=30, choices=GENERO_CHOICES)
    telefone1 = models.CharField(max_length=15)
    funcao = models.ForeignKey(Funcao, on_delete=models.SET_NULL, null=True, blank=True)
    direccao = models.ForeignKey(Direccao, on_delete=models.SET_NULL, null=True, blank=True)
    departamento = models.ForeignKey(Departamento, on_delete=models.SET_NULL, null=True, blank=True)
    foto = models.ImageField(upload_to='fotos_funcionarios/', blank=True, null=True)
    class Meta:
        db_table = 'BSOL_Funcionario'
    
    @staticmethod
    def generate_id():
        last_funcionario = Funcionario.objects.last()
        if last_funcionario:
            last_id = int(last_funcionario.ID_Funcionario.split("_")[-1])
            new_id = last_id + 1
        else:
            new_id = 1
        return f"BSOL_{new_id:015}"

    def save(self, *args, **kwargs):
        if not self.ID_Funcionario:
            self.ID_Funcionario = self.generate_id()
        while Funcionario.objects.filter(ID_Funcionario=self.ID_Funcionario).exists():
            self.ID_Funcionario = self.generate_id()
        
        # Verifica se o funcionário é novo antes de criar o registro de permissões
        is_new = not Funcionario.objects.filter(ID_Funcionario=self.ID_Funcionario).exists()
        
        super(Funcionario, self).save(*args, **kwargs)

        if is_new:
            UserPermissionBSOL.objects.create(
                ID_Funcionario=self.ID_Funcionario,
                is_OrgaoExterno=False,
                is_Documental=False,
                is_Balcão=False,
                is_Direções=False,
                is_Patrimonio=False,
                is_Estatisticas=False,
                is_Reuniões=False,
                is_Logistica=False,
                is_Tickets=False,
                is_Recuperacao_de_Credito=False,
                is_Entradas_Logis=False,
                is_Manutencao=False,
                is_Planejamento_Financeiro_Orcamento=False,
                is_Criados_por_mim=False,
                is_Geral=False,
                is_Arquivados=False,
                is_Criar_Documentos=False,
                is_Carregar_Documentos=False,
                is_Carregar_Documentos_Externos=False,
                is_Parametrizar_Documentos=False,
                is_Servicos_Administrativos=False,
                is_GestDoc=False,
                is_Auditoria_e_Relatorios=False,
                is_SuperAdmin=False,
               
            )

class UserPermissionBSOL(models.Model):
    ID_Funcionario = models.CharField(max_length=100, primary_key=True, unique=True)
    is_OrgaoExterno = models.BooleanField(default=False, blank=True)
    is_Documental = models.BooleanField(default=False, blank=True)
    is_Balcão = models.BooleanField(default=False, blank=True)
    is_Direções = models.BooleanField(default=False, blank=True)
    is_Patrimonio = models.BooleanField(default=False, blank=True)
    is_Estatisticas = models.BooleanField(default=False, blank=True)
    is_Reuniões = models.BooleanField(default=False, blank=True)
    is_Logistica = models.BooleanField(default=False, blank=True)
    is_Tickets = models.BooleanField(default=False, blank=True)
    is_Recuperacao_de_Credito = models.BooleanField(default=False, blank=True)
    is_Entradas_Logis = models.BooleanField(default=False, blank=True)
    is_Manutencao = models.BooleanField(default=False, blank=True)
    is_Planejamento_Financeiro_Orcamento = models.BooleanField(default=False, blank=True)
    is_Criados_por_mim = models.BooleanField(default=False, blank=True)
    is_Geral = models.BooleanField(default=False, blank=True)
    is_Arquivados = models.BooleanField(default=False, blank=True)
    is_Criar_Documentos = models.BooleanField(default=False, blank=True)
    is_Carregar_Documentos = models.BooleanField(default=False, blank=True)
    is_Carregar_Documentos_Externos = models.BooleanField(default=False, blank=True)
    is_Parametrizar_Documentos = models.BooleanField(default=False, blank=True)
    is_Servicos_Administrativos = models.BooleanField(default=False, blank=True)
    is_GestDoc = models.BooleanField(default=False, blank=True)
    is_Auditoria_e_Relatorios = models.BooleanField(default=False, blank=True)
    is_SuperAdmin = models.BooleanField(default=False, blank=True)
    is_Recuperação_Credito = models.BooleanField(default=False, blank=True)
    class Meta:
        db_table = 'BSOL_UserPermission'

class ActividadesLog(models.Model):
    criador_actividade_id = models.CharField(max_length=90)  # ID do usuário que realizou a atividade
    tipo_actividade = models.CharField(max_length=100)  # Tipo de atividade realizada (ex: CRIAR_DOCUMENTO)
    titulo_actividade = models.TextField()  # Descrição da atividade
    actividade_criada_id = models.CharField(max_length=90)  # ID da entidade criada ou modificada pela atividade
    data_actividade = models.DateTimeField(auto_now_add=True)  # Data da atividade, adicionada automaticamente

    class Meta:
        db_table = 'BSOL_Logs_Actividades'

class Notificacao(models.Model):
    Receptor_id = models.CharField(max_length=100)
    Id_Documento_mencionado = models.CharField(max_length=100)
    Id_Quem_mencionou = models.CharField(max_length=100)
    tipo_notificacao = models.CharField(max_length=200)
    is_read = models.BooleanField(default=False)  # Para verificar se foi visualizada
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(blank=True,null=True)

    class Meta:
        db_table = 'BSOL_Notificacao'


