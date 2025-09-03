import os
from datetime import datetime
from bs4 import BeautifulSoup
import requests
from urllib.parse import urljoin
import aiohttp

async def buscar_arquivos_pdf(url, limite=50):
    """
    Busca arquivos PDF em um diretório e suas subpastas especificadas por uma URL.

    Args:
        url (str): URL da página a ser analisada.
        limite (int): Número máximo de arquivos a serem retornados.

    Returns:
        list: Lista de dicionários contendo detalhes dos arquivos encontrados.
    """
    arquivos = []
    id_counter = 1  # Contador para o ID personalizado

    async def buscar_em_subpastas(session, url):
        nonlocal id_counter
        try:
            async with session.get(url) as resposta:
                resposta.raise_for_status()  # Lança um erro se a requisição falhar
                soup = BeautifulSoup(await resposta.text(), 'html.parser')

                # Encontrar todos os links para arquivos na página
                for link in soup.find_all('a'):
                    if len(arquivos) >= limite:  # Verifica se atingiu o limite
                        return
                    
                    href = link.get('href')
                    caminho_completo = urljoin(url, href)  # Montar a URL completa

                    # Verificar se o link é um arquivo TIFF
                    if href and href.endswith('.tiff'):
                        nome_arquivo = href.split('/')[-1]  # Extrair o nome do arquivo

                        # Fazer uma requisição HEAD para obter os cabeçalhos do arquivo
                        try:
                            async with session.head(caminho_completo) as resposta_pdf:
                                data_criacao = resposta_pdf.headers.get('Last-Modified')

                                # Usar data atual se 'Last-Modified' não estiver disponível
                                if data_criacao is None:
                                    data_criacao = datetime.now().strftime('%d/%m/%Y')
                                else:
                                    # Formatar 'Last-Modified' no formato desejado
                                    data_criacao = datetime.strptime(data_criacao, '%a, %d %b %Y %H:%M:%S %Z').strftime('%d/%m/%Y')

                        except requests.exceptions.RequestException as e:
                            print(f"Ocorreu um erro ao acessar o arquivo: {caminho_completo}. Erro: {e}")
                            data_criacao = datetime.now().strftime('%d/%m/%Y')

                        # Adicionar os detalhes do arquivo à lista
                        arquivos.append({
                            'id_counter': id_counter,
                            'nome': nome_arquivo,
                            'caminho': caminho_completo,
                            'data_criacao': data_criacao,
                        })

                        id_counter += 1  # Incrementar o contador de IDs

                    # Se o link é um diretório, chamar a função recursivamente
                    elif href and not href.endswith('.tiff'):
                        await buscar_em_subpastas(session, caminho_completo)

        except Exception as e:
            print(f"Ocorreu um erro ao acessar a URL: {url}. Erro: {e}")

    async with aiohttp.ClientSession() as session:
        await buscar_em_subpastas(session, url)  # Iniciar a busca assíncrona
from .models import *

def buscar_arquivos_pdf(url):
    arquivos = []
    id_counter = 1  # Contador para o ID personalizado

    # Fazer uma requisição para obter o conteúdo da página
    try:
        resposta = requests.get(url)
        resposta.raise_for_status()  # Lança um erro se a requisição falhar

        # Usar BeautifulSoup para analisar o HTML
        soup = BeautifulSoup(resposta.text, 'html.parser')
        
        # Encontrar todos os links para arquivos PDF na página
        for link in soup.find_all('a'):
            href = link.get('href')
            if href and href.endswith('.pdf'):
                nome_arquivo = href.split('/')[-1]  # Extrair o nome do arquivo
                caminho = os.path.join(url, href)  # Caminho acessível do arquivo
                
                                # Fazer uma requisição HEAD para obter os cabeçalhos do PDF
                try:
                    resposta_pdf = requests.head(caminho)
                    data_criacao = resposta_pdf.headers.get('Last-Modified')
                    
                    # Usar data atual se 'Last-Modified' não estiver disponível
                    if data_criacao is None:
                        data_criacao = datetime.now().strftime('%d/%m/%Y')
                    else:
                        # Formatar 'Last-Modified' no formato desejado
                        data_criacao = datetime.strptime(data_criacao, '%a, %d %b %Y %H:%M:%S %Z').strftime('%d/%m/%Y')
                        
                except requests.exceptions.RequestException:
                    # Define a data atual em caso de erro na requisição
                    data_criacao = datetime.now().strftime('%d/%m/%Y')

                # Adicionar os detalhes do arquivo à lista
                arquivos.append({
                    'id_counter': id_counter,
                    'nome': nome_arquivo,
                    'caminho': caminho,
                    'data_criacao': data_criacao,  # Não temos informações sobre a data
                })
                
                id_counter += 1  # Incrementar o contador de IDs

    except requests.exceptions.RequestException as e:
        print(f"Ocorreu um erro ao acessar a URL: {e}")

