import threading

import pytest
from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.db import connection
from django.urls import reverse

from apps.auditoria.contexto import usuario_actual
from apps.auditoria.models import RegistroAuditoria
from apps.core.models import Entidad, Secuencia, Usuario


@pytest.fixture
def demo(db):
    call_command("crear_demo")
    return {
        "centro": Entidad.objects.get(codigo="CS01"),
        "umt": Entidad.objects.get(codigo="UMT01"),
        "u_centro": Usuario.objects.get(username="centro"),
        "u_umt": Usuario.objects.get(username="umt"),
    }


def test_demo_es_idempotente(demo):
    call_command("crear_demo")
    assert Entidad.objects.count() == 2
    assert Usuario.objects.count() == 3


def test_crear_y_modificar_queda_auditado_con_usuario(demo):
    token = usuario_actual.set(demo["u_centro"])
    try:
        e = Entidad.objects.create(codigo="H01", nombre="Hospital X", tipo="hospital", sector="privado")
        e.nombre = "Hospital Y"
        e.save()
    finally:
        usuario_actual.reset(token)
    registros = RegistroAuditoria.objects.filter(modelo="core.Entidad", objeto_id=str(e.pk)).order_by("id")
    assert [r.accion for r in registros] == ["crear", "modificar"]
    assert registros[1].usuario_texto == "centro"
    assert registros[1].cambios == {"nombre": ["Hospital X", "Hospital Y"]}


def test_guardar_sin_cambios_no_genera_registro(demo):
    antes = RegistroAuditoria.objects.count()
    demo["centro"].save()
    assert RegistroAuditoria.objects.count() == antes


def test_la_contrasena_nunca_se_guarda_en_la_auditoria(demo):
    u = demo["u_umt"]
    u.set_password("otra-clave-123")
    u.save()
    for r in RegistroAuditoria.objects.filter(modelo="core.Usuario"):
        assert "password" not in r.cambios


def test_auditoria_es_inalterable(demo):
    r = RegistroAuditoria.objects.first()
    with pytest.raises(PermissionDenied):
        r.save()
    with pytest.raises(PermissionDenied):
        r.delete()


def test_cada_usuario_ve_solo_su_entidad(demo, client):
    client.force_login(demo["u_umt"])
    Entidad.objects.create(codigo="H02", nombre="Otro", tipo="hospital", sector="publico")
    visibles = RegistroAuditoria.objects.para_usuario(demo["u_umt"])
    assert visibles.exists()
    assert set(visibles.values_list("entidad_id", flat=True)) == {demo["umt"].pk}


def test_ingreso_y_fallo_quedan_registrados(demo, client):
    assert client.login(username="centro", password="demo1234")
    assert not client.login(username="centro", password="mala")
    acciones = set(RegistroAuditoria.objects.filter(usuario_texto="centro").values_list("accion", flat=True))
    assert {"ingreso", "ingreso_fallido"} <= acciones


def test_pantallas_requieren_ingreso_y_muestran_menu(demo, client):
    assert client.get(reverse("inicio")).status_code == 302
    client.force_login(demo["u_centro"])
    html = client.get(reverse("inicio")).content.decode()
    assert "Donantes" in html
    assert ">Administración</a>" not in html  # el menú solo aparece a administradores
    assert client.get(reverse("auditoria:lista")).status_code == 200
    sub = client.get(reverse("submenu", args=["donantes", 0])).content.decode()
    assert 'aria-label="Submenú de Donantes"' in sub
    assert "Buscar al donante" in sub


def test_auditoria_filtra_por_htmx(demo, client):
    client.force_login(demo["u_centro"])
    r = client.get(reverse("auditoria:lista"), {"accion": "crear"}, HTTP_HX_REQUEST="true")
    assert r.status_code == 200
    assert "<html" not in r.content.decode()


def test_numeracion_correlativa(demo):
    primero = Secuencia.tomar_numero(demo["centro"], "donacion")
    segundo = Secuencia.tomar_numero(demo["centro"], "donacion")
    assert primero.startswith("D") and len(primero) == 8
    assert int(segundo[1:]) == int(primero[1:]) + 1


@pytest.mark.django_db(transaction=True)
def test_numeracion_sin_repetir_con_usuarios_simultaneos():
    call_command("crear_demo")
    centro = Entidad.objects.get(codigo="CS01")
    numeros, errores = [], []

    def tomar():
        try:
            for _ in range(10):
                numeros.append(Secuencia.tomar_numero(centro, "donacion"))
        except Exception as e:  # pragma: no cover
            errores.append(e)
        finally:
            connection.close()

    hilos = [threading.Thread(target=tomar) for _ in range(5)]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()
    assert not errores
    assert len(numeros) == 50 and len(set(numeros)) == 50
