from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('chembl/', views.chembl, name='chembl'),
    path('povray/', views.povray, name='povray'),
]