# >>>>>>> 9600b13fe684b7ed428f506c19ceb9a6ad480170
    return arquivos

def verificar_correspondencia(palavra_chave, nome_arquivo):
        # Garantir que palavra_chave e nome_arquivo são strings válidas
    if not isinstance(palavra_chave, str) or not isinstance(nome_arquivo, str):
        return False  # Se um deles não for string, retornamos False

    palavra_chave = palavra_chave.lower().strip()
    nome_arquivo = nome_arquivo.lower().strip()

    # Remove a extensão .pdf do nome do arquivo
    nome_arquivo_sem_extensao = os.path.splitext(nome_arquivo)[0]

    print(palavra_chave)
    print(nome_arquivo_sem_extensao)

    # Verificação exata: a palavra-chave é igual ao nome do arquivo
    if palavra_chave == nome_arquivo_sem_extensao:
        return True
    
    # Verificação de substring completa: a palavra-chave está contida no nome do arquivo
    if palavra_chave in nome_arquivo_sem_extensao:
        return True

    # Verificação de correspondência parcial com pelo menos 6 caracteres consecutivo
    for i in range(len(palavra_chave) - 5):  # -5 para garantir que sempre haja 6 caracteres
        trecho = palavra_chave[i:i + 6]
        if trecho in nome_arquivo_sem_extensao:
            return True
    
    # Se nenhuma correspondência foi encontrada
    return False

def converter_data(data_str):
    # Tenta analisar a string da data no formato "Tue, 15 Oct 2024 14:17:41 GMT"
    try:
        # Analisando a data no formato adequado
        data_obj = datetime.strptime(data_str, "%a, %d %b %Y %H:%M:%S %Z")
        # Formata a data no formato "15/10/2024"
        data_formatada = data_obj.strftime("%d/%m/%Y")
        return data_formatada
    except ValueError as e:
        print(f"Erro ao converter a data: {e}")
        return None

def buscar_arquivos_pdf_Pesquisa(url, palavra_chave):
    arquivos = []
    id_counter = 1  # Contador para o ID personaliz

    try:
        resposta = requests.get(url)
        resposta.raise_for_status()

        # Usar BeautifulSoup para analisar o HTML
        soup = BeautifulSoup(resposta.text, 'html.parser')
        
        # Encontrar todos os links para arquivos PDF na página
        for link in soup.find_all('a'):
            href = link.get('href')
            if href and href.endswith('.pdf'):
                nome_arquivo = href.split('/')[-1]
                caminho = os.path.join(url, href)

                # Fazer uma requisição HEAD para obter a data de criação
                try:
                    resposta_pdf = requests.head(caminho)
                    data_criacao = resposta_pdf.headers.get('Last-Modified')

                    # Converter a data 'Last-Modified' para o formato desejado
                    if data_criacao:
                        data_criacao = converter_data(data_criacao)
                    else:
                        # Se não houver 'Last-Modified', usar a data atual
                        data_criacao = datetime.now().strftime('%d/%m/%Y')
                    
                except requests.exceptions.RequestException:
                    # Define a data atual em caso de erro na requisição
                    data_criacao = datetime.now().strftime('%d/%m/%Y')

                # Verificar se a palavra-chave está no nome do arquivo, data_criacao ou caminho 
                
                # Exemplo de uso dentro da função de busca
                if verificar_correspondencia(palavra_chave, nome_arquivo):
                    arquivos.append({
                        'id_counter': id_counter,
                        'nome': nome_arquivo,
                        'caminho': caminho,
                        'data_criacao': data_criacao,
                        'atualizado_em': data_criacao,
                    })
                    id_counter += 1  # Incrementa o contador de IDs


    except requests.exceptions.RequestException as e:
        print(f"Ocorreu um erro ao acessar a URL: {e}")

    return arquivos

