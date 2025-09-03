from django.core.management.base import BaseCommand
from django.utils import timezone
from django.conf import settings
from documental.models import ArquivoPDF, Processamento
import os

class Command(BaseCommand):
    help = 'Carregar arquivos novos do HD para o banco de dados'

    def handle(self, *args, **kwargs):
        # Obter a última data de execução
        try:
            ultimo_processamento = Processamento.objects.latest('ultima_execucao')
            ultima_data = ultimo_processamento.ultima_execucao
        except Processamento.DoesNotExist:
            ultima_data = None
        
        file_directory = settings.STORAGE_ROOT
        
        # Função recursiva para listar todos os arquivos em subpastas
        for root, dirs, files in os.walk(file_directory):
            for file_name in files:
                file_path = os.path.join(root, file_name)
                
                 # Obter o caminho relativo em relação ao STORAGE_ROOT
                relative_path = os.path.relpath(file_path, file_directory)


                # Verifica se o arquivo é uma imagem ou PDF
                if file_name.lower().endswith(('.tif', '.pdf', '.jpg', '.jpeg', '.png', '.gif', '.bmp')):
                    tipo = file_name.lower().split('.')[-1]  # Captura a extensão do arquivo

                elif file_name.lower().endswith('.pdf'):
                    tipo = '.pdf'
                else:
                    continue  # Ignora arquivos que não são imagens ou PDFs
                
                # Obter o timestamp de criação do arquivo
                file_creation_time = os.path.getctime(file_path)

                if ultima_data:
                    file_creation_date = timezone.make_aware(timezone.datetime.fromtimestamp(file_creation_time)).strftime("%Y-%m-%d")
                    if file_creation_date <= ultima_data.strftime("%Y-%m-%d"):
                        continue  # Pula arquivos antigos
                else:
                    file_creation_date = timezone.make_aware(timezone.datetime.fromtimestamp(file_creation_time)).strftime("%Y-%m-%d")

                # Verifica se o arquivo já está no banco de dados
                if not ArquivoPDF.objects.filter(caminho=relative_path).exists():
                    # Extrair a designação e o tipo de documento
                    tipo_documento = self.processar_nome_arquivo(file_name)
                    
                    # Cria uma nova instância do modelo ArquivoPDF
                    arquivo_pdf = ArquivoPDF(
                        nome=file_name,
                        caminho=relative_path,
                        tipoDoc=tipo_documento,
                        tipoFile=tipo,
                        data_criacao=file_creation_date  # Armazenando como datetime
                    )

                    # Salva o arquivo no banco de dados
                    arquivo_pdf.save()
                    self.stdout.write(self.style.SUCCESS(f'Arquivo {file_name} carregado com sucesso!'))
                else:
                    self.stdout.write(self.style.WARNING(f'Arquivo {file_name} já existe no banco de dados.'))

        # Atualiza a data do último processamento
        Processamento.objects.create(ultima_execucao=timezone.now())
        self.stdout.write(self.style.SUCCESS('Processo concluído!'))
    
    def processar_nome_arquivo(self, nome_arquivo):
        """Extrai a designação e o tipo de documento do nome do arquivo e converte para maiúsculas."""
        # Remove a extensão do arquivo
        nome_sem_extensao = nome_arquivo.rsplit('.', 1)[0]
        
        # Verifica se o nome contém 'digitalizacao' e 'cx'
        if 'digitalizacao' in nome_sem_extensao and 'cx' in nome_sem_extensao:
            # Parte antes do 'cx' e depois de 'digitalizacao'
            parte_inicial = nome_sem_extensao.split('digitalizacao_')[1]
            tipo_documento = parte_inicial.split('_cx')[0]  # Pega o que está entre 'digitalizacao_' e '_cx'
            
            # Converte para maiúsculas e substitui os underscores por espaços
            tipo_documento_maiusculo = tipo_documento.replace('_', ' ').upper()
            
            # A designação é o nome completo do arquivo sem a extensão
            designacao = nome_sem_extensao

            return tipo_documento_maiusculo
        else:
            return 'MODELO DIGITALIZADO'





