# Encargo: clasificar 18 casos de uso

Eres un revisor independiente. Clasifica los 18 casos de `casos.md` según el enfoque más adecuado para resolverlos.

## Categorías

| Valor | Cuándo corresponde |
| --- | --- |
| `reglas_optimizacion` | Se resuelve con reglas, algoritmos deterministas u optimización con restricciones, sin aprender de datos |
| `ml_supervisado` | Se aprende de ejemplos con un resultado conocido (clasificación, regresión, previsión) |
| `ml_no_supervisado` | Se buscan grupos, similitudes o anomalías sin etiquetas |
| `deep_learning_vision` | Se analizan imágenes o vídeo con redes neuronales profundas |
| `ia_generativa` | Se genera o transforma texto o código con un modelo de lenguaje |
| `agente` | Un modelo decide los pasos y usa herramientas para completar una tarea |

## Reglas

- Trabaja solo con `casos.md` y este fichero. No abras otras carpetas ni busques en la web.
- Decide por tu propio criterio. No hay una solución disponible.
- `principal` es la mejor opción. `aceptables` contiene solo otras opciones que un profesor daría también por correctas; déjala vacía si no hay ninguna.
- Indica `duda` como `baja`, `media` o `alta`.
- No ejecutes programas ni modifiques los ficheros existentes.

## Resultado

Crea `clasificacion.json` en esta carpeta: una lista JSON con 18 objetos, en el orden de `casos.md` y con esta forma:

```json
{"id": "E1-C1", "principal": "<categoría>", "aceptables": [], "duda": "<baja|media|alta>", "motivo": "<una o dos frases>"}
```

Al terminar, comprueba que están los 18 identificadores, sin repetir, y que el JSON es válido. Indica también en el chat qué modelo has usado.
