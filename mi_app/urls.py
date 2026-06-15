from django.urls import path
from . import views

urlpatterns = [
    
    
    path('about/', views.about, name='about'),

    path("", views.inicio, name="inicio"),
    
    path("buscar/", views.buscarProducto, name="buscarProducto"),
    
]