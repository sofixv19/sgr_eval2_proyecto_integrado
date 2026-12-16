# Plan de mantención y transferencia — SGR La Serena (versión 3.2.0)

Propuesta de continuidad para que el Sistema de Gestión de Resultados (SGR) siga operativo, actualizado y vigente cuando el equipo del proyecto lo entregue a la Ilustre Municipalidad de La Serena. Sigue los tipos de mantenimiento de la norma **ISO/IEC/IEEE 14764:2022** (mantenimiento de software): correctivo, preventivo y adaptativo (y perfectivo, que aquí se trata junto al adaptativo).

## 1. Roles y responsabilidades

| Rol | Quién (propuesto) | Responsabilidades |
|---|---|---|
| Dueño del sistema | Coordinación de Delegaciones Municipales | Prioriza y aprueba cambios, acepta cada versión, define metas y períodos. |
| Administrador funcional (soporte N1) | Coordinador del SGR | Crea y desactiva cuentas, restablece contraseñas, abre y cierra períodos, responde dudas con el manual, registra las fallas que no puede resolver. |
| Administrador de infraestructura (soporte N2) | Departamento de Informática municipal | Servidor, base de datos, respaldos, monitoreo, parches del sistema operativo, HTTPS, accesos al servidor. |
| Equipo de mantención (soporte N3) | Desarrollador(a) asignado(a) por Informática; durante la transferencia, el equipo del proyecto | Diagnostica y corrige errores, prepara versiones, mantiene las pruebas automáticas y la documentación técnica. |
| Encargado de seguridad y datos personales | Encargado(a) de ciberseguridad / delegado(a) de protección de datos municipal | Revisa incidentes de seguridad y la auditoría, autoriza accesos privilegiados, vela por la Ley 19.628 (modificada por la Ley 21.719) y la Ley 21.663. |
| Usuarios clave | Un Delegado por delegación | Reportan fallas de su equipo, prueban las correcciones antes de pasar a producción (pruebas de aceptación). |

**Equipo del proyecto (transferencia):** Sofia Veliz, Elías Medina, Ignacio Sepúlveda y Diego Villalobos. Entregan el sistema, la documentación y las capacitaciones, y acompañan la operación durante el período de garantía (sección 7).

Regla de continuidad de personas: siempre debe haber **al menos dos personas** con acceso al servidor, al repositorio y a los respaldos, para que el sistema no dependa de una sola.

## 2. Mantenimiento correctivo

Objetivo: corregir errores y fallas con un procedimiento conocido, sin perder datos y dejando rastro.

**Procedimiento**

1. **Identificar.** La falla llega por: reporte de un usuario al Coordinador (correo de soporte o formulario), alerta del monitoreo (sección 3), errores 500 en el registro del servicio (`journalctl -u sgr`) o accesos denegados en la Auditoría (`/auditoria/`).
2. **Registrar.** Se abre una incidencia `INC-NN` (GitHub *Issues* del repositorio o `INCIDENCIAS.md`) con: fecha, quién reporta, rol, pantalla, pasos para reproducir, resultado esperado y obtenido, captura y severidad.
3. **Clasificar** según la tabla de severidad.
4. **Diagnosticar.** Se reproduce en una **copia local** con un respaldo reciente (`restaurar --confirmar`), nunca probando en producción. Se revisa el registro del servicio, la auditoría y el historial del registro afectado.
5. **Corregir.** Rama `fix/INC-NN`; primero se escribe una **prueba automatizada que reproduce el error** y luego la corrección. Deben pasar las 233 pruebas (`python manage.py test`) y `flake8`. Revisión por otra persona mediante *Pull Request*.
6. **Desplegar.** Versión PARCHE (por ejemplo, 3.2.1) con `actualizar_sgr.sh`, que **respalda la base y las evidencias antes de instalar**, aplica migraciones y reinicia el servicio.
7. **Cerrar.** Quien reportó confirma la solución; se documenta en `CHANGELOG.md` e `INCIDENCIAS.md`.

**Severidad y tiempos (horario hábil)**

| Severidad | Ejemplo | Respuesta | Solución o alternativa |
|---|---|---|---|
| S1 Crítica | Sistema caído, pérdida de datos, incidente de seguridad | 2 horas | 1 día (con reversión si hace falta) |
| S2 Alta | Una función clave no funciona y no hay alternativa (no se puede validar, no llega al Tubo) | 1 día | 3 días |
| S3 Media | Falla con alternativa (un filtro, una exportación) | 3 días | Próxima versión PARCHE |
| S4 Baja | Texto, color, mejora menor | 5 días | Próxima versión MENOR |

