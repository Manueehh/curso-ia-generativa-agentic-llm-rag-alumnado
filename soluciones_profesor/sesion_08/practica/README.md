# Práctica 8 · Soluciones de los tres equipos

Desde la raíz, con las dependencias y Ollama configurados como en la práctica 7, ejecuta

```powershell
python soluciones_profesor/sesion_08/practica/practica.py todos
python soluciones_profesor/sesion_08/practica/practica.py e3_pmo_copilot --pregunta "Extrae las acciones y riesgos del 24/11"
python -m pytest soluciones_profesor/sesion_08/practica/tests
```

Sustituye `todos` por un equipo para regenerar solo sus diez trazas. Las consultas individuales se guardan en `salidas/practica8`. Los lotes reemplazan las trazas de referencia. Los registros son revisiones manuales de estas ejecuciones, hay que contrastarlos al regenerarlas.

| Equipo | Diseño | Evaluación |
| --- | --- | --- |
| [e1_devassist](e1_devassist/agente/__init__.py) | [Especificación](e1_devassist/docs/especificacion_agente.md) | [Diez casos](e1_devassist/docs/registro_errores.md) |
| [e2_infrapilot](e2_infrapilot/agente/__init__.py) | [Especificación](e2_infrapilot/docs/especificacion_agente.md) | [Diez casos](e2_infrapilot/docs/registro_errores.md) |
| [e3_pmo_copilot](e3_pmo_copilot/agente/__init__.py) | [Especificación](e3_pmo_copilot/docs/especificacion_agente.md) | [Diez casos](e3_pmo_copilot/docs/registro_errores.md) |

El motor sincroniza los índices Chroma de la sesión 7 y reutiliza los controles del ejercicio 4. Planifica por reglas y ejecuta herramientas locales. No requiere un modelo generativo. La búsqueda usa los embeddings configurados en el curso. Los extractos son citas literales y pueden incluir contexto adicional. Cada caso usa solo la entrada del conjunto dorado, nunca la respuesta esperada.

Los pasos de la traza numeran eventos, incluidos entrada, plan, verificación y fin. El límite operativo cuenta llamadas. La duración se comprueba entre llamadas, sin interrumpir una operación en curso. Los nombres de las actas pertenecen al cliente ficticio. No se deben versionar consultas privadas.
