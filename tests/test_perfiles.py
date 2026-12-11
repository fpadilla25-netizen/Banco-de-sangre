import pytest
from django.core.management import call_command

from apps.core.menu import todas_las_claves
from apps.core.models import Entidad, Perfil, Usuario
from apps.configuracion.forms import UsuarioForm


@pytest.fixture
def demo(db):
    call_command("crear_demo")


def _entrar(client, usuario):
    client.force_login(Usuario.objects.get(username=usuario))


def test_umt_no_ve_donantes_ni_analitica(client, demo):
    _entrar(client, "umt")
    html = client.get("/").content.decode()
    assert ">Pacientes</a>" in html and ">Stock</a>" in html
    assert ">Donantes</a>" not in html and ">Analítica</a>" not in html


def test_opcion_restringida_no_se_abre_por_enlace(client, demo):
    _entrar(client, "umt")
    assert client.get("/modulo/donantes/0/").status_code == 404
    assert client.get("/modulo/stock/0/").status_code == 200


def test_centro_ve_vista_previa(client, demo):
    _entrar(client, "centro")
    r = client.get("/modulo/analitica/0/")
    assert r.status_code == 200
    assert "Vista previa con datos de ejemplo" in r.content.decode()
    assert client.get("/modulo/pacientes/0/").status_code == 404


def test_opcion_sin_modulo_se_descarta(client, demo):
    admin = Usuario.objects.get(username="admin")
    client.force_login(admin)
    umt = Entidad.objects.get(codigo="UMT01")
    r = client.post("/configuracion/perfiles/nuevo/", {
        "nombre": "Enfermería", "entidad": umt.pk, "tipo_funcional": "tecnico", "descripcion": "",
        "acceso": ["pacientes", "pacientes/muestras", "donantes/registro-de-donacion"],
    })
    assert r.status_code == 302
    p = Perfil.objects.get(entidad=umt, nombre="Enfermería")
    assert p.accesos == ["pacientes", "pacientes/muestras"]
    assert p.name == "UMT01 · Enfermería"


def test_mismo_nombre_en_dos_centros(demo):
    for codigo in ("CS01", "UMT01"):
        Perfil.objects.create(entidad=Entidad.objects.get(codigo=codigo), nombre="Jefatura", tipo_funcional="profesional")
    assert Perfil.objects.filter(nombre="Jefatura").count() == 2


def test_no_asignar_perfil_de_otro_centro(demo):
    centro = Entidad.objects.get(codigo="CS01")
    ajeno = Perfil.objects.get(nombre="TM UMT")
    form = UsuarioForm(data={"username": "x", "entidad": centro.pk, "is_active": True, "clave": "clave-segura-1", "perfiles": [ajeno.pk]})
    assert not form.is_valid()
    assert "perfiles" in form.errors


def test_administrador_ve_todo(demo):
    from apps.core.accesos import claves_permitidas

    u = Usuario.objects.create(username="jefe", entidad=Entidad.objects.get(codigo="UMT01"))
    u.groups.add(Perfil.objects.get(entidad=None, tipo_funcional="administrador"))
    assert claves_permitidas(u) is None
    assert "stock/existencias" in todas_las_claves()


PNG_1x1 = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082"
)


def test_firma_del_usuario(client, demo):
    from django.core.files.uploadedfile import SimpleUploadedFile

    from apps.auditoria.models import RegistroAuditoria

    client.force_login(Usuario.objects.get(username="admin"))
    u = Usuario.objects.get(username="umt")
    datos = {"username": "umt", "first_name": "Usuario UMT", "entidad": u.entidad_id, "is_active": "on",
             "perfiles": [Perfil.objects.get(nombre="TM UMT").pk]}
    r = client.post(f"/configuracion/usuarios/{u.pk}/", {**datos, "firma_archivo": SimpleUploadedFile("f.png", PNG_1x1, "image/png")})
    assert r.status_code == 302
    u.refresh_from_db()
    assert u.firma.startswith("data:image/png;base64,")
    cambio = RegistroAuditoria.objects.filter(modelo="core.Usuario", objeto_id=str(u.pk)).latest("pk").cambios
    assert cambio["firma"][1].startswith("imagen sha256:")

    r = client.post(f"/configuracion/usuarios/{u.pk}/", {**datos, "firma_archivo": SimpleUploadedFile("f.txt", b"hola", "text/plain")})
    assert r.status_code == 200 and "PNG o JPG" in r.content.decode()

    client.post(f"/configuracion/usuarios/{u.pk}/", {**datos, "quitar_firma": "on"})
    u.refresh_from_db()
    assert u.firma == ""
