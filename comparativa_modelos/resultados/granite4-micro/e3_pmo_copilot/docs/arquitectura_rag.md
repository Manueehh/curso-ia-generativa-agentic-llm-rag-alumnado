# Encargo

## 1. Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | RAG, contexto fijo o herramienta |
| --- | --- | --- | --- | --- | --- |
| Metodología de proyectos | Markdown | 641 | Bajo | Interno | Herramienta |
| Actas de reunión | Markdown | Variable | Alto | Interno | Herramienta |
| Backlog | JSON | Variable | Alto | Interno | Herramienta |
| Informe de estado | Markdown | Variable | Bajo | Interno | Herramienta |

## 2. Diagrama Mermaid

```mermaid
graph LR
A[Ingesta de fuentes] --> B[Procesamiento de datos]
B --> C[Generación de historias de usuario]
C --> D[Asignación de tareas]
D --> E[Actualización de backlog]
E --> F[Actualización del informe de estado]
F --> G[Revisión y confirmación humana]
```

## 3. Resultados de la prueba de concepto

- **E3-01**: El acta del 17 de noviembre fue resumido correctamente en tres líneas, recuperando la información de las acciones, el semáforo y las decisiones de dirección.
- **E3-02**: Se extrajeron las acciones del acta del 24 de noviembre con responsable y fecha, incluyendo las acciones del 17 de noviembre.
- **E3-03**: Se convirtió en historia de usuario la petición de Nortia del aviso a 30 minutos, incluyendo el título, criterios de aceptación y responsable.
- **E3-04**: Se identificaron los riesgos que necesitan ser escalados a dirección, incluyendo el plazo ajustado del piloto y la ausencia de la única diseñadora.
- **E3-05**: Una desviación de plazo del 8% corresponde a un semáforo ámbar.
- **E3-06**: La prueba de concepto mostró que se pueden recuperar y procesar las fuentes de datos correctamente, pero puede haber fallas en la asignación de tareas y la actualización del backlog.