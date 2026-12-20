# Práctica 9 · Soluciones de los tres equipos

Agentes de **DevAssist (R1)**, **InfraPilot (R2)** y **PMO Copilot (R3)** con herramientas registradas mediante `Registro` (sesión 9, ejercicio 1), modelos de argumentos Pydantic estrictos (`extra="forbid"`), confirmación humana con `PoliticaHerramientas` (sesión 8, ejercicio 4), reintentos con espera exponencial solo en operaciones idempotentes, modo degradado sin llamar al modelo, contratos de herramientas y batería de pruebas deterministas y con modelo real.

| Equipo | Agente | Contrato | Pruebas | Trazas (5 casos) |
| --- | --- | --- | --- | --- |
| R1 · DevAssist | [`e1_devassist/agente/__init__.py`](e1_devassist/agente/__init__.py) | [`contrato_herramientas.md`](e1_devassist/docs/contrato_herramientas.md) | [`test_e1_devassist.py`](e1_devassist/tests/test_e1_devassist.py) | [`e1_devassist/trazas/`](e1_devassist/trazas/) |
| R2 · InfraPilot | [`e2_infrapilot/agente/__init__.py`](e2_infrapilot/agente/__init__.py) | [`contrato_herramientas.md`](e2_infrapilot/docs/contrato_herramientas.md) | [`test_e2_infrapilot.py`](e2_infrapilot/tests/test_e2_infrapilot.py) | [`e2_infrapilot/trazas/`](e2_infrapilot/trazas/) |
| R3 · PMO Copilot | [`e3_pmo_copilot/agente/__init__.py`](e3_pmo_copilot/agente/__init__.py) | [`contrato_herramientas.md`](e3_pmo_copilot/docs/contrato_herramientas.md) | [`test_e3_pmo_copilot.py`](e3_pmo_copilot/tests/test_e3_pmo_copilot.py) | [`e3_pmo_copilot/trazas/`](e3_pmo_copilot/trazas/) |

Informe pormenorizado de ejecución, resultados y evolución desde la sesión 1: [`INFORME_PRACTICA_09.md`](INFORME_PRACTICA_09.md).

## Cómo reproducir

```powershell
# Pruebas deterministas de los tres equipos (sin servidor ni modelo real)
python -m pytest soluciones_profesor/sesion_09/practica -v

# Pruebas incluyendo las marcadas con @pytest.mark.llm_real (requiere Ollama activo)
$env:CURSO_LLM_REAL="1"; python -m pytest soluciones_profesor/sesion_09/practica -v

# Ejecutar los 5 casos del conjunto dorado por equipo con Ollama y guardar trazas
python soluciones_profesor/sesion_09/practica/practica.py todos --fallos 0.3

# Consulta individual
python soluciones_profesor/sesion_09/practica/practica.py e1_devassist --pregunta "¿Cuánto cuesta un envío urgente en rígido de 120 km y 1500 kg para Nortia?"
```
