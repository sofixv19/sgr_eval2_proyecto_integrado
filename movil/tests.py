"""Pruebas de SGR Móvil (v3.2, Guía PI Ev. 4): Tubo de compromisos y
evidencias desde el teléfono. Casos CP-MOV-001 a CP-MOV-012."""
import datetime

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone

from gestion.models import CambioCompromiso, Compromiso, EvidenciaCompromiso
from gestion.tests_roles import EscenarioBase

HOY = timezone.localdate()
JPG = b'\xff\xd8\xff\xe0' + b'0' * 64
PNG = b'\x89PNG\r\n\x1a\n' + b'0' * 64
TELEFONO = {'HTTP_USER_AGENT': 'Mozilla/5.0 (Linux; Android 14; Pixel 8) Mobile'}


class MovilTests(EscenarioBase):

    def setUp(self):
        super().setUp()
        self.de_ana = self._compromiso(self.ana, 'Junta Algarrobito', dias=5)
        self.vencido = self._compromiso(self.ana, 'Club adulto mayor', dias=-2)
        self.de_luis = self._compromiso(self.luis, 'Comité de agua', dias=10)
        self.de_pedro = self._compromiso(self.pedro, 'JJVV Centro', dias=3)

    def _compromiso(self, responsable, solicitante, dias):
        return Compromiso.objects.create(
            delegacion=responsable.delegacion, solicitante=solicitante, territorio='Sector',
            descripcion='Reparar luminarias', responsable=responsable,
            fecha_compromiso=HOY + datetime.timedelta(days=dias))

    def _subir(self, compromiso, nombre='foto.jpg', contenido=JPG, descripcion='Trabajo terminado'):
        return self.client.post(reverse('movil:compromiso', args=[compromiso.pk]), {
            'accion': 'evidencia', 'descripcion': descripcion,
            'archivo': SimpleUploadedFile(nombre, contenido, content_type='image/jpeg')}, **TELEFONO)

    def test_cp_mov_001_exige_sesion_y_archivos_pwa_publicos(self):
        """CP-MOV-001: La app pide iniciar sesión; el manifiesto, el service worker y "sin conexión" son públicos."""
        respuesta = self.client.get(reverse('movil:inicio'))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse('cuentas:login'), respuesta['Location'])
        manifiesto = self.client.get(reverse('movil:manifest'))
        self.assertEqual(manifiesto['Content-Type'], 'application/manifest+json')
        datos = manifiesto.json()
        self.assertEqual((datos['display'], datos['scope']), ('standalone', '/movil/'))
        self.assertTrue(any(i['sizes'] == '512x512' for i in datos['icons']))
        sw = self.client.get(reverse('movil:service_worker'))
        self.assertEqual(sw.status_code, 200)
        self.assertIn('javascript', sw['Content-Type'])
        self.assertEqual(sw['Service-Worker-Allowed'], '/movil/')
        self.assertContains(self.client.get(reverse('movil:sin_conexion')), 'Sin conexión')

    def test_cp_mov_002_funcionario_ve_sus_compromisos(self):
        """CP-MOV-002: "Mis compromisos" muestra solo los del funcionario, con conteo de vencidos."""
        self.entrar(self.ana)
        respuesta = self.client.get(reverse('movil:inicio'), **TELEFONO)
        self.assertContains(respuesta, self.de_ana.codigo)
        self.assertContains(respuesta, self.vencido.codigo)
        self.assertNotContains(respuesta, self.de_luis.codigo)
        conteos = {clave: n for clave, _, n in respuesta.context['filtros']}
        self.assertEqual((conteos['abiertos'], conteos['vencidos']), (2, 1))
        self.assertContains(respuesta, 'rel="manifest"')

    def test_cp_mov_003_tubo_del_equipo_solo_su_delegacion(self):
        """CP-MOV-003: "Tubo del equipo" muestra la delegación completa y nunca la de otra delegación."""
        self.entrar(self.ana)
        respuesta = self.client.get(reverse('movil:inicio') + '?ver=equipo')
        self.assertContains(respuesta, self.de_luis.codigo)
        self.assertNotContains(respuesta, self.de_pedro.codigo)
        self.assertEqual(self.client.get(reverse('movil:compromiso', args=[self.de_pedro.pk])).status_code, 404)

    def test_cp_mov_004_responsable_sube_foto(self):
        """CP-MOV-004: El responsable adjunta una foto desde la app; queda con origen "móvil" y en el historial."""
        self.entrar(self.ana)
        respuesta = self._subir(self.de_ana)
        self.assertRedirects(respuesta, reverse('movil:compromiso', args=[self.de_ana.pk]))
        evidencia = EvidenciaCompromiso.objects.get(compromiso=self.de_ana)
        self.assertEqual(evidencia.origen, EvidenciaCompromiso.Origen.MOVIL)
        self.assertEqual(evidencia.subida_por, self.ana.usuario)
        self.assertTrue(evidencia.archivo.name.startswith(f'evidencias/compromisos/{self.de_ana.codigo}_1'))
        self.assertTrue(CambioCompromiso.objects.filter(compromiso=self.de_ana, campo='Evidencia').exists())

    def test_cp_mov_005_rechaza_archivos_no_permitidos(self):
        """CP-MOV-005: Se rechazan .exe, un "JPG" que no es imagen y archivos sobre 5 MB."""
        self.entrar(self.ana)
        self._subir(self.de_ana, 'virus.exe', b'MZ' + b'0' * 20)
        self._subir(self.de_ana, 'falsa.jpg', b'MZ' + b'0' * 20)
        self._subir(self.de_ana, 'grande.jpg', b'\xff\xd8\xff' + b'0' * (5 * 1024 * 1024))
        self.assertFalse(EvidenciaCompromiso.objects.exists())
        respuesta = self._subir(self.de_ana, 'falsa.jpg', b'MZ' + b'0' * 20)
        self.assertContains(respuesta, 'no corresponde a una imagen')

    def test_cp_mov_006_png_y_pdf_validos(self):
        """CP-MOV-006: Se aceptan PNG y PDF reales."""
        self.entrar(self.ana)
        self._subir(self.de_ana, 'plano.png', PNG)
        self._subir(self.de_ana, 'acta.pdf', b'%PDF-1.4\n' + b'0' * 30)
        self.assertEqual(EvidenciaCompromiso.objects.filter(compromiso=self.de_ana).count(), 2)

    def test_cp_mov_007_companero_no_sube_evidencia(self):
        """CP-MOV-007: Un compañero de la delegación ve el compromiso pero no adjunta evidencias ni cambia el estado (403)."""
        self.entrar(self.luis)
        respuesta = self.client.get(reverse('movil:compromiso', args=[self.de_ana.pk]))
        self.assertEqual(respuesta.status_code, 200)
        self.assertIsNone(respuesta.context['evidencia_form'])
        self.assertEqual(self._subir(self.de_ana).status_code, 403)
        self.assertFalse(EvidenciaCompromiso.objects.exists())

    def test_cp_mov_008_delegado_sube_evidencia(self):
        """CP-MOV-008: El Delegado de la delegación también puede adjuntar evidencias."""
        self.entrar(self.delegado_rural)
        self._subir(self.de_ana)
        self.assertEqual(EvidenciaCompromiso.objects.filter(compromiso=self.de_ana).count(), 1)

    def test_cp_mov_009_archivo_solo_para_quien_ve_el_compromiso(self):
        """CP-MOV-009: El archivo de la evidencia se entrega a la delegación y no a otra delegación (404)."""
        self.entrar(self.ana)
        self._subir(self.de_ana)
        evidencia = EvidenciaCompromiso.objects.get()
        url = reverse('gestion:evidencia_compromiso', args=[evidencia.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.entrar(self.pedro)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.get(url).status_code, 302)

    def test_cp_mov_010_seguimiento_cambio_de_estado(self):
        """CP-MOV-010: El responsable registra el avance (estado + observación) y queda en el historial."""
        self.entrar(self.ana)
        respuesta = self.client.post(reverse('movil:compromiso', args=[self.de_ana.pk]), {
            'accion': 'estado', 'estado': 'Realizado', 'observacion': 'Se repararon las luminarias'})
        self.assertRedirects(respuesta, reverse('movil:compromiso', args=[self.de_ana.pk]))
        self.de_ana.refresh_from_db()
        self.assertEqual(self.de_ana.estado, 'Realizado')
        self.assertEqual(self.de_ana.fecha_cierre, HOY)
        self.assertTrue(self.de_ana.cambios.filter(campo='Estado', valor_nuevo='Realizado').exists())

    def test_cp_mov_011_registrar_compromiso(self):
        """CP-MOV-011: Se registra un compromiso nuevo desde la app y aparece en el Tubo de la delegación."""
        self.entrar(self.ana)
        respuesta = self.client.post(reverse('movil:compromiso_nuevo'), {
            'origen': 'EXT', 'solicitante': 'Junta de vecinos Las Rojas', 'territorio': 'Las Rojas',
            'descripcion': 'Poda de árboles en la plaza', 'responsable': self.ana.pk,
            'fecha_solicitud': HOY.isoformat(), 'fecha_compromiso': (HOY + datetime.timedelta(days=7)).isoformat()})
        nuevo = Compromiso.objects.get(solicitante='Junta de vecinos Las Rojas')
        self.assertRedirects(respuesta, reverse('movil:compromiso', args=[nuevo.pk]))
        self.assertEqual((nuevo.delegacion, nuevo.creado_por), (self.rural, self.ana.usuario))
        self.entrar(self.luis)
        self.assertContains(self.client.get(reverse('movil:inicio') + '?ver=equipo'), nuevo.codigo)

    def test_cp_mov_012_evidencia_visible_en_sitio_web(self):
        """CP-MOV-012: La evidencia del teléfono se ve en la ficha web del compromiso, y también se sube desde la web."""
        self.entrar(self.ana)
        self._subir(self.de_ana)
        ficha = self.client.get(reverse('gestion:compromiso_detalle', args=[self.de_ana.pk]))
        self.assertContains(ficha, 'Aplicación móvil')
        self.client.post(reverse('gestion:compromiso_detalle', args=[self.de_ana.pk]), {
            'accion': 'evidencia', 'archivo': SimpleUploadedFile('web.jpg', JPG, content_type='image/jpeg')})
        self.assertEqual(EvidenciaCompromiso.objects.filter(origen='web').count(), 1)
