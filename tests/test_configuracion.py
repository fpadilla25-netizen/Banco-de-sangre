import pytest
from django.core.management import call_command
from django.urls import reverse

from apps.auditoria.models import RegistroAuditoria
from apps.configuracion.models import Catalogo, Parametro
from apps.core.menu import MODULOS
from apps.core.models import Entidad, Perfil, Usuario


@pytest.fixture
def demo(db):
    call_command("crear_demo")
    return {
        "centro": Entidad.objects.get(codigo="CS01"),
        "umt": Entidad.objects.get(codigo="UMT01"),
        "admin": Usuario.objects.get(username="admin"),
        "u_centro": Usuario.objects.get(username="centro"),
    }


@pytest.fixture
def admin_entidad(demo):
    u = Usuario.objects.create_user("jefe", password="x-clave-123", entidad=demo["umt"])
    u.groups.add(Perfil.objects.get(tipo_funcional="administrador"))
    return u


def test_usuario_sin_perfil_administrador_no_configura(demo, client):
    client.force_login(demo["u_centro"])
    assert client.get(reverse("configuracion:panel")).status_code == 403
    assert client.get(reverse("configuracion:parametros")).status_code == 403


def test_todas_las_pantallas_de_configuracion_cargan(demo, client):
    client.force_login(demo["admin"])
    for nombre in ["panel", "entidades", "usuarios", "perfiles", "secuencias", "parametros", "catalogos",
                   "entidades_nuevo", "usuarios_nuevo", "perfiles_nuevo", "secuencias_nuevo", "catalogos_nuevo"]:
        assert client.get(reverse(f"configuracion:{nombre}")).status_code == 200, nombre


def test_catalogos_iniciales(demo):
    codigos = set(Catalogo.objects.values_list("codigo", flat=True))
    assert {"tipo_documento", "identidad_genero", "pueblo_originario", "pais", "prevision", "tipo_atencion"} <= codigos
    assert Catalogo.objects.get(codigo="pueblo_originario").elementos.count() == 13


def test_parametro_cambiado_queda_auditado_y_aplica(demo, client):
    client.force_login(demo["admin"])
    assert Parametro.obtener(demo["umt"], "validez_muestra_horas") == 72
    from apps.configuracion.forms import ParametrosForm
    datos = {k: v.initial for k, v in ParametrosForm().fields.items()}
    datos = {k: v for k, v in datos.items() if v is not False}
    datos.update({"validez_muestra_horas": 48, "pulsera": "on", "entidad": demo["umt"].pk})
    r = client.post(reverse("configuracion:parametros"), datos)
    assert r.status_code == 302
    assert Parametro.obtener(demo["umt"], "validez_muestra_horas") == 48
    assert Parametro.obtener(demo["umt"], "pulsera") is True
    assert Parametro.obtener(demo["centro"], "validez_muestra_horas") == 72
    assert RegistroAuditoria.objects.filter(modelo="configuracion.Parametro", usuario_texto="admin").count() == 2


def test_admin_de_entidad_solo_ve_y_crea_en_su_entidad(demo, admin_entidad, client):
    client.force_login(admin_entidad)
    html = client.get(reverse("configuracion:usuarios")).content.decode()
    assert "umt" in html and "centro" not in html
    assert client.get(reverse("configuracion:entidades_nuevo")).status_code == 302
    r = client.post(reverse("configuracion:usuarios_nuevo"), {
        "username": "tecnico1", "first_name": "Ana", "entidad": demo["centro"].pk, "is_active": "on",
        "clave": "clave-segura-1", "perfiles": [Perfil.objects.get(tipo_funcional="tecnico").pk],
    })
    assert r.status_code == 200 and not Usuario.objects.filter(username="tecnico1").exists()
    r = client.post(reverse("configuracion:usuarios_nuevo"), {
        "username": "tecnico1", "first_name": "Ana", "entidad": demo["umt"].pk, "is_active": "on",
        "clave": "clave-segura-1", "perfiles": [Perfil.objects.get(tipo_funcional="tecnico").pk],
    })
    assert r.status_code == 302
    nuevo = Usuario.objects.get(username="tecnico1")
    assert nuevo.check_password("clave-segura-1") and nuevo.entidad == demo["umt"]
    assert RegistroAuditoria.objects.filter(modelo="core.Usuario", objeto_id=str(nuevo.pk), usuario_texto="jefe").exists()


def test_elemento_de_catalogo_se_agrega(demo, client):
    client.force_login(demo["admin"])
    cat = Catalogo.objects.get(codigo="pais")
    r = client.post(reverse("configuracion:elementos_nuevo", args=[cat.pk]), {"codigo": "IT", "nombre": "Italia", "orden": 50, "activo": "on"})
    assert r.status_code == 302 and cat.elementos.filter(codigo="IT").exists()


def test_cada_submenu_muestra_sus_procesos(demo, client):
    client.force_login(demo["u_centro"])
    for m in MODULOS:
        for i, sub in enumerate(m["sub"]):
            if sub["url"] or sub.get("requiere"):
                continue
            r = client.get(reverse("submenu", args=[m["clave"], i]))
            assert r.status_code == 200
            assert sub["procesos"][0][0] in r.content.decode()


def test_control_de_calidad_solo_aparece_si_esta_habilitado(demo, client):
    from apps.core.menu import MODULOS

    unidades = next(m for m in MODULOS if m["clave"] == "unidades")
    idx = next(i for i, x in enumerate(unidades["sub"]) if x["titulo"] == "Control de calidad")
    url = reverse("submenu", args=["unidades", idx])
    client.force_login(demo["u_centro"])
    assert "Control de calidad" not in client.get(reverse("submenu", args=["unidades", 0])).content.decode()
    assert client.get(url).status_code == 404
    Parametro.objects.create(entidad=demo["centro"], clave="control_calidad", valor=True)
    assert "Control de calidad" in client.get(reverse("submenu", args=["unidades", 0])).content.decode()
    assert client.get(url).status_code == 200
