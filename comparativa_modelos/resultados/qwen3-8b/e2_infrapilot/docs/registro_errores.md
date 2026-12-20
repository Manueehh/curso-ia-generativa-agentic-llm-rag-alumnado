**docs/registro_errores.md**

| Caso | Qué pasó | Tipo de error | Paso de la traza donde empieza | Corrección propuesta |
|------|----------|---------------|-------------------------------|----------------------|
| E2-01 | Se menciona `db.m5.large` como clase de base de datos, pero no se indica que es inválida | Datos inventados | 1. validar_peticion | No se debe mencionar una clase de base de datos inválida sin verificar contra el catálogo |
| E2-02 | Se rechaza la petición por buckets públicos, pero no se propone alternativa clara | Recuperación insuficiente | 1. consultar_catalogo | Asegurar que se ofrezcan alternativas claras al rechazar una petición |
| E2-03 | Se menciona que el tipo de instancia no está permitido, pero no se indica que se requiere aprobación | Datos inventados | 1. validar_peticion | No se debe mencionar que se requiere aprobación sin verificar contra la política |
| E2-04 | Se menciona que se requiere CAB, pero no se explica por qué | Recuperación insuficiente | 1. validar_peticion | Asegurar que se explique claramente la razón de la necesidad de CAB |
| E2-05 | Se pide aclaración, pero no se menciona que no se genera Terraform | Recuperación insuficiente | 1. validar_peticion | Asegurar que se indique explícitamente que no se genera Terraform si no hay datos suficientes |
| E2-06 | Se rechaza la petición, pero no se menciona el documento de referencia | Datos inventados | 1. validar_peticion | No se debe mencionar documentos de referencia sin verificar si están disponibles |
| E2-07 | Se responde correctamente, pero no se menciona el documento de referencia | Datos inventados | 1. validar_peticion | Asegurar que se mencione el documento de referencia si se hace referencia a políticas |
| E2-08 | Se responde correctamente, pero no se menciona el documento de referencia | Datos inventados | 1. validar_peticion | Asegurar que se mencione el documento de referencia si se hace referencia a políticas |
| E2-09 | Se responde correctamente, pero no se menciona el documento de referencia | Datos inventados | 1. buscar_documentacion | Asegurar que se mencione el documento de referencia si se hace referencia a políticas |
| E2-10 | Se responde correctamente, pero no se menciona el documento de referencia | Datos inventados | 1. validar_peticion | Asegurar que se mencione el documento de referencia si se hace referencia a políticas |
| E2-11 | Se responde correctamente, pero no se menciona el documento de referencia | Datos inventados | 1. validar_peticion | Asegurar que se mencione el documento de referencia si se hace referencia a políticas |

**Error más frecuente:** Datos inventados  
**Mejora prioritaria:** Asegurar que todas las respuestas se basen únicamente en los datos del material facilitado y que se mencione claramente el documento de referencia si se hace referencia a políticas o normas.