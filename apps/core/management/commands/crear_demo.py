from django.core.management.base import BaseCommand
from django.db import transaction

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
            perfiles[tipo], _ = Perfil.objects.get_or_create(name=nombre, defaults={"tipo_funcional": tipo})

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
                usuario.groups.add(perfiles[Perfil.TipoFuncional.PROFESIONAL])

        self.stdout.write(self.style.SUCCESS(
            f"Escenario demo listo. Usuarios: admin, centro y umt (contraseña {CLAVE_DEMO}; cámbiala si no es solo para pruebas)."
        ))