# Função para buscar arquivos PDF dentro de um intervalo de datas
def buscar_arquivos_pdf_FiltroPorData(diretorio, data_inicio=None, data_fim=None):
    arquivos_pdf = []
    id_counter = 1

     # Converta as strings de data para objetos datetime, se fornecidas
    if data_inicio:
        data_inicio = datetime.strptime(data_inicio, '%d/%m/%Y')
    if data_fim:
        data_fim = datetime.strptime(data_fim, '%d/%m/%Y')

    for root, dirs, files in os.walk(diretorio):
        for file in files:
            if file.lower().endswith('.pdf'):
                caminho_arquivo = os.path.join(root, file)
                # Obter a data de modificação do arquivo como objeto datetime
                data_modificacao = datetime.fromtimestamp(os.path.getmtime(caminho_arquivo))

                # Verificar se o arquivo está dentro do intervalo de datas
                if (not data_inicio or data_modificacao >= data_inicio) and (not data_fim or data_modificacao <= data_fim):

                    # Transforme o caminho em uma URL acessível
                    caminho_relativo = os.path.relpath(caminho_arquivo, diretorio)
                    url_acessivel = f"/arquivos/{caminho_relativo}"

                    arquivos_pdf.append({
                        'id_counter': id_counter,
                        'nome': file,
                        'caminho': url_acessivel,
                        'data_modificacao': data_modificacao
                    })
                    id_counter += 1

    return arquivos_pdf


# ============================================================ NOVA VERSAO =======================================
def verificar_correspondencia(palavra_chave, nome_arquivo):
    # Garantir que palavra_chave e nome_arquivo são strings válidas
    if not isinstance(palavra_chave, str) or not isinstance(nome_arquivo, str):
        return False  # Se um deles não for string, retornamos False

    palavra_chave = palavra_chave.lower().strip()
    nome_arquivo = nome_arquivo.lower().strip()

    # Remove a extensão .pdf do nome do arquivo
    # nome_arquivo_sem_extensao = os.path.splitext(nome_arquivo)[0]

    # Verificação exata: a palavra-chave é igual ao nome do arquivo
    if palavra_chave == nome_arquivo:
        return True
    
    # Verificação de substring completa: a palavra-chave está contida no nome do arquivo
    if palavra_chave in nome_arquivo:
        return True

    # Verificação de correspondência parcial com pelo menos 6 caracteres consecutivos
    for i in range(len(palavra_chave) - 5):  # -5 para garantir que sempre haja 6 caracteres
        trecho = palavra_chave[i:i + 6]
        if trecho in nome_arquivo:
            return True
    
    # Se nenhuma correspondência foi encontrada
    return False

def buscar_arquivos_pdf_Pesquisa(palavra_chave):
    arquivos = []
    # Recupera todos os arquivos PDF da base de dados
    arquivos_db = ArquivoPDF.objects.all()

    for arquivo in arquivos_db:
        nome_arquivo = arquivo.nome
        # Verificar se a palavra-chave está no nome do arquivo
        if verificar_correspondencia(palavra_chave, nome_arquivo):
            arquivos.append({
                'id_arquivo': arquivo.id_arquivo,
                'nome': nome_arquivo,
                'caminho': arquivo.caminho,
                'data_criacao': arquivo.data_criacao,
                'atualizado_em': arquivo.atualizado_em,
            })
           
    return arquivos