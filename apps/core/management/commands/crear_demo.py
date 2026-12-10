from django.core.management.base import BaseCommand
from django.db import transaction

from apps.core.menu import todas_las_claves
from apps.core.models import Entidad, Perfil, Secuencia, Usuario

CLAVE_DEMO = "demo1234"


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

        self.stdout.write(self.style.SUCCESS(
            f"Escenario demo listo. Usuarios: admin, centro y umt (contraseña {CLAVE_DEMO}; cámbiala si no es solo para pruebas)."
        ))
