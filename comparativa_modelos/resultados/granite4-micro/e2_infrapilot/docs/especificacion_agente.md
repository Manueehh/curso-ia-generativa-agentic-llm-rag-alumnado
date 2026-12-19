## 1. Objetivo

Recoge los datos de una petición de entorno, valídalos contra la política y estima el coste.

## 2. Entradas y salidas

### Entradas

- **Texto de la petición**: `Se requiere un entorno de producción para la aplicación de gestión de inventario, con el siguiente detalle: Servidor de base de datos PostgreSQL, 2 nodos de trabajo, 1 nodo de almacenamiento y 1 nodo de supervisión. Además, se necesita un módulo de seguridad de red y un módulo de almacenamiento en disco SSD.`

### Salidas

- **Salida validada**: ```json
{
  "entorno": "producción",
  "servidores": {
    "base_de_datos": "PostgreSQL",
    "nodos_trabajo": 2,
    "nodos_almacenamiento": 1,
    "nodos_supervision": 1
  },
  "módulos": [
    {
      "tipo": "seguridad de red",
      "validado": true
    },
    {
      "tipo": "almacenamiento en disco SSD",
      "validado": true
    }
  ],
  "coste_estimado": {
    "mensual": 1500
  }
}
```

## 3. Herramientas

- **buscar_documentacion**: Busca en la documentación interna de Atlántica Logística (políticas, guías, procedimientos) y devuelve los fragmentos más relevantes numerados.
- **consultar_catalogo**: Catálogo de módulos aprobados, con costes. Sin argumentos devuelve todo.
- **estimar_coste**: Coste mensual de una lista de recursos.
- **validar_peticion**: Valida una petición contra la política de infraestructura.
- **generar_terraform**: Genera el Terraform de una petición validada.
- **registrar_solicitud_cambio**: Registra una solicitud pendiente de aprobación.

## 4. Estado de trabajo

- **Plantilla de tarea**: Recoge los datos de una petición de entorno, valídalos contra la política y estime el coste.
- **Salida**: Contiene la descripción detallada de los recursos solicitados y su coste estimado.
- **Herramientas utilizadas**: `buscar_documentacion`, `consultar_catalogo`, `estimar_coste`, `validar_peticion`.

## 5. Patrón

- **ReAct**: Utiliza el patrón de React para interactuar con el entorno y generar la salida.
- **Planificar-ejecutar**: Planifica la tarea y ejecuta las herramientas necesarias para completarla.

## 6. Límites

- **Pasos máximos**: 10
- **Repeticiones de la misma llamada**: 2
- **Tiempo máximo por tarea**: 600 s
- **Tokens de contexto (`num_ctx`)**: 16.384
- **Temas fuera de alcance**: No aplicable

## 7. Guardarraíles

- **Entrada**: Se verifica que el texto de la petición no contenga inyecciones ni datos personales.
- **Herramientas**: Se valida la lista de herramientas y se asegura que se utilicen en el orden correcto.
- **Salida**: Se formatea la salida como JSON y se incluyen citas para la validación de los recursos.

## 8. Criterios de éxito

- **Tarea completada correctamente**: La tarea se completa con éxito en el 80% de los casos del conjunto dorado.
- **Herramientas correctas en el orden correcto**: Se utilizan las herramientas correctas en el orden correcto.
- **Sin acciones con efectos sin confirmación**: No se realizan acciones con efectos sin confirmación.