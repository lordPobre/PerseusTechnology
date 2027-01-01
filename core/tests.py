"""Pruebas de humo y del formulario de contacto. Corren en CI en cada push.

    python manage.py collectstatic --noinput   # con DEBUG=False las plantillas usan el manifest
    python manage.py test
"""
import hashlib
import hmac
import json
import re
import time
from unittest import mock
from urllib.parse import quote

from django.conf import settings
from django.core import mail, signing
from django.core.cache import caches
from django.templatetags.static import static
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils.translation import activate

from .contenido import SENTINEL, SENTINEL_TERMINOS
from .models import Contacto, Opinion
from .seguridad import SAL_FORMULARIO, ip_cliente, sello_tiempo
from .templatetags.perseus import pesos


def sello_antiguo(segundos=10):
    return signing.dumps(int(time.time()) - segundos, salt=SAL_FORMULARIO)


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend', EMAIL_HOST_USER='hola@perseustechnology.dev')
class ContactoTests(TestCase):
    url = '/contacto/'

    def setUp(self):
        caches['ratelimit'].clear()

    def datos(self, **extra):
        base = {
            'nombre': 'Ana Pérez', 'email': 'ana@empresa.cl', 'asunto': 'Sitio web',
            'mensaje': 'Necesito un sitio corporativo con blog.', 'website': '', 'ts': sello_antiguo(),
        }
        base.update(extra)
        return base

    def post(self, ip='200.1.1.1', **extra):
        return self.client.post(self.url, self.datos(**extra), HTTP_X_REAL_IP=ip, secure=True)

    def test_envio_valido_guarda_y_envia_dos_correos(self):
        r = self.post()
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Contacto.objects.count(), 1)
        self.assertEqual(Contacto.objects.get().asunto, 'Sitio web')
        self.assertEqual(len(mail.outbox), 2)
        self.assertEqual(mail.outbox[0].reply_to, ['ana@empresa.cl'])

    def test_honeypot_se_descarta_en_silencio(self):
        self.post(website='http://spam.example')
        self.assertEqual(Contacto.objects.count(), 0)
        self.assertEqual(len(mail.outbox), 0)

    def test_envio_demasiado_rapido_se_descarta(self):
        self.post(ts=sello_tiempo())
        self.assertEqual(Contacto.objects.count(), 0)
        self.assertEqual(len(mail.outbox), 0)

    def test_sin_sello_o_sello_falso_no_envia(self):
        self.post(ts='')
        self.post(ts='123:falso')
        self.assertEqual(Contacto.objects.count(), 0)

    def test_nombre_con_enlace_se_rechaza(self):
        self.post(nombre='Gana dinero en https://spam.example')
        self.assertEqual(Contacto.objects.count(), 0)

    def test_mensaje_con_muchos_enlaces_se_rechaza(self):
        self.post(mensaje=' '.join(f'https://x{i}.example' for i in range(5)))
        self.assertEqual(Contacto.objects.count(), 0)

    def test_limite_por_ip(self):
        for i in range(5):
            self.post(email=f'persona{i}@empresa.cl')
        self.assertEqual(Contacto.objects.count(), 3)

    def test_limite_por_correo_de_destino(self):
        for i in range(4):
            self.post(ip=f'200.1.1.{i + 10}')
        self.assertEqual(Contacto.objects.count(), 2)

    def test_si_el_correo_falla_el_contacto_no_se_pierde(self):
        with mock.patch('django.core.mail.EmailMultiAlternatives.send', side_effect=OSError('smtp caído')):
            r = self.post()
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Contacto.objects.count(), 1)

    def test_no_redirige_a_otro_sitio(self):
        r = self.client.post(self.url, self.datos(), HTTP_REFERER='https://malicioso.example/', HTTP_X_REAL_IP='1.2.3.4', secure=True)
        self.assertFalse(r['Location'].startswith('https://malicioso.example'))


