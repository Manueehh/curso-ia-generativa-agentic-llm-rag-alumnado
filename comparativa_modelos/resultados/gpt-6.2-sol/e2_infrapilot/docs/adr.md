## ADR-001 · Troceado por secciones

**Estado** — Propuesto  
**Fecha** — 2026-12-15  
**Decisores** — Equipo R2 · InfraPilot

### Contexto

Los 12 documentos generan 76 trozos por secciones, con un máximo aproximado de 1.000 caracteres, o 44 trozos de 800 caracteres con 100 de solape. La prueba de concepto con `embeddinggemma` y `k=3` usó troceado por secciones.

### Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Trocear por secciones | Conserva la estructura de apartados y tablas y permite citar la sección recuperada. | Genera más trozos. Una petición puede necesitar secciones de varios documentos. | 76 trozos. E2-01 recupera costes, PostgreSQL y red, pero deja fuera el módulo de VM y las etiquetas. |
| Trocear por caracteres | Genera menos trozos y usa un tamaño uniforme. | Corta tablas y apartados por la mitad, incluso con solape. | 44 trozos de 800 caracteres con solape de 100. El material documenta los cortes, pero solo aporta resultados de recuperación para el troceado por secciones. |

### Decisión

Trocear por secciones y conservar el documento y el encabezado como metadatos de cada trozo. Mantener las tablas completas al indexarlas. Si los resultados iniciales dejan sin cubrir una regla o un módulo necesario, buscar esa sección antes de validar la propuesta.

### Consecuencias

- **Positivas.** Las citas identifican el apartado que respalda cada decisión y las tablas mantienen juntas sus filas y encabezados.
- **Negativas.** El índice contiene 76 trozos y algunas solicitudes requieren búsquedas adicionales. En E2-04, los tres resultados iniciales omiten PostgreSQL y el procedimiento de cambios.
- **Revisión.** Reconsiderar el troceado si las pruebas muestran omisiones recurrentes de secciones necesarias o si una comparación con las mismas peticiones demuestra mejor cobertura con otra estrategia.

## ADR-002 · Fuentes para RAG, contexto fijo y herramientas

**Estado** — Propuesto  
**Fecha** — 2026-12-15  
**Decisores** — Equipo R2 · InfraPilot

### Contexto

InfraPilot necesita consultar la política, el catálogo y el procedimiento de cambios para validar solicitudes, estimar costes y preparar Terraform. También necesita registrar la solicitud para aprobación humana. Los resultados de la prueba muestran que la similitud semántica puede recuperar información pertinente junto con secciones ajenas a la decisión.

### Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Cargar íntegros los tres documentos en contexto fijo | Las reglas y el catálogo están disponibles en cada petición. | Cada petición carga también los apartados que no necesita. El contexto por sí solo no registra solicitudes. | Los tamaños aproximados son 718, 779 y 472 tokens, respectivamente. ATL-OPS-008 exige el registro de los cambios normales en producción. |
| Combinar RAG, contexto fijo y herramientas | Permite consultar las fuentes por tarea, mantener visibles los límites del agente y registrar solicitudes mediante una operación específica. | Requiere comprobar que la recuperación cubre todas las reglas aplicables y que el registro se ha realizado. | E2-02 recupera la prohibición de buckets públicos. E2-04 recupera el clúster, costes y red, pero omite la base de datos y el procedimiento de cambios. |

### Decisión

- **RAG.** Indexar ATL-INF-006 para validar la propuesta, ATL-INF-007 para consultar módulos, versiones, variables y precios orientativos, y ATL-OPS-008 para determinar la tramitación de cambios en producción. Usar esas fuentes para justificar la conformidad. La presentación de empresa, la política de uso de IA y el manual de incorporación quedan fuera de la recuperación para validar infraestructura.
- **Contexto fijo.** Incluir el cometido del asistente, la obligación de pedir datos necesarios cuando falten, el requisito de aprobación humana y la prohibición de aplicar cambios. Aplicar este límite también a las capacidades disponibles.
- **Herramientas.** Usar una calculadora para operar con los precios recuperados del catálogo y una herramienta de registro para crear la solicitud pendiente de aprobación. Dar por registrada la solicitud cuando la herramienta confirme la operación. Generar el Terraform con las versiones fijas y las interfaces documentadas en ATL-INF-007.

