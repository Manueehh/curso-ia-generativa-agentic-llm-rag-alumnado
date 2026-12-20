# docs/arquitectura_rag.md

## 1. Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | ¿RAG, contexto fijo o herramienta? |
| --- | --- | --- | --- | --- | --- |
| Metodología de gestión de proyectos de Tecnología | Markdown | 641 | Baja | Interno | RAG |
| Acta de seguimiento · Proyecto Faro 2.0 (3 de noviembre de 2026) | Markdown | ~300 | Baja | Interno | RAG |
| Acta de seguimiento · Proyecto Faro 2.0 (10 de noviembre de 2026) | Markdown | ~300 | Baja | Interno | RAG |
| Acta de seguimiento · Proyecto Faro 2.0 (17 de noviembre de 2026) | Markdown | ~300 | Baja | Interno | RAG |
| Acta de seguimiento · Proyecto Faro 2.0 (24 de noviembre de 2026) | Markdown | ~300 | Baja | Interno | RAG |
| Informe de estado · Faro 2.0 · Semana del 16 al 20 de noviembre de 2026 | Markdown | ~200 | Semanal | Interno | RAG |
| Backlog del proyecto Faro 2.0 | JSON | ~200 | Variable | Interno | Herramienta |

## 2. Diagrama Mermaid

```mermaid
graph TD
    A[Usuario] --> B[Interfaz de consulta]
    B --> C[Motor RAG]
    C --> D[Almacenamiento de fuentes]
    D --> E[Metodología de proyectos]
    D --> F[Actas de reunión]
    D --> G[Informe de estado]
    D --> H[Backlog]
    C --> I[Motor de búsqueda]
    I --> J[Resultados recuperados]
    J --> K[Procesador de contexto]
    K --> L[Respuesta generada]
    L --> A
    M[PMO] --> N[Revisión de cambios en backlog]
    N --> H
    M --> O[Revisión de riesgos]
    O --> G
```

## 3. Resultados de la prueba de concepto

### E3-01 · Resume el acta del 17 de noviembre en tres líneas

**Recupera:**  
- 2026-11-17_seguimiento_faro2.md › Acciones  
- 09_metodologia_proyectos.md › 6. Actas  
- 2026-11-17_seguimiento_faro2.md › Introducción  

**Resultado:**  
El proveedor de telemetría entregó las credenciales el 13 de noviembre. Se aprueba la solución de caché de posiciones para reducir costes del servicio de mapas. El piloto con 20 tiendas de Nortia se adelanta al 15 de enero de 2027, sin el informe de puntualidad.

### E3-02 · Extrae las acciones del acta del 24 de noviembre con responsable y fecha

**Recupera:**  
- 09_metodologia_proyectos.md › 6. Actas  
- 2026-11-17_seguimiento_faro2.md › Acciones  
- 2026-11-03_seguimiento_faro2.md › Acciones  

**Resultado:**  
- Lucía Prieto: pedir certificado de correo (25/11) y gestionar apoyo de diseño del portal de empleados (26/11).  
- Andrés Couto: fusionar historias duplicadas (26/11).  
- Iván Seoane: preparar entorno de pruebas de carga (28/11).

### E3-03 · Convierte en historia de usuario la petición de Nortia del aviso a 30 minutos

**Recupera:**  
- 2026-11-03_seguimiento_faro2.md › Puntos tratados  
- 2026-11-03_seguimiento_faro2.md › Acciones  
- 2026-11-10_seguimiento_faro2.md › Introducción  

**Resultado:**  
**Título:** «Como tienda quiero recibir un aviso cuando el camión esté a 30 minutos para organizar la descarga»  
**Criterios de aceptación:**  
- Dado un envío a 30 minutos de su destino, cuando se recalcula la hora estimada, entonces la tienda recibe un correo con la hora prevista.

### E3-04 · ¿Qué riesgos hay que escalar a dirección?

**Recupera:**  
- 09_metodologia_proyectos.md › 5. Riesgos  
- informe_estado_2026-11-20.md › 5. Riesgos abiertos  
- informe_estado_2026-11-20.md › 6. Decisiones que se necesitan de dirección  

**Resultado:**  
Riesgo con exposición igual o superior a 15:  
- Plazo muy ajustado para el piloto: coinciden las vacaciones de Navidad y la congelación de cambios del 15 de diciembre al 7 de enero. Probabilidad 4, impacto 4, exposición 16.

### E3-05 · ¿Qué color de semáforo corresponde a una desviación de plazo del 8 %?

**Recupera:**  
- informe_estado_2026-11-20.md › 2. Semáforo  
- 09_metodologia_proyectos.md › 4. Informe de estado semanal  
- informe_estado_2026-11-20.md › 6. Decisiones que se necesitan de dirección  

**Resultado:**  
El semáforo para una desviación de plazo del 8 % es **ámbar**.  
Criterios del semáforo:  
- Verde: desviación igual o inferior al 5 %  
- Ámbar: desviación entre el 5 % y el 15 %  
- Rojo: desviación superior al 15 %, o un hito crítico en peligro