class PaginasTests(TestCase):
    def test_paginas_principales(self):
        for nombre in ('home', 'web', 'apps', 'fintora', 'consultoria', 'sentinel', 'sentinel_seguridad', 'precios', 'nosotros', 'contacto', 'blog', 'ayuda', 'privacidad'):
            with self.subTest(nombre=nombre):
                self.assertEqual(self.client.get(reverse(nombre), secure=True).status_code, 200)

    def test_version_en_ingles(self):
        self.assertEqual(self.client.get('/en/', secure=True).status_code, 200)

    def test_robots_y_sitemap(self):
        r = self.client.get('/robots.txt', secure=True)
        self.assertContains(r, 'Sitemap: https://perseustechnology.dev/sitemap.xml')
        self.assertEqual(self.client.get('/sitemap.xml', secure=True).status_code, 200)

    def test_404_personalizado(self):
        r = self.client.get('/no-existe-esta-ruta/', secure=True)
        self.assertEqual(r.status_code, 404)
        self.assertContains(r, 'Ruta no encontrada', status_code=404)

    def test_formularios_llevan_protecciones(self):
        html = self.client.get(reverse('home'), secure=True).content.decode()
        self.assertIn('name="website"', html)
        self.assertIn('name="ts"', html)
        self.assertIn(' ts="', self.client.get(reverse('contacto'), secure=True).content.decode())

    def test_estaticos_y_robots_se_guardan_en_el_cdn(self):
        from django.templatetags.static import static
        r = self.client.get(static('core/js/site.js'), secure=True)
        self.assertEqual(r.status_code, 200)
        self.assertIn('max-age', r.get('CDN-Cache-Control', ''))
        self.assertIn('s-maxage', self.client.get('/robots.txt', secure=True)['Cache-Control'])
        self.assertIn('s-maxage', self.client.get('/sitemap.xml', secure=True)['Cache-Control'])

    def test_cabeceras_de_seguridad(self):
        r = self.client.get(reverse('home'), secure=True)
        self.assertEqual(r['X-Frame-Options'], 'DENY')
        self.assertEqual(r['X-Content-Type-Options'], 'nosniff')
        self.assertTrue(r.has_header('Content-Security-Policy') or r.has_header('Content-Security-Policy-Report-Only'))


