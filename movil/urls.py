from django.urls import path

from . import views

app_name = 'movil'

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('compromisos/nuevo/', views.compromiso_nuevo, name='compromiso_nuevo'),
    path('compromisos/<int:pk>/', views.compromiso, name='compromiso'),
    # Archivos de la aplicación instalable: públicos (no tienen datos).
    path('manifest.webmanifest', views.manifest, name='manifest'),
    path('sw.js', views.service_worker, name='service_worker'),
    path('sin-conexion/', views.sin_conexion, name='sin_conexion'),
]
