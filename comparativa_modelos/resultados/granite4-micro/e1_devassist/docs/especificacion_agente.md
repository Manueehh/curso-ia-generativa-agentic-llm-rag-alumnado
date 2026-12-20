Revisa esta función contra la guía de estilo y propón sus pruebas.

## 1. Objetivo

Revisar la función `calcular_tarifa` contra la guía de estilo de Atlántica Logística y propón sus pruebas unitarias.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Parámetros de envío: peso, volumen y destino | texto libre | peso=10, volumen=20, destino='México' |
| Salida | Precio del envío calculado | texto con citas | {"precio": 150.0} |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| buscar_documentacion | Buscar guía de estilo de Atlántica Logística | lectura | no |
| comprobar_estilo | Comprobar código contra guía de estilo | lectura | no |
| ejecutar_pruebas | Ejecutar pruebas unitarias | lectura/escritura | no |

## 4. Estado de trabajo

- Plan: Revisar la función `calcular_tarifa` contra la guía de estilo y propón sus pruebas unitarias.
- Ejecución: No aplicable.
- Guardar: No aplicable.

## 5. Patrón

- [ ] ReAct
- [ ] Planificar-ejecutar
- [ ] Workflow con un paso de LLM

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | No aplicable |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Detección de inyección / datos personales | No aplicable |
| Herramientas | Lista blanca, validación de argumentos, mínimo privilegio | No aplicable |
| Salida | Formato, citas, abstención | No aplicable |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática |