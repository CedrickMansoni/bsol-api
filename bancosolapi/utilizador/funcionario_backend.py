from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model

User = get_user_model()

class FuncionarioBackend(ModelBackend):
    def authenticate(self, request, telefone=None, password=None, **kwargs):
        try:
            user = User.objects.get(telefone=telefone)
            if user.check_password(password) and hasattr(user, 'funcionario'):
                return user
        except User.DoesNotExist:
            return None

    def get_user(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None