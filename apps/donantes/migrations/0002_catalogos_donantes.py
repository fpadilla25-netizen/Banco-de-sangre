from django.db import migrations

# (codigo, nombre, descripcion): [(codigo, nombre, duracion_dias)]
CATALOGOS = {
    ("region", "Regiones de Chile", "Dirección del donante y del paciente."): [
        ("XV", "Arica y Parinacota", None), ("I", "Tarapacá", None), ("II", "Antofagasta", None), ("III", "Atacama", None),
        ("IV", "Coquimbo", None), ("V", "Valparaíso", None), ("RM", "Metropolitana de Santiago", None),
        ("VI", "Libertador General Bernardo O'Higgins", None), ("VII", "Maule", None), ("XVI", "Ñuble", None),
        ("VIII", "Biobío", None), ("IX", "La Araucanía", None), ("XIV", "Los Ríos", None), ("X", "Los Lagos", None),
        ("XI", "Aysén del General Carlos Ibáñez del Campo", None), ("XII", "Magallanes y de la Antártica Chilena", None),
        ("EXT", "Extranjero", None),
    ],
    ("tipo_aferesis", "Tipos de aféresis", "Clase de donación por aféresis y los productos que genera."): [
        ("PLQ", "Plaquetoféresis", None), ("PLQ2", "Plaquetoféresis doble", None), ("PLA", "Plasmaféresis", None),
        ("ERI", "Eritroaféresis (doble glóbulos rojos)", None), ("MUL", "Aféresis multicomponente", None),
        ("GRA", "Granulocitoféresis", None),
    ],
    ("causa_rechazo", "Causas de rechazo de donantes", "Rechazos del cuestionario o del examen médico. Duración en días; vacía = permanente."): [
        ("HB", "Hemoglobina bajo el mínimo", 90), ("PESO", "Peso bajo el mínimo", None), ("PA", "Presión arterial fuera de rango", 1),
        ("PULSO", "Pulso fuera de rango", 1), ("TEMP", "Temperatura elevada", 14), ("TATU", "Tatuaje o piercing reciente", 180),
        ("CONDUCTA", "Conducta de riesgo reciente", 180), ("MEDIC", "Medicamento que impide donar", 30),
        ("INFEC", "Infección reciente", 14), ("CIRUG", "Cirugía reciente", 180), ("EMBAR", "Embarazo o parto reciente", 180),
        ("VIAJE", "Viaje a zona de riesgo", 30), ("REACT", "Resultado reactivo confirmado", None),
        ("CRONICA", "Enfermedad crónica que impide donar", None), ("OTRA", "Otra causa", 30),
    ],
    ("tipo_bolsa", "Bolsas y kits de extracción", "Tipo y marca; el lote se registra en cada extracción."): [
        ("Q-TB", "Cuádruple top-bottom", None), ("T-TT", "Triple top-top", None), ("D", "Doble", None),
        ("KIT-PLQ", "Kit de aféresis de plaquetas", None), ("KIT-PLA", "Kit de plasmaféresis", None),
    ],
    ("reaccion_donante", "Reacciones adversas del donante", "Clasificación para REM A25 A.3. Editable."): [
        ("VV", "Reacción vasovagal sin pérdida de conciencia", None), ("VVPC", "Reacción vasovagal con pérdida de conciencia", None),
        ("HEMA", "Hematoma", None), ("ART", "Punción arterial", None), ("NERV", "Lesión o irritación nerviosa", None),
        ("CIT", "Reacción al citrato (aféresis)", None), ("ALER", "Reacción alérgica", None), ("OTRA", "Otra reacción", None),
    ],
}


def crear(apps, schema_editor):
    Catalogo = apps.get_model("configuracion", "Catalogo")
    Elemento = apps.get_model("configuracion", "ElementoCatalogo")
    for (codigo, nombre, descripcion), elementos in CATALOGOS.items():
        cat, _ = Catalogo.objects.get_or_create(codigo=codigo, defaults={"nombre": nombre, "descripcion": descripcion})
        for orden, (cod, nom, dias) in enumerate(elementos, start=1):
            Elemento.objects.get_or_create(catalogo=cat, codigo=cod, defaults={"nombre": nom, "orden": orden, "duracion_dias": dias})


class Migration(migrations.Migration):
    dependencies = [("donantes", "0001_initial"), ("configuracion", "0003_elementocatalogo_duracion_dias")]
    operations = [migrations.RunPython(crear, migrations.RunPython.noop)]
