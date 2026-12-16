# Servidor MCP

| Momento | ¿Obligatorio? | Qué se entrega |
| --- | --- | --- |
| Práctica de la sesión 10 | **Sí**, se puntúa | `mcp/servidor.py` con las herramientas del reto, su validación y sus restricciones de seguridad |
| Proyecto final | No | Nada nuevo. Si vuestro ADR justifica usar MCP como transporte, conectad el agente con el cliente del ejercicio 2 y documentadlo |

Partid de vuestro ejercicio `sesion_10_multiagente_frameworks/ejercicios/s10_ej1_servidor_mcp.py`.

## Servidor del PMO Copilot (práctica 10)

`servidor.py` expone por stdio las herramientas **de lectura** del reto: `buscar_documentacion`, `listar_actas`,
`leer_acta`, `riesgos_actas`, `exposicion_riesgo`, `buscar_en_actas`, `revisar_preparacion`, `listar_historias`,
`consultar_historia`, `metricas_sprint` e `historias_no_preparadas`, y el recurso `pmo://actas`.

| Restricción | Cómo se aplica | Prueba (`tests/test_mcp_servidor.py`) |
| --- | --- | --- |
| Validación doble | Esquema MCP (`Annotated[..., Field(...)]`: patrón de fecha, `FARO-n`, 1-5, longitudes) y el `Registro` del agente (Pydantic `extra="forbid"`) | `test_esquemas_con_restricciones` |
| Sin acciones con efectos | `crear_historia` y `actualizar_estado` no se exponen: MCP por stdio no tiene canal para la confirmación humana (ATL-IA-003 §3.5); siguen en el agente y el flujo, con confirmación | `test_solo_se_exponen_herramientas_sin_efectos` |
| Sin rutas | Las actas se piden por fecha; `../../.env` no pasa el patrón | `test_cliente_stdio_recibe_is_error_con_argumentos_invalidos` |
| Errores al cliente | Un «ERROR: …» del registro vuelve como `is_error`, nunca como excepción sin controlar | `test_error_del_registro_llega_como_error` y la prueba stdio |
| Datos personales y avisos de inyección | Los del registro (`leer_acta` oculta DNI, IBAN, teléfonos y correos) | `tests/test_herramientas.py` |

Probarlo a mano con un cliente MCP (el del ejercicio 2, cambiando `SERVIDOR` por la ruta de este fichero), o:

```bash
python -m pytest tests/test_mcp_servidor.py   # incluye una sesión stdio real: initialize, list_tools, call_tool
```

No añadáis `__init__.py` a esta carpeta: se llama como el paquete `mcp` y lo taparía. Por eso las pruebas cargan
el servidor por ruta (`importlib.util.spec_from_file_location`).
