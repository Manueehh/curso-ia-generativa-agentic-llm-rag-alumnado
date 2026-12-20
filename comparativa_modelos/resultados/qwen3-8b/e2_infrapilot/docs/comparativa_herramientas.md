**docs/comparativa_herramientas.md**

---

### Parte 1: Comparativa de herramientas

| Característica                | Ollama                          | LM Studio                       | Colibri                         | Servicio en la nube             |
|-----------------------------|----------------------------------|----------------------------------|----------------------------------|----------------------------------|
| **Privacidad**              | Local, sin datos fuera de la empresa | Local, sin datos fuera de la empresa | Local, sin datos fuera de la empresa | Datos salen de la empresa        |
| **Facilidad de instalación y uso** | Alta (línea de comandos)         | Media (aplicación de escritorio) | Baja (instalación técnica)       | Alta (pago por token)            |
| **Integración desde Python** | Sí (API compatible con OpenAI)   | Sí (API compatible con OpenAI)   | Sí (API compatible con OpenAI)   | Sí (API compatible con OpenAI)   |
| **Velocidad medida**        | 111.4 tokens/s                   | 93.3 tokens/s                    | 95.6 tokens/s                    | Sin medir                        |
| **Licencia**                | MIT                              | Código cerrado                   | Apache 2.0                       | Pago por token                   |
| **Coste**                   | Gratuito                         | Gratuito                         | Gratuito                         | Pago por token                   |
| **Encaje con la política de Atlántica** | Sí (usar Faro-IA para datos internos) | Sí (usar Faro-IA para datos internos) | Sí (usar Faro-IA para datos internos) | No (datos salen de la empresa)   |
| **¿Lo recomendaríais para vuestro reto?** | Sí                              | No                               | No                               | No                               |

---

### Parte 2: Comparativa de modelos medidos

**Criterio de calidad:** Se basa en la precisión, claridad y utilidad de las respuestas, según el material proporcionado.

| Modelo              | Tiempo medio (s) | Tokens/s | Calidad (1-5) | Admite herramientas |
|--------------------|------------------|----------|----------------|---------------------|
| **granite4:micro** | 2.25             | 111.4    | 5              | Sí                  |
| **gemma3:4b**      | 4.37             | 93.3     | 3              | No                  |
| **qwen3:4b**       | 5.23             | 95.6     | 4              | Sí                  |

---

### Recomendación del modelo por defecto

**Recomendamos el modelo `granite4:micro` como modelo por defecto.**

**Justificación:**  
- **Velocidad:** Tiene la mayor velocidad de procesamiento (111.4 tokens/s), lo que mejora la eficiencia en tareas que requieren respuestas rápidas.  
- **Calidad:** Obtiene la máxima puntuación (5/5) en calidad, lo que indica precisión y claridad en las respuestas.  
- **Admite herramientas:** Sí, lo que permite integrar funcionalidades externas si es necesario.  
- **Encaje con la política:** Es compatible con la política de Atlántica, ya que se usa en entorno local y no envía datos fuera de la empresa.  
- **Coste:** Gratuito, lo que optimiza el presupuesto.  

Por estas razones, `granite4:micro` es la opción más adecuada para el reto propuesto.