from django.core.management.base import BaseCommand
from django.db import transaction

from apps.core.menu import todas_las_claves
from apps.core.models import Entidad, Perfil, Secuencia, Usuario

CLAVE_DEMO = "demo1234"
CORRECCION_RUN_DEMO = {"15234567-8": "15234567-4", "19876543-2": "19876543-0", "7654321-K": "7654321-6", "10987654-3": "10987654-2"}


class Command(BaseCommand):
    help = "Crea el escenario de prueba: 2 centros (centro de sangre y UMT), perfiles y usuarios. Se puede correr varias veces."

    @transaction.atomic
    def handle(self, *args, **opciones):
        centro, _ = Entidad.objects.get_or_create(
            codigo="CS01",
            defaults={"nombre": "Centro de Sangre Demo", "tipo": Entidad.Tipo.CENTRO_SANGRE, "sector": Entidad.Sector.PUBLICO},
        )
        umt, _ = Entidad.objects.get_or_create(
            codigo="UMT01",
            defaults={"nombre": "UMT Hospital Demo", "tipo": Entidad.Tipo.UMT, "sector": Entidad.Sector.PUBLICO},
        )
        perfiles = {}
        for tipo, nombre in Perfil.TipoFuncional.choices:
            perfiles[tipo] = Perfil.objects.filter(entidad=None, nombre=nombre).first() or Perfil.objects.create(
                nombre=nombre, tipo_funcional=tipo, accesos=todas_las_claves())

        # Perfiles propios de cada centro: qué módulos ve y qué opciones usa cada uno.
        tm_centro, nuevo_centro = Perfil.objects.get_or_create(entidad=centro, nombre="TM Centro de Sangre", defaults={
            "tipo_funcional": Perfil.TipoFuncional.PROFESIONAL,
            "accesos": [c for c in todas_las_claves() if not c.startswith("pacientes")],
        })
        tm_umt, nuevo_umt = Perfil.objects.get_or_create(entidad=umt, nombre="TM UMT", defaults={
            "tipo_funcional": Perfil.TipoFuncional.PROFESIONAL,
            "accesos": [c for c in todas_las_claves() if c.split("/")[0] in ("unidades", "stock", "distribucion", "pacientes", "datos")
                        and c not in ("unidades/control-de-calidad", "datos/rem")],
        })

        for entidad, tipo, prefijo in [
            (centro, Secuencia.Tipo.DONACION, "D"),
            (centro, Secuencia.Tipo.DESPACHO, "G"),
            (umt, Secuencia.Tipo.PETICION, "P"),
            (umt, Secuencia.Tipo.MUESTRA, "M"),
        ]:
            Secuencia.objects.get_or_create(entidad=entidad, tipo=tipo, defaults={"prefijo": prefijo})

        if not Usuario.objects.filter(username="admin").exists():
            Usuario.objects.create_superuser("admin", password=CLAVE_DEMO, first_name="Administrador")
        for username, nombre, entidad in [("centro", "Usuario Centro", centro), ("umt", "Usuario UMT", umt)]:
            usuario, creado = Usuario.objects.get_or_create(username=username, defaults={"first_name": nombre, "entidad": entidad})
            if creado:
                usuario.set_password(CLAVE_DEMO)
                usuario.save()
        # Los usuarios demo pasan a su perfil de centro la primera vez que este se crea.
        for username, perfil, recien in [("centro", tm_centro, nuevo_centro), ("umt", tm_umt, nuevo_umt)]:
            usuario = Usuario.objects.get(username=username)
            if recien or not usuario.groups.exists():
                usuario.groups.set([perfil])

        self._donantes_demo(centro)
        self._pacientes_demo(umt)

        self.stdout.write(self.style.SUCCESS(
            f"Escenario demo listo. Usuarios: admin, centro y umt (contraseña {CLAVE_DEMO}; cámbiala si no es solo para pruebas)."
        ))

    def _donantes_demo(self, centro):
        """Tres donantes de ejemplo con historial, para probar búsqueda y reglas."""
        from datetime import date, datetime, timedelta

        from django.utils import timezone

        from apps.configuracion.models import ElementoCatalogo
        from apps.donantes.models import Asistencia, Donante

        def el(cat, cod):
            return ElementoCatalogo.objects.get(catalogo__codigo=cat, codigo=cod)

        tecnico = Usuario.objects.get(username="centro")
        # Versiones anteriores de la demo usaron RUN con dígito verificador inválido: se corrigen en su lugar.
        from apps.pacientes.models import Paciente
        for modelo in (Donante, Paciente):
            for viejo, nuevo in CORRECCION_RUN_DEMO.items():
                if not modelo.objects.filter(numero_documento=nuevo).exists():
                    modelo.objects.filter(numero_documento=viejo).update(numero_documento=nuevo)
        ejemplos = [
            ("15234567-4", "María José", "González", "Rojas", date(1990, 4, 12), "M", "M", "MAP", "O−",
             "Av. Pedro de Valdivia 1250, depto. 402", "Concepción", "VIII", "+56 9 8765 4321", "maria.gonzalez@ejemplo.cl",
             [(240, "donada"), (130, "rechazada")]),
            ("12345678-5", "Juan Carlos", "Pérez", "Soto", date(1984, 9, 3), "H", "H", "NIN", "O+",
             "Los Carrera 455", "Talcahuano", "VIII", "+56 9 1234 5678", "", [(60, "donada")]),
            ("19876543-0", "Camila", "Rojas", "Tapia", date(2001, 1, 22), "H", "MT", "NIN", "",
             "Freire 820", "Concepción", "VIII", "+56 9 5555 0101", "camila.rojas@ejemplo.cl", []),
        ]
        for (run, nom, ap, am, nac, sexo, ident, pueblo, grupo, dirc, comuna, region, cel, correo, historia) in ejemplos:
            if Donante.objects.filter(numero_documento=run).exists():
                continue
            d = Donante.objects.create(
                entidad_registro=centro, tipo_documento=el("tipo_documento", "RUN"), numero_documento=run,
                nombres=nom, apellido_paterno=ap, apellido_materno=am, fecha_nacimiento=nac, sexo=sexo,
                identidad_genero=el("identidad_genero", ident), pueblo_originario=el("pueblo_originario", pueblo),
                pais_nacimiento=el("pais", "CL"), direccion=dirc, comuna=comuna, region=el("region", region),
                celular=cel, correo=correo, acepta_whatsapp=True, acepta_correo=bool(correo), grupo=grupo,
            )
            for i, (dias, estado) in enumerate(historia):
                llegada = timezone.make_aware(datetime.combine(date.today() - timedelta(days=dias), datetime.min.time()).replace(hour=10))
                a = Asistencia(entidad=centro, donante=d, llegada=llegada, atendido_por=tecnico, estado=estado,
                               consejeria_vih=True, cuestionario_ok=True)
                if estado == "donada":
                    a.numero_donacion = Secuencia.tomar_numero(centro, Secuencia.Tipo.DONACION)
                    a.bolsa, a.lote_bolsa, a.volumen_ml, a.brazo = el("tipo_bolsa", "Q-TB"), "24K118", 450, "izq"
                    a.inicio_extraccion = llegada + timedelta(minutes=30)
                    a.peso, a.pas, a.pad, a.pulso, a.temperatura, a.hemoglobina = 64, 118, 76, 72, 36.5, 13.4
                else:
                    a.peso, a.pas, a.pad, a.pulso, a.temperatura, a.hemoglobina = 64, 118, 76, 72, 36.5, 11.9
                    a.causa_rechazo = el("causa_rechazo", "HB")
                    a.rechazo_hasta = (llegada + timedelta(days=90)).date()
                    a.rechazo_detalle = "Hemoglobina 11,9 g/dL"
                a.save()

    def _pacientes_demo(self, umt):
        """Pacientes de ejemplo para la donación de reposición (la UMT completa viene en la etapa 5)."""
        from datetime import date

        from apps.configuracion.models import ElementoCatalogo
        from apps.pacientes.models import Paciente

        run = ElementoCatalogo.objects.get(catalogo__codigo="tipo_documento", codigo="RUN")
        for numero, nombres, ap, am, nac, sexo in [
            ("7654321-6", "Rosa Elena", "Muñoz", "Vera", date(1952, 6, 2), "M"),
            ("10987654-2", "Luis Alberto", "Castro", "Fuentes", date(1968, 11, 15), "H"),
        ]:
            Paciente.objects.get_or_create(tipo_documento=run, numero_documento=numero, defaults={
                "entidad_registro": umt, "nombres": nombres, "apellido_paterno": ap, "apellido_materno": am,
                "fecha_nacimiento": nac, "sexo": sexo})
