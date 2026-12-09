import pytest
from django.core.management import call_command
from django.urls import reverse

from apps.auditoria.models import RegistroAuditoria
from apps.core.models import PanelUsuario, Usuario


@pytest.fixture
def demo(db):
    call_command("crear_demo")
    return {u: Usuario.objects.get(username=u) for u in ("admin", "centro", "umt")}


def test_panel_por_defecto_segun_tipo_de_centro(demo, client):
    client.force_login(demo["centro"])
    html = client.get(reverse("inicio")).content.decode()
    assert "Donantes atendidos hoy" in html and "Unidades en cuarentena" in html
    assert "Peticiones pendientes" not in html
    client.force_login(demo["umt"])
    html = client.get(reverse("inicio")).content.decode()
    assert "Peticiones pendientes" in html and "Stock disponible por grupo" in html
    assert "Donantes atendidos hoy" not in html


def test_usuario_elige_y_ordena_su_panel_y_queda_auditado(demo, client):
    client.force_login(demo["umt"])
    r = client.post(reverse("personalizar"), {"widget": ["actividad", "stock_grupo"], "orden_actividad": 2, "orden_stock_grupo": 1})
    assert r.status_code == 302
    assert PanelUsuario.claves_de(demo["umt"]) == ["stock_grupo", "actividad"]
    assert RegistroAuditoria.objects.filter(modelo="core.PanelUsuario", usuario_texto="umt").exists()
    html = client.get(reverse("inicio")).content.decode()
    assert html.index("Stock disponible por grupo") < html.index("Actividad reciente")


def test_restablecer_vuelve_al_panel_del_centro(demo, client):
    client.force_login(demo["centro"])
    client.post(reverse("personalizar"), {"widget": ["actividad"]})
    client.post(reverse("personalizar"), {"restablecer": "1"})
    assert "donantes_hoy" in PanelUsuario.claves_de(demo["centro"])


def test_pantalla_personalizar_carga(demo, client):
    client.force_login(demo["admin"])
    assert client.get(reverse("personalizar")).status_code == 200
    assert client.get(reverse("inicio")).status_code == 200
