from django.shortcuts import render, reverse
from django.contrib.auth.decorators import login_required
from .models import ChatBot2
from django.http import HttpResponseRedirect, JsonResponse
import google.generativeai as genai

from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status
import logging

import re


# import enchant

# Inicializar o corretor ortográfico para português do Brasil
# spell_checker = enchant.Dict("pt_BR")

# spell = SpellChecker(language='pt')

# Configuração da API key (coloque isso em um local mais adequado, como um arquivo settings)
genai.configure(api_key="AIzaSyBq9CqoF6NHpm-YGC2gTcg1YHwtl2yPcF4")

logger = logging.getLogger(__name__)

# Inicializa o corretor ortográfico com o dicionário de português


# Lista de palavras-chave relacionadas a finanças
PALAVRAS_FINANCEIRAS = [
    "crédito", "bancário", "empréstimo", "financiamento", "juros", "capital", "taxa",
    "investimento", "conta bancária", "saldo", "transferência", "economia", "rendimentos",
    "ações", "fundos", "despesas", "receitas", "lucro", "dívida", "pagamento", "finanças",
    "poupança", "cartão de crédito", "débito", "imposto", "mercado financeiro", "dividendos",
    "orçamento", "rendimento", "aplicação", "mercado de capitais", "tesouro"
]

# Função para corrigir a ortografia da pergunta
def corrigir_ortografia(pergunta):
    palavras = pergunta.split()
    palavras_corrigidas = []
    
    for palavra in palavras:
        if not h.spell(palavra):  # Se a palavra estiver incorreta
            sugestoes = h.suggest(palavra)  # Obter sugestões
            if sugestoes:
                palavra_corrigida = sugestoes[0]  # Escolhe a primeira sugestão
                palavras_corrigidas.append(palavra_corrigida)
            else:
                palavras_corrigidas.append(palavra)  # Se não houver sugestão, mantém a palavra original
        else:
            palavras_corrigidas.append(palavra)  # Se estiver correta, mantém a palavra original
    
    return ' '.join(palavras_corrigidas)

# Função para verificar se a pergunta corrigida está relacionada a finanças
def is_financial_question(pergunta):
    # Corrigir a ortografia da pergunta
    pergunta_corrigida = corrigir_ortografia(pergunta)
    print(f"Pergunta corrigida: {pergunta_corrigida}")  # Exibe a pergunta corrigida

    # Verificar se a pergunta corrigida está relacionada a finanças
    pergunta_corrigida_lower = pergunta_corrigida.lower().strip()
    for palavra in PALAVRAS_FINANCEIRAS:
        if re.search(rf'\b{palavra}\b', pergunta_corrigida_lower):
            return True
    return False


def resumir_resposta(text, limite=150):
    """
    Função para resumir a resposta para um número máximo de caracteres.
    """
    if len(text) > limite:
        return text[:limite].rsplit(' ', 1)[0] + '...'
    return text

@api_view(['GET'])
def responder_bot(request):
    try:
        if request.method == "GET":
            text = request.query_params.get("pergunta")
        if text:  # Verificar se o parâmetro "pergunta" está presente
            if is_financial_question(text):
                try:
                    pergunta_comando = f"{text}. resposta curta em 30 palavras."
                    model = genai.GenerativeModel("gemini-pro")
                    chat = model.start_chat()
                    response = chat.send_message(pergunta_comando)

                    # Resumir a resposta
                    resposta_resumida = resumir_resposta(response.text)

                    # Salvar a resposta no banco de dados
                    ChatBot2.objects.create(text_input=text, gemini_output=resposta_resumida)

                    # # Retornar a resposta resumida em formato JSON
                    # response_data = {
                    #     "text": resposta_resumida,
                    # }

                    return JsonResponse({"resposta": resposta_resumida}, status=status.HTTP_200_OK)

                except Exception as e:
                    logger.error(f"Erro ao gerar resposta: {e}")
                    return JsonResponse({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            else:
                # Resposta quando o assunto não for financeiro
                return JsonResponse({"resposta": "Pergunta fora do escopo financeiro."}, status=status.HTTP_200_OK)
            
        return JsonResponse({"error": "Pergunta não fornecida."}, status=status.HTTP_400_BAD_REQUEST)

    except Exception as e:
        logger.error(f"Erro no endpoint responder_bot: {e}")
        return JsonResponse({"error": "Erro interno do servidor."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    