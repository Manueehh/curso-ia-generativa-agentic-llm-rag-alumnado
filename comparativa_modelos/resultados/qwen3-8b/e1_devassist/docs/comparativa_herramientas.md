**docs/comparativa_herramientas.md**

---

### Parte 1: Comparativa de herramientas

| Característica                | Ollama                          | LM Studio                       | Colibri                         | Servicio en la nube             |
|-----------------------------|----------------------------------|----------------------------------|----------------------------------|----------------------------------|
| **Privacidad**              | Alta (servidor local)           | Alta (servidor local)           | Alta (servidor local)            | Baja (datos salen de la empresa)|
| **Facilidad de instalación y uso** | Alta (línea de comandos)        | Alta (aplicación de escritorio) | Baja (instalación técnica)       | Baja (pago por token)           |
| **Integración desde Python** | Sí                              | Sí                              | Sí                              | Sí                              |
| **Velocidad medida**        | 110.8 tokens/s                  | 92.9 tokens/s                   | 96.7 tokens/s                   | Sin medir                       |
| **Licencia**                | MIT                             | Código cerrado                  | Apache 2.0                      | Pago por token                  |
| **Coste**                   | Gratuito                        | Gratuito                        | Gratuito                        | Pago por token                  |
| **Encaje con la política de Atlántica** | Sí (servidor local, control de datos) | Sí (servidor local, control de datos) | Sí (servidor local, control de datos) | No (datos salen de la empresa) |
| **¿Lo recomendaríais para vuestro reto?** | Sí                             | Sí                              | No                              | No                              |

---

### Parte 2: Comparativa de modelos medidos

**Criterio de calidad:** Se basa en la precisión, claridad y utilidad de las respuestas, según el material proporcionado.

| Modelo              | Tiempo medio (s) | Tokens/s | Calidad (1-5) | Admite herramientas |
|--------------------|------------------|----------|----------------|---------------------|
| **granite4:micro** | 2.62             | 110.8    | 4              | Sí                  |
| **gemma3:4b**      | 5.38             | 92.9     | 4              | No                  |
| **qwen3:4b**       | 5.17             | 96.7     | 4              | Sí                  |

---

### Recomendación del modelo por defecto

**Recomendación:** Usar **granite4:micro** como modelo por defecto.

**Justificación:**  
- **Velocidad:** Tiene un tiempo medio de 2.62 segundos y 110.8 tokens por segundo, lo que lo hace más rápido que los otros modelos medidos.  
- **Calidad:** La calidad es 4 según el criterio definido, lo que indica respuestas precisas y útiles.  
- **Admite herramientas:** Sí, lo que permite integrar funcionalidades externas si es necesario.  
- **Encaje con la política:** Es una herramienta local, lo que se alinea con la política de privacidad y control de datos de Atlántica Logística.  
- **Coste y licencia:** Es gratuito y utiliza la licencia MIT, lo que facilita su uso interno sin restricciones legales.  

Por estas razones, **granite4:micro** es la opción más adecuada para el reto propuesto.