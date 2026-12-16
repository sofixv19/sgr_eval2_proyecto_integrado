from django.apps import AppConfig


class MovilConfig(AppConfig):
    """v3.2 (Guía PI Ev. 4): aplicación móvil "SGR Móvil" para el Tubo de
    compromisos. Es una aplicación web instalable (PWA): se agrega a la
    pantalla de inicio del teléfono, abre a pantalla completa y usa la cámara
    para adjuntar evidencias. Usa las mismas cuentas, roles y datos del SGR."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'movil'
    verbose_name = 'SGR Móvil'