class PlanesSentinelTests(TestCase):
    """Los precios viven solo en contenido.SENTINEL: todo lo que se ve tiene que salir de ahí."""

    def setUp(self):
        activate('es')  # otra prueba pudo dejar el hilo en inglés y reverse() daría /en/...
        self.addCleanup(activate, 'es')

    def planes(self):
        return [(g, p) for g in ('personas', 'empresas') for p in SENTINEL[g]['planes']]

    def test_todos_los_precios_se_ven_en_las_dos_paginas(self):
        for nombre in ('sentinel', 'precios'):
            html = self.client.get(reverse(nombre), secure=True).content.decode()
            for g, p in self.planes():
                with self.subTest(pagina=nombre, grupo=g, plan=p['id']):
                    self.assertIn(pesos(p['precio']) if p['precio'] else 'A cotizar', html)
            self.assertIn(pesos(SENTINEL['personas']['instalacion']), html)
            self.assertIn(pesos(SENTINEL['personas']['equipo_extra']), html)

    def test_ya_no_se_publica_soporte_ti_desde_25_mil(self):
        # Convivía con planes de $24.990 por equipo y ofrecía más por menos.
        for nombre in ('precios', 'consultoria'):
            html = self.client.get(reverse(nombre), secure=True).content.decode()
            self.assertNotIn('desde $25.000', html)
            self.assertNotIn('>$25.000<', html)

    def test_cada_plan_lleva_al_contacto_con_su_nombre(self):
        html = self.client.get(reverse('sentinel'), secure=True).content.decode()
        for g, p in self.planes():
            asunto = str(p['asunto'])
            self.assertIn('?asunto=' + quote(asunto), html)
            # «Cotización» hace que el formulario conserve el asunto y «soporte» marca Soporte TI
            self.assertTrue(asunto.startswith('Cotización') and 'soporte' in asunto and len(asunto) <= 150)

    def test_el_video_de_la_pagina_se_reproduce(self):
        """Se revisa el archivo que la página pide de verdad, no uno con nombre fijo."""
        for ruta in ('/sentinel-xo/', '/en/sentinel-xo/'):
            html = self.client.get(ruta, secure=True).content.decode()
            video = re.search(r'<video.*?</video>', html, re.S).group()
            archivos = re.findall(r'<source src="([^"]+)"', video)
            self.assertEqual(len(archivos), 2, ruta)
            self.assertIn(f'"contentUrl": "https://perseustechnology.dev{archivos[-1]}"', html)
            for archivo in archivos:
                r = self.client.get(archivo, secure=True)
                self.assertEqual((r.status_code, r['Content-Type']), (200, 'video/mp4'), archivo)
                # iPhone pide el video por partes
                parte = self.client.get(archivo, secure=True, HTTP_RANGE='bytes=0-1')
                self.assertEqual(parte.status_code, 206, archivo)
            tapa = re.search(r'poster="([^"]+)"', video).group(1)
            self.assertEqual(self.client.get(tapa, secure=True).status_code, 200, tapa)

    def test_ningun_archivo_supera_lo_que_entrega_vercel(self):
        # Vercel responde error 500 si un archivo pesa más de 4,5 MB: en la página se ve como un video o imagen rota.
        pesados = [f'{f.name}: {f.stat().st_size / 1e6:.1f} MB' for f in (settings.BASE_DIR / 'core/static').rglob('*')
                   if f.is_file() and f.stat().st_size > 4_300_000]
        self.assertEqual(pesados, [])

    def test_en_ingles_los_miles_van_con_coma_y_no_queda_espanol(self):
        html = self.client.get('/en/sentinel-xo/', secure=True).content.decode()
        self.assertIn('$24,990', html)
        self.assertNotIn('$24.990', html)
        self.assertIn('What it doesn', html)
        self.assertNotIn('Lo que no hace', html)

    def test_la_portada_de_sentinel_dice_el_precio_completo(self):
        """«Desde» y el monto van juntos, con la instalación a la vista. En inglés dice CLP: «$9,990» solo se leería como dólares."""
        for ruta, partes in (('/sentinel-xo/', ('<span>Desde</span> <b>$9.990</b> <span>al mes</span>', 'Instalación aparte: $25.000.')),
                             ('/en/sentinel-xo/', ('<span>From</span> <b>$9,990</b> <span>CLP a month</span>', 'Installation is separate: $25,000 CLP.'))):
            portada = re.search(r'<section class="p-xo".*?</section>', self.client.get(ruta, secure=True).content.decode(), re.S).group()
            for parte in partes:
                self.assertIn(parte, portada)
            for estado in ('calma', 'atencion', 'critico'):
                foto = re.search(r'data-%s="([^"]+)"' % estado, portada).group(1)
                self.assertEqual(self.client.get(foto, secure=True).status_code, 200, foto)

    def test_datos_para_buscadores_son_json_valido(self):
        for ruta in ('/sentinel-xo/', '/precios/', '/en/sentinel-xo/', '/en/precios/'):
            html = self.client.get(ruta, secure=True).content.decode()
            bloques = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
            self.assertEqual(len(bloques), 2, ruta)
            for b in bloques:
                json.loads(b)


class PromesasTests(TestCase):
    def test_no_se_promete_soporte_24_7_ni_una_certificacion_que_no_hay(self):
        """La ayuda se coordina con el cliente y no hay certificación ISO 27001: ninguna página puede decir lo contrario."""
        rutas = re.findall(r'<loc>https?://[^/]+(/.*?)</loc>', self.client.get('/sitemap.xml', secure=True).content.decode())
        self.assertGreater(len(rutas), 15)
        for ruta in rutas:
            html = self.client.get(ruta, secure=True).content.decode()
            for frase in ('24/7', '27001'):
                self.assertNotIn(frase, html, ruta)
        demos = (settings.BASE_DIR / 'core/static/core/js/perseus-live.js').read_text(encoding='utf-8')
        self.assertNotIn('24/7', demos)