**Reversión:** si una versión nueva falla, se reinstala la etiqueta anterior (`git checkout v3.2.0`) y se restaura el respaldo que `actualizar_sgr.sh` dejó en `~/respaldos/`.

Precedentes: INC-19 (lo marcado para el Tubo no llegaba al Tubo) e INC-20 (saturación con 30.000 registros) se resolvieron con este mismo flujo en la versión 3.1.0.

## 3. Mantenimiento preventivo

| Frecuencia | Acción | Responsable | Control |
|---|---|---|---|
| Diaria (automática, 23:00) | `python manage.py respaldar` (base + evidencias en .zip) y copia **fuera del servidor** (bucket S3 o servidor municipal) | Informática | Tarea `cron`; el .zip del día existe y pesa lo esperado |
| Diaria (automática, cada 5 min) | Monitoreo: el sitio responde `/cuentas/ingresar/` con código 200 | Informática | Alerta por correo si falla 2 veces seguidas |
| Semanal | Revisar errores del servicio, espacio en disco (alerta sobre 80 %), cuentas bloqueadas y accesos denegados en la Auditoría | Informática + Coordinador | Bitácora semanal |
| Mensual | **Prueba de restauración** de un respaldo en una copia; `pip-audit` de dependencias; actualizaciones del sistema operativo (`dnf update`) en ventana de mantención; pruebas automáticas completas | Informática + mantención | Acta con resultado |
| Mensual | Desactivar cuentas de personas que dejaron la Municipalidad; revisar quién tiene rol Administrador | Coordinador + seguridad | Lista de cuentas activas |
| Trimestral (cierre de período) | Cerrar el período, exportar el cumplimiento a Excel y archivarlo; revisar permisos por rol; prueba de carga (`docs/pruebas`) si creció el volumen | Coordinador + mantención | Período en estado Cerrado; informe exportado |
| Semestral | Revisión de seguridad OWASP Top 10 (batería SEG-01 a SEG-15); simulacro de recuperación completa en un servidor nuevo | Seguridad + mantención | Informe de hallazgos |
| Anual | Revisión de capacidad (usuarios, registros, espacio de evidencias) y del plan de mantención | Dueño del sistema | Plan actualizado |

Umbrales que disparan una acción preventiva: disco sobre 80 %, tiempo de respuesta p95 sobre 3 s, más de 5 errores 500 en un día, respaldo faltante o restauración fallida.

## 4. Mantenimiento adaptativo

