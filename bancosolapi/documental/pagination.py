from rest_framework.pagination import PageNumberPagination

class FixedPageNumberPagination(PageNumberPagination):
    page_size = 20  # Número fixo de registros por página
    page_size_query_param = None  # Desabilita o ajuste do tamanho da página via query param
    max_page_size = 20  # Define o máximo como 20 para garantir o tamanho fixo

