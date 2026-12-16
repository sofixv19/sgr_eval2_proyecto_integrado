"""
Funciones de apoyo para la app 'gestion', construidas sobre el ORM de
Django (reemplazan a las funciones de agregación que en la Evaluación 1
trabajaban directamente sobre las listas cargadas desde JSON).
"""
from django.db.models import Count

from .models import Actividad, CambioCompromiso, Compromiso, EvidenciaCompromiso

# Mapa entre el valor guardado en el campo 'estado' y la clave interna que
# usan los templates (sin espacios, para poder escribir conteo.en_proceso).
_CLAVES_POR_ESTADO = {
    Actividad.Estado.PENDIENTE: 'pendiente',
    Actividad.Estado.EN_PROCESO: 'en_proceso',
    Actividad.Estado.REALIZADO: 'realizado',
}


def resumen_por_estado(consulta=None):
    """Cuenta, mediante una única consulta ORM agregada (GROUP BY estado),
    cuántas actividades hay en cada estado. Si se entrega una consulta, se
    cuenta solo sobre ella (por ejemplo, las actividades visibles para el
    usuario según su rol)."""
    conteo = {'pendiente': 0, 'en_proceso': 0, 'realizado': 0}

    consulta = Actividad.objects.all() if consulta is None else consulta
    filas = consulta.values('estado').annotate(cantidad=Count('id')).order_by()
    for fila in filas:
        clave = _CLAVES_POR_ESTADO.get(fila['estado'])
        if clave is not None:
            conteo[clave] = fila['cantidad']

    total = sum(conteo.values())
    return conteo, total


def grados_donut(conteo, total):
    """Calcula los puntos de corte (en grados, 0-360) para dibujar el donut
    de estados con conic-gradient, a partir del conteo por estado."""
    if total == 0:
        return {'pendiente': 0, 'en_proceso': 0, 'realizado': 0}

    grado_pendiente = round(conteo['pendiente'] / total * 360)
    grado_en_proceso = grado_pendiente + round(conteo['en_proceso'] / total * 360)
    return {
        'pendiente': grado_pendiente,
        'en_proceso': grado_en_proceso,
        'realizado': 360,
    }


def ingresar_al_tubo(actividad, fecha_compromiso=None, usuario=None):
    """v3.1: crea en el Tubo el compromiso de un registro recién guardado.

    Antes se abría un segundo formulario y, si el funcionario no lo guardaba,
    el registro nunca llegaba al Tubo (observación de la Municipalidad).
    El compromiso hereda solicitante, RUT y territorio del vecino; si no se
    indica fecha, se comprometen 7 días desde la fecha del registro.
    """
    import datetime

    vecino = actividad.vecino if actividad.vecino_id else None
    if vecino is not None and vecino.territorio_id:
        territorio = vecino.territorio.nombre
    else:
        territorio = actividad.delegacion.nombre
    interno = actividad.tipo_solicitante == Actividad.TipoSolicitante.DELEGADO
    return Compromiso.objects.create(
        delegacion=actividad.delegacion,
        origen=Compromiso.Origen.INTERNO if interno else Compromiso.Origen.EXTERNO,
        solicitante=((actividad.contacto or '').strip() or actividad.funcionario.nombre)[:150],
        rut_solicitante=vecino.rut if vecino is not None else '',
        organizacion_id=actividad.organizacion_id,
        territorio=territorio[:120],
        descripcion=actividad.solicitud_problema or actividad.descripcion,
        responsable=actividad.funcionario,
        fecha_solicitud=actividad.fecha,
        fecha_compromiso=fecha_compromiso or actividad.fecha + datetime.timedelta(days=7),
        actividad_origen=actividad,
        creado_por=usuario,
    )


def adjuntar_evidencia_compromiso(compromiso, archivo, usuario, descripcion='', origen=EvidenciaCompromiso.Origen.WEB):
    """v3.2: guarda la evidencia de un compromiso del Tubo y deja la carga en
    su historial (quién, cuándo y desde dónde: web o aplicación móvil)."""
    evidencia = EvidenciaCompromiso(compromiso=compromiso, archivo=archivo, descripcion=(descripcion or '').strip(),
                                    origen=origen, subida_por=usuario)
    evidencia.full_clean()
    evidencia.save()
    medio = 'la aplicación móvil' if origen == EvidenciaCompromiso.Origen.MOVIL else 'el sitio web'
    CambioCompromiso.objects.create(
        compromiso=compromiso, campo='Evidencia', valor_nuevo=str(evidencia)[:150],
        observacion=evidencia.descripcion or f'Evidencia adjunta desde {medio}.', autor=usuario)
    return evidencia