class SeguridadSentinelTests(TestCase):
    """/sentinel-xo/seguridad/ promete cosas: tiene que decir lo mismo que los términos y no contar de más."""

    def setUp(self):
        activate('es')
        self.addCleanup(activate, 'es')
        self.html = self.client.get(reverse('sentinel_seguridad'), secure=True).content.decode()

    def test_dice_lo_mismo_que_los_terminos(self):
        for dato in ('30 días', '90 días', '13 meses', 'dentro de 30 días', 'hasta 7 días', 'TCP 443', 'sentinel.perseustechnology.dev',
                     'speed.cloudflare.com', 'velocidad.perseustechnology.dev', 'mediciones de velocidad', 'Cuando se pide',
                     'Cloudflare', 'Resend', 'Anthropic', 'Telegram', 'Sentry', 'Microsoft 365', SENTINEL_TERMINOS):
            self.assertIn(dato, self.html)

    def test_no_promete_certificaciones_ni_publica_detalles_de_instalacion(self):
        texto = self.html.lower()
        for prohibido in ('27001', '24/7', '/silent', '/token', 'sha-256', 'smartscreen', 'firma de código', 'programdata', 'pawnio'):
            self.assertNotIn(prohibido, texto)

    def test_la_ficha_se_pide_por_el_formulario_como_soporte(self):
        self.assertIn('?asunto=' + quote('Soporte: ficha técnica de Sentinel XO') + '&amp;mensaje=' + quote('Hola, quiero la ficha técnica de Sentinel XO.'), self.html)
        r = self.client.get(reverse('contacto'), {'asunto': 'Soporte: ficha', 'mensaje': 'Hola, quiero la ficha técnica'}, secure=True)
        self.assertContains(r, 'mensaje="Hola, quiero la ficha técnica"')

    def test_se_llega_desde_sentinel_privacidad_y_el_mapa_del_sitio(self):
        url = reverse('sentinel_seguridad')
        for nombre in ('sentinel', 'privacidad'):
            self.assertContains(self.client.get(reverse(nombre), secure=True), 'href="%s"' % url)
        self.assertContains(self.client.get('/sitemap.xml', secure=True), url)

    def test_en_ingles_no_queda_espanol(self):
        html = self.client.get('/en/sentinel-xo/seguridad/', secure=True).content.decode()
        self.assertIn('It never reads this', html)
        self.assertIn('28 December 2026', html)
        self.assertIn('>On request</dt>', html)
        for resto in ('Quién', 'Cuánto', 'Tus archivos', 'días', 'computador', 'Respaldos'):
            self.assertNotIn(resto, html)


