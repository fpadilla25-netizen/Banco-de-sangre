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
    r = client.get("/modulo/donantes/0/")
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
