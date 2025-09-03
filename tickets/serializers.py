from rest_framework import serializers
from .models import *

class BaseTicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = BaseTicket
        fields = '__all__'
        extra_kwargs = {
            'id_ticket': {'required': False},
        }