@override_settings(SENTINEL_REVIEWS_KEY='clave-de-prueba')
class OpinionesTests(TestCase):
    """Las opiniones solo entran firmadas por Sentinel, y la sección no existe si no hay ninguna."""
    ID = '5b0f0f1e-7a63-4c1a-9a53-2f6f0f6c1c11'

    def setUp(self):
        activate('es')
        self.addCleanup(activate, 'es')

    def mandar(self, clave='clave-de-prueba', **datos):
        cuerpo = json.dumps({'accion': 'mostrar', 'id': self.ID, 'texto': 'Me avisan <antes> de que falle', 'firma': 'Logística Ejemplo',
                             'desde': '2027-01-01', 'hora': int(time.time()), **datos}).encode()
        firma = hmac.new(clave.encode(), cuerpo, hashlib.sha256).hexdigest()
        return self.client.post('/api/opiniones/', cuerpo, content_type='application/json', headers={'X-Firma': firma}, secure=True).status_code

    def pagina(self, prefijo=''):
        return self.client.get(prefijo + '/sentinel-xo/', secure=True).content.decode()

    def test_sin_opiniones_no_hay_seccion(self):
        self.assertNotIn('id="opiniones"', self.pagina())

    def test_se_muestra_se_cambia_y_se_quita(self):
        self.assertEqual(self.mandar(), 200)
        html = self.pagina()
        self.assertIn('Me avisan &lt;antes&gt; de que falle', html)
        self.assertIn('Lo que dice quien lo usa', html)
        self.assertIn('Cliente desde enero de 2027', html)
        self.assertIn('Client since January 2027', self.pagina('/en'))
        self.assertEqual(self.mandar(texto='Otra cosa'), 200)
        self.assertEqual(Opinion.objects.get().texto, 'Otra cosa')
        self.assertEqual(self.mandar(accion='quitar'), 200)
        self.assertEqual(self.mandar(accion='quitar'), 200)              # quitar dos veces no es un error
        self.assertNotIn('id="opiniones"', self.pagina())

    def test_solo_salen_las_tres_ultimas(self):
        for n in range(5):
            self.assertEqual(self.mandar(id=self.ID[:-1] + str(n), texto=f'Opinión número {n}'), 200)
        html = self.pagina()
        self.assertEqual([n for n in range(5) if f'Opinión número {n}' in html], [2, 3, 4])
        self.assertLess(html.index('número 4'), html.index('número 3'))
        self.assertIn('Nosotros elegimos cuáles se muestran', html)

    def test_sin_la_firma_no_entra_nada(self):
        self.assertEqual(self.mandar(clave='otra'), 403)
        self.assertEqual(self.mandar(hora=int(time.time()) - 3600), 403)   # un mensaje viejo copiado
        self.assertEqual(self.mandar(texto=' '), 400)
        self.assertEqual(self.mandar(id='no-es-un-id'), 400)
        self.assertEqual(self.mandar(accion='borrar-todo'), 400)
        self.assertEqual(self.client.post('/api/opiniones/', b'{}', content_type='application/json', secure=True).status_code, 403)
        self.assertEqual(self.client.get('/api/opiniones/', secure=True).status_code, 405)
        with override_settings(SENTINEL_REVIEWS_KEY=''):
            self.assertEqual(self.mandar(clave=''), 503)
        self.assertFalse(Opinion.objects.exists())


class IpClienteTests(TestCase):
    def test_prioriza_x_real_ip(self):
        req = mock.Mock(META={'HTTP_X_REAL_IP': '9.9.9.9', 'HTTP_X_FORWARDED_FOR': '1.1.1.1, 2.2.2.2', 'REMOTE_ADDR': '10.0.0.1'})
        self.assertEqual(ip_cliente(req), '9.9.9.9')

    def test_usa_la_ultima_de_x_forwarded_for(self):
        req = mock.Mock(META={'HTTP_X_FORWARDED_FOR': '1.1.1.1, 2.2.2.2', 'REMOTE_ADDR': '10.0.0.1'})
        self.assertEqual(ip_cliente(req), '2.2.2.2')


class AdminFuerzaBrutaTests(TestCase):
    def test_bloquea_tras_5_intentos_fallidos(self):
        from django.contrib.auth.models import User
        User.objects.create_superuser('carlos', 'c@x.cl', 'una-clave-larga-y-segura')
        url = reverse('admin:login')
        for _ in range(5):
            self.client.post(url, {'username': 'carlos', 'password': 'mala'}, HTTP_X_REAL_IP='5.5.5.5', secure=True)
        r = self.client.post(url, {'username': 'carlos', 'password': 'una-clave-larga-y-segura'}, HTTP_X_REAL_IP='5.5.5.5', secure=True)
        self.assertEqual(r.status_code, 429)
        # Desde otra IP el dueño sigue pudiendo entrar (el bloqueo es usuario + IP)
        r = self.client.post(url, {'username': 'carlos', 'password': 'una-clave-larga-y-segura'}, HTTP_X_REAL_IP='6.6.6.6', secure=True)
        self.assertEqual(r.status_code, 302)
