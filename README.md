# Banco de Sangre

Sistema de gestión de banco de sangre: un solo sistema que sigue cada bolsa de sangre desde la donación hasta la transfusión al paciente, con trazabilidad completa.

Módulos: Contacto, Donantes, Analítica, Gestión de unidades, Stock, Distribución y Pacientes, más Administración y Reportes.

📄 Propuesta de requisitos, módulos, pantallas y arquitectura: [docs/PROPUESTA.md](docs/PROPUESTA.md)

_Estado: en diseño. Aún no hay código._


## Levantar el sistema en tu PC (Windows)

Requisitos: WSL2, Docker Desktop (abierto y con "Engine running") y Git.

```powershell
git clone https://github.com/fpadilla25-netizen/Banco-de-sangre.git
cd Banco-de-sangre
docker compose up --build
```

Luego abre http://localhost:8000 e ingresa con `centro`, `umt` o `admin` (contraseña `demo1234`, solo para pruebas).

- La primera vez crea las tablas y el escenario demo: 2 centros (Centro de Sangre Demo y UMT Hospital Demo), perfiles y usuarios.
- Para detenerlo: `Ctrl+C`, o `docker compose down`.
- Pruebas automáticas: `docker compose run --rm web pytest -q`.
