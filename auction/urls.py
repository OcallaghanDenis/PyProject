from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('munkatarsak/', views.munkatarsak, name='munkatarsak'),
    path('mutargyak/', views.mutargyak, name='mutargyak'),
    path('elerhetoseg/', views.elerhetoseg, name='elerhetoseg'),
    path('velemeny/', views.velemeny, name='velemeny'),
    path('licit/<int:id>/', views.licit, name='licit'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('start_auction/<int:id>/', views.start_auction, name='start_auction'),
    path('stop_auction/<int:id>/', views.stop_auction, name='stop_auction'),
    path('profil/', views.profil, name='profil'),


]
