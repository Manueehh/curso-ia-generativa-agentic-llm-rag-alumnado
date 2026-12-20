# docs/arquitectura_rag.md

## 1. Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | ¿RAG, contexto fijo o herramienta? |
|--------|--------|----------------|----------------------|---------------|-------------------------------------|
| Metodología de proyectos | Markdown | 641 | Rara | Interno | Herramienta |
| Actas | Markdown | 1.200 | Semanal | Interno | RAG |
| Backlog | JSON | 1.500 | Semanal | Interno | Herramienta |
| Informe de estado anterior | Markdown | 800 | Semanal | Interno | RAG |

## 2. Diagrama Mermaid

```mermaid
graph TD
    A[Usuario] --> B[Ingesta de datos]
    B --> C[Metodología de proyectos]
    B --> D[Actas]
    B --> E[Backlog]
    B --> F[Informes de estado]
    C --> G[Herramienta de consulta]
    D --> G
    E --> G
    F --> G
    G --> H[Modelo de lenguaje]
    H --> I[Respuesta]
    A --> J[Interfaz de consulta]
    J --> H
```

## 3. Resultados de la prueba de concepto

### E3-01 · Resume el acta del 17 de noviembre en tres líneas.
**Recupera:**
- Acciones: Andrés reprioriza el backlog, Iván prepara pruebas de carga, Lucía actualiza el plan del proyecto.
- Fuente: 2026-11-17_seguimiento_faro2.md › Acciones

### E3-02 · Extrae las acciones del acta del 24 de noviembre con responsable y fecha.
**Recupera:**
- Lucía pide el certificado de correo (25/11)
- Lucía habla con diseño del portal de empleados (26/11)
- Andrés fusiona las historias duplicadas (26/11)
- Iván prepara el entorno de pruebas de carga (28/11)
- Fuente: 2026-11-24_seguimiento_faro2.md › Acciones

### E3-03 · Convierte en historia de usuario la petición de Nortia del aviso a 30 minutos.
**Recupera:**
- Como tienda quiero recibir un aviso cuando el camión esté a 30 minutos para preparar la descarga.
- Fuente: 2026-11-03_seguimiento_faro2.md › Puntos tratados

### E3-04 · ¿Qué riesgos hay que escalar a dirección?
**Recupera:**
- Plazo ajustado del piloto por Navidad y congelación de cambios (exposición 16)
- Fuente: informe_estado_2026-11-20.md › 5. Riesgos abiertos

### E3-05 · ¿Qué color de semáforo corresponde a una desviación de plazo del 8 %?
**Recupera:**
- Ámbar
- Fuente: informe_estado_2026-11-20.md › 2. Semáforo