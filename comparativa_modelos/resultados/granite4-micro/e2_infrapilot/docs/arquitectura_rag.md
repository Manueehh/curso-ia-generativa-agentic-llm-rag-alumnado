# Encargo

## 1. Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | RAG | Contexto |
| --- | --- | --- | --- | --- | --- | --- |
| Política de infraestructura | Markdown | 718 | Mensual | Interno | Fijo | Política de infraestructura en la nube |
| Catálogo de módulos | Markdown | 779 | Mensual | Interno | Fijo | Catálogo de módulos de Terraform aprobados |
| Procedimiento de gestión de cambios | Markdown | 472 | Mensual | Interno | Fijo | Procedimiento de gestión de cambios |

## 2. Diagrama Mermaid

```mermaid
graph LR
A[Ingesta de datos] --> B[Validación y normalización]
B --> C[Almacenamiento en base de datos]
C --> D[Consulta de datos]
D --> E[Generación de informes]
E --> F[Intervención humana]
```

## 3. Resultados de la prueba de concepto

### E2-01
- **Entorno de preproducción para el proyecto faro con dos máquinas t3.medium para la API y una base de datos PostgreSQL.**
- **Centro de coste 4120.**
- **Recuperado:** 06_politica_infraestructura_cloud.md › 8. Costes; 07_catalogo_modulos_terraform.md › postgres_gestionado · v3.1.0; 07_catalogo_modulos_terraform.md › red_base · v2.3.0

### E2-02
- **Bucket público para compartir informes con Nortia, proyecto faro, entorno pro.**
- **Recuperado:** 06_politica_infraestructura_cloud.md › 7. Almacenamiento y red; 06_politica_infraestructura_cloud.md › 8. Costes; 01_presentacion_empresa.md › Proyectos estratégicos 2026

### E2-03
- **Para brujula en dev, una máquina g5.xlarge con GPU.**
- **Recuperado:** 07_catalogo_modulos_terraform.md › vm_linux · v1.8.1; 06_politica_infraestructura_cloud.md › 8. Costes; 06_politica_infraestructura_cloud.md › 5. Cómputo

### E2-04
- **Entorno de producción para puerto con clúster de 3 nodos m6i.large y base de datos.**
- **Recuperado:** 07_catalogo_modulos_terraform.md › cluster_k8s · v4.0.0; 06_politica_infraestructura_cloud.md › 8. Costes; 07_catalogo_modulos_terraform.md › red_base · v2.3.0

### E2-05
- **Necesito algo para el portal de faro en pre.**
- **Recuperado:** 03_politica_uso_ia.md › 5. Formación; 12_manual_onboarding.md › Acceso a Faro-IA; 06_politica_infraestructura_cloud.md › 8. Costes