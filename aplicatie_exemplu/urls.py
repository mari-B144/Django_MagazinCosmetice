from django.urls import path, re_path
from . import views

urlpatterns = [
    path('', views.index, name="index"),
    path('info', views.info, name="info"),
    path('log', views.log_view, name='log'),
    path('istoric', views.istoric, name='istoric'),
    path('despre', views.despre, name='despre'),
    re_path(r'^accesare(?P<id>\d+)$', views.detalii_accesare, name='detalii_accesare'),

    # laborator 4: produse si categorii
    path('produse/', views.lista_produse, name='produse'),
    path('produse/<int:id>/', views.detaliu_produs, name='produs'),
    path('categorii/<str:nume>/', views.pagina_categorie, name='categorie'),

    # pagini folosite in antet
    path('login', views.autentificare, name='login'),
    path('cos', views.cos, name='cos'),
]