| Cambio | Situación actual | Estrategia |
|---|---|---|
| **Tecnológico: framework** | Django 4.2 LTS dejó de recibir parches de seguridad en abril de 2026 (`pip-audit`: 9 avisos) | Migrar a **Django 5.2 LTS** (soporte hasta abril de 2028) en una rama aparte: actualizar dependencias, correr las 233 pruebas, corregir avisos de obsolescencia, probar en copia y desplegar como versión MAYOR. |
| Tecnológico: lenguaje y base | Python 3.9 y MariaDB 10.5 ya sin soporte | Servidor nuevo con Python 3.12 y MariaDB 10.11 LTS; migrar datos con `respaldar`/`restaurar`. |
| Tecnológico: servidor web | `runserver` en el puerto 8000 | Gunicorn (3 *workers*) detrás de Nginx: en la prueba de carga bajó el p95 de 17,4 s a 4,4 s con 40 usuarios. |
| **Infraestructura** | Laboratorio AWS Academy (sesiones limitadas, la IP puede cambiar) | Cuenta institucional o servidor municipal, **dominio propio con HTTPS** (Let's Encrypt, renovación automática), base administrada (RDS) y evidencias en almacenamiento de objetos (S3). HTTPS además habilita la instalación completa de la app móvil. |
| **Organizacional** | 6 delegaciones, 5 roles, metas por trimestre | Delegaciones, cargos, metas, períodos, categorías y tipos de atención se cambian desde los mantenedores, sin programar. Las reglas de puntaje son parámetros (`SGR_TOPE_ITEM`, `SGR_MAX_INGRESOS_DIARIOS`, etc. en `.env`) y cada registro guarda la versión de reglas con que se calculó. Un rol nuevo se agrega en `configurar_roles`. |
| **Normativo: datos personales** | Se guardan RUT, nombre y teléfono de vecinos | Ley 19.628 modificada por la **Ley 21.719** (vigencia postergada al 15 de octubre de 2027 por la Ley 21.855): registro de actividades de tratamiento, finalidad declarada, procedimiento para derechos de acceso, rectificación, supresión y oposición, plazo de conservación y borrado de datos de vecinos, y aviso de brechas. |
| Normativo: ciberseguridad | Auditoría y controles OWASP | **Ley 21.663** (Marco de Ciberseguridad): procedimiento para reportar incidentes significativos al CSIRT Nacional; **Ley 21.459** (delitos informáticos): pruebas de seguridad solo sobre copias propias y autorizadas. |
| Funcional: app móvil | PWA instalable | Si se requiere publicar en tiendas: empaquetar la misma PWA (Trusted Web Activity / Capacitor). Mejoras: notificaciones de compromisos por vencer y trabajo sin conexión con cola de envío. |

**Cómo se ejecuta un cambio adaptativo:** solicitud del dueño del sistema → análisis de impacto (datos, permisos, pruebas, documentación) → aprobación → rama y versión MENOR o MAYOR → pruebas automáticas + pruebas de aceptación con usuarios clave → capacitación si cambia el uso → despliegue en ventana de mantención.

## 5. Documentación entregada

| Documento | Contenido |
|---|---|
| `README.md` | Qué es el sistema, cómo instalarlo y correrlo |
| `MANUAL_USUARIO.md` | Uso por perfil, app móvil y problemas frecuentes |
| `GUIA_DESPLIEGUE.md` | Instalación en AWS paso a paso, actualización, correo, respaldo |
| `ARQUITECTURA.md`, `MODELO_DATOS.md`, `DIAGRAMA_CLASES.md` | Diseño técnico y base de datos |
| `SEGURIDAD.md` | Controles, OWASP Top 10 y pruebas de seguridad |
| `TESTING.md`, `docs/pruebas/` | Plan y protocolo de pruebas, cómo ejecutarlas |
| `INCIDENCIAS.md`, `CHANGELOG.md` | Fallas resueltas y versiones |
| `PLAN_MANTENCION.md` | Este plan |

La documentación se actualiza **en el mismo Pull Request** que cambia el código; una versión no se publica si su `CHANGELOG.md` no está al día.

## 6. Continuidad operacional

- **Objetivos:** pérdida máxima de datos (RPO) de 24 horas (respaldo diario) y tiempo máximo de recuperación (RTO) de 4 horas hábiles.
- **Si el servidor se cae o se pierde:** (1) crear un servidor nuevo siguiendo `GUIA_DESPLIEGUE.md`; (2) copiar el último respaldo; (3) `python manage.py restaurar <archivo> --confirmar`; (4) verificar con el checklist del protocolo manual; (5) avisar a los usuarios.
- **Mientras el sistema no está disponible:** las delegaciones anotan sus actividades y compromisos en la planilla de contingencia (mismo formato de la matriz del cliente) y los ingresan al volver el servicio, con la fecha real.
- **Secretos:** la clave `.pem`, la contraseña de la base, la `SECRET_KEY` y la contraseña de aplicación del correo se guardan en un gestor de contraseñas institucional, nunca por correo ni chat. **Al entregar el sistema se cambian todas.**

## 7. Soporte y actualización

**Niveles de soporte:** N1 Coordinador (dudas, cuentas, contraseñas) → N2 Informática (servidor, respaldos, rendimiento) → N3 mantención (código). Canal único: correo de soporte del SGR, horario hábil; S1 también por teléfono.

**Actualizaciones:**
- Versionado semántico (MAYOR.MENOR.PARCHE) con etiqueta en Git por versión.
- `main` protegida: todo cambio entra por *Pull Request* revisado y con las pruebas aprobadas.
- Ventana de mantención fuera del horario de atención (por ejemplo, viernes 18:00), con aviso a los usuarios un día antes.
- `actualizar_sgr.sh`: respaldo previo, instalación, migraciones, `collectstatic`, reinicio y verificación de la versión en el pie de la página.

**Período de garantía de la transferencia (propuesto: 3 meses):** el equipo del proyecto corrige las fallas S1 y S2 atribuibles al desarrollo y acompaña a Informática en el primer cierre de período, la primera prueba de restauración y la primera actualización.

**Capacitación:** Coordinador y Administrador (1,5 h: mantenedores, períodos, metas, cuentas, respaldo); Delegados (1 h: validación, metas, Tubo, dashboard); Funcionarios (45 min: registro, evidencias y app móvil). Material: manual de usuario y video demostrativo.

**Acta de entrega (checklist):** código y etiquetas en el repositorio institucional; accesos transferidos y secretos cambiados; respaldo inicial verificado con una restauración; documentación entregada; capacitaciones realizadas; primera revisión preventiva hecha.

## 8. Indicadores del plan

| Indicador | Meta |
|---|---|
| Disponibilidad en horario hábil | ≥ 99 % mensual |
| Incidencias S1/S2 resueltas en plazo | ≥ 90 % |
| Respaldos diarios realizados | 100 % |
| Pruebas de restauración exitosas | 1 al mes |
| Dependencias con avisos de seguridad críticos | 0 al cierre de cada mes |
