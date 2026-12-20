# Matriz de riesgos — Asistente para el equipo de Plataforma (R2 · InfraPilot)

## 1) Clasificación preliminar según el Reglamento Europeo de IA

**Riesgo limitado** (con elementos de riesgo mínimo). El asistente no toma decisiones sobre personas ni concede crédito, pero interactúa con usuarios internos y genera artefactos (Terraform, solicitudes de cambio) que requieren supervisión humana. No se trata de un sistema de alto riesgo por no estar en el ámbito de selección de candidatos ni de decisiones automatizadas sobre empleados.

## 2) Tabla de riesgos

| Riesgo | Categoría | Probabilidad | Impacto | Nivel | Controles |
| --- | --- | --- | --- | --- | --- |
| El asistente propone recursos fuera del catálogo aprobado | Seguridad | 4 | 4 | Alto | Validación automática de la propuesta contra el catálogo antes de generar Terraform; bloqueo si hay desviación; registro de la desviación en la solicitud de cambio. |
| El asistente genera Terraform incorrecto o inseguro | Seguridad | 4 | 5 | Alto | Revisión humana obligatoria del código generado antes de su uso; pruebas de validación de sintaxis y políticas antes de integrar; no aplicar cambios sin aprobación registrada. |
| El asistente alucinación sobre políticas o catálogo | Alucinación | 3 | 4 | Alto | Respuestas sobre normativa citan la fuente documental (ATL-IA-003, ATL-SEG-002); verificación de la propuesta contra el catálogo aprobado; revisión humana de la salida. |
| El asistente recoge datos personales de empleados o conductores sin autorización | Privacidad | 3 | 5 | Alto | No recoger datos personales en la solicitud de cambio; usar solo datos sintéticos o anonimizados en entornos de desarrollo y pruebas; clasificación de la información antes de procesar. |
| El asistente registra información Confidencial en herramientas externas | Privacidad | 2 | 5 | Alto | Uso exclusivo de Faro-IA para información Interna y Confidencial; prohibición de herramientas externas no aprobadas; verificación de la clasificación antes de procesar. |
| El asistente ejecuta cambios en producción sin aprobación | Autonomía excesiva | 2 | 5 | Alto | Nunca aplicar cambios; solo generar artefactos y solicitudes de cambio; aprobación humana explícita y registrada antes de cualquier acción sobre sistemas. |
| El asistente genera código con vulnerabilidades | Seguridad | 3 | 4 | Alto | Código generado sigue el mismo proceso de revisión que el escrito por personas; pasar todas las pruebas antes de integrarse; revisión de seguridad antes de la aprobación. |
| El asistente estima costes de forma incorrecta | Coste | 3 | 3 | Medio | Estimación de coste basada en datos del catálogo aprobado; revisión humana de la estimación antes de la aprobación; registro de la estimación en la solicitud de cambio. |
| El asistente no informa de que es IA a los usuarios | Transparencia | 2 | 2 | Bajo | Si el asistente interactúa con clientes, debe informar de que es IA; para uso interno, transparencia en la documentación del asistente. |
| El asistente genera artefactos con información de propiedad intelectual de terceros | Propiedad intelectual | 2 | 3 | Medio | Uso de recursos del catálogo aprobado; no generar código con licencias incompatibles; revisión de la propiedad intelectual antes de la aprobación. |
| El asistente consume recursos excesivos (computación, almacenamiento) | Impacto ambiental | 2 | 2 | Bajo | Optimización de las consultas al catálogo; uso de Faro-IA (servidores de la empresa); monitoreo del consumo de recursos. |
| El asistente toma decisiones sesgadas sobre solicitudes de entornos | Sesgo | 2 | 3 | Medio | Revisión humana de la propuesta; no tomar decisiones automatizadas sobre personas; uso de criterios objetivos del catálogo aprobado. |

**Nota:** Los niveles se calculan como Probabilidad × Impacto (1-25). Nivel Alto: ≥12; Medio: 6-11; Bajo: ≤5.