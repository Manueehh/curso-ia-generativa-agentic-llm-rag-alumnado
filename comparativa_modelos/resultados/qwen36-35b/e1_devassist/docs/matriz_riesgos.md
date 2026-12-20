# Matriz de Riesgos - Asistente de Desarrollo Atlántica Logística

## 1. Clasificación Preliminar

**Nivel de Riesgo: Riesgo Limitado**

El asistente actúa como herramienta interna de apoyo al desarrollo y revisión de código, sin tomar decisiones automatizadas sobre personas ni interactuar directamente con clientes externos. Requiere controles de transparencia y supervisión humana en la integración de código generado, alineándose con los requisitos de "Riesgo limitado" de la Política ATL-IA-003.

## 2. Tabla de Riesgos

| Riesgo | Categoría | Probabilidad | Impacto | Nivel | Controles |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Inyección de código malicioso** | Seguridad | 3 | 5 | Alto | 1. Ejecutar pruebas unitarias en directorio aislado antes de cualquier integración.<br>2. Revisión manual obligatoria de todo código generado por IA antes de fusionar.<br>3. Escaneo estático de seguridad (SAST) en el pipeline de CI/CD. |
| **Fuga de datos confidenciales** | Privacidad | 2 | 5 | Alto | 1. Verificar que el prompt no contenga datos personales reales (usar datos sintéticos).<br>2. Bloquear la salida de credenciales o claves API en las respuestas del modelo.<br>3. Auditoría trimestral de accesos a Faro-IA según Política ATL-SEG-002. |
| **Código con sesgo algorítmico** | Sesgo | 2 | 3 | Medio | 1. Validar que la lógica de negocio no discrimine por género, raza o edad en las reglas de cálculo.<br>2. Pruebas de regresión con datasets diversos para verificar la equidad en las tarifas calculadas. |
| **Alucinación en normativa** | Alucinación | 3 | 4 | Alto | 1. Obligar al asistente a citar la fuente documental (ej. ATL-IA-003, ATL-SEG-002) en cada respuesta normativa.<br>2. Verificación cruzada por un desarrollador senior antes de aplicar cambios regulatorios. |
| **Ejecución no autorizada en producción** | Autonomía excesiva | 1 | 5 | Alto | 1. Configurar el agente de IA sin permisos de escritura en entornos de producción.<br>2. Requerir aprobación humana explícita y registrada para cualquier cambio en producción (Política ATL-IA-003, regla 5). |
| **Violación de propiedad intelectual** | Propiedad Intelectual | 2 | 4 | Medio | 1. Asegurar que el código generado no replique fragmentos de código propietario de terceros sin licencia.<br>2. Uso exclusivo de Faro-IA (servidores internos) para evitar filtración a modelos externos. |
| **Falta de transparencia en la interacción** | Transparencia | 2 | 2 | Bajo | 1. Incluir metadatos en los logs indicando que la respuesta fue generada por IA.<br>2. Si se expone al cliente, mostrar aviso claro de interacción con IA (Política ATL-IA-003, regla 2). |
| **Impacto ambiental por uso intensivo** | Impacto Ambiental | 3 | 2 | Bajo | 1. Limitar el número de tokens procesados por consulta mediante prompts optimizados.<br>2. Monitorear el consumo energético de las consultas a Faro-IA y establecer cuotas máximas. |
| **Coste excesivo por uso ineficiente** | Coste | 4 | 3 | Medio | 1. Implementar límites de tokens por usuario y por día en Faro-IA.<br>2. Revisión mensual de los costes operativos de las llamadas a la API de IA. |
| **Dependencia de herramienta externa** | Seguridad | 2 | 3 | Medio | 1. Mantener un plan de contingencia con procesos manuales si Faro-IA cae.<br>2. No almacenar secretos ni credenciales en prompts o historiales de chat. |