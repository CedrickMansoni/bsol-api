from django.urls import path
from . import views

urlpatterns = [
    path('chatbot/responder/', views.responder_bot, name='responder_bot'),
]