### Consecuencias

- **Positivas.** Cada importe puede vincularse al catálogo y cada validación al apartado aplicable. La confirmación del registro permite distinguir una solicitud registrada de un borrador.
- **Negativas.** Una recuperación incompleta puede requerir varias consultas. Si falla el registro, la solicitud queda como borrador.
- **Revisión.** Comparar con el contexto fijo completo si las búsquedas adicionales siguen omitiendo reglas aplicables. Revisar la integración de registro si sus respuestas no permiten confirmar la creación de la solicitud.

## ADR-003 · Abstención ante datos insuficientes o solicitudes no conformes

**Estado** — Propuesto  
**Fecha** — 2026-12-15  
**Decisores** — Equipo R2 · InfraPilot

### Contexto

ATL-INF-006 y ATL-007 clasifican sus contenidos como internos y el material no especifica permisos por usuario. La prueba incluye peticiones ambiguas, una configuración prohibida y un tipo de instancia sujeto a aprobación. Cada caso requiere una respuesta distinta.

### Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Completar la propuesta con supuestos explícitos | Permite avanzar con un borrador cuando el catálogo documenta valores por defecto. | Los supuestos pueden definir recursos que el usuario no ha pedido o dar por concedida una aprobación. | ATL-INF-007 documenta el CIDR por defecto de `red_base`. E2-05 solo pide «algo» para el portal de Faro en `pre`. |
| Abstenerse en la parte que carezca de datos, respaldo o aprobación | Permite avanzar con los elementos confirmados y explicar qué falta para continuar. | Puede requerir otra interacción o dejar pendiente parte de la propuesta. | ATL-INF-006 exige cuatro etiquetas, prohíbe los buckets públicos y exige aprobación de Arquitectura para tipos de instancia fuera de la lista permitida. |

### Decisión

Aplicar la abstención a la parte afectada. Usar valores por defecto cuando estén documentados y pedir únicamente los datos necesarios para continuar. En E2-01, pedir el correo del responsable para completar las etiquetas. En E2-05, aclarar qué necesita el portal antes de seleccionar recursos. Si falta un precio en el catálogo, identificar el componente pendiente y evitar presentar un total completo.

En E2-02, rechazar el bucket público y ofrecer el módulo de bucket privado como opción si satisface la necesidad de compartir informes. En E2-03, señalar que `g5.xlarge` requiere aprobación de la Oficina de Arquitectura y mantener esa configuración pendiente de aprobación.

Para un cambio normal en producción, preparar la solicitud con todos los campos de ATL-OPS-008, incluido el plan de marcha atrás, y comprobar que la ventana propuesta respeta el calendario. El 15 de diciembre empieza el cierre de año, durante el que solo se admiten cambios de emergencia. La aplicación corresponde al pipeline tras la aprobación humana registrada.

Tratar la clasificación «Interno» como metadato de las fuentes. El asistente solo puede recuperar documentos que la plataforma autorice para la sesión. Si el acceso no puede verificarse, omitir el contenido afectado e indicar qué parte de la respuesta queda sin respaldo.

### Consecuencias

- **Positivas.** Se distingue entre una prohibición, una excepción que requiere aprobación y una petición que todavía necesita datos. El asistente puede entregar la parte respaldada de una propuesta.
- **Negativas.** Algunas peticiones requieren un turno adicional. La falta de autorización verificable puede dejar una validación pendiente.
- **Revisión.** Revisar la decisión si se publica una matriz de acceso documental, cambian las reglas de aprobación o las pruebas muestran que el asistente pide datos que ya están documentados o da por válidas configuraciones pendientes.