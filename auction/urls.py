from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('munkatarsak/', views.munkatarsak, name='munkatarsak'),
    path('mutargyak/', views.mutargyak, name='mutargyak'),
    path('elerhetoseg/', views.elerhetoseg, name='elerhetoseg'),
    path('velemeny/', views.velemeny, name='velemeny'),

]
