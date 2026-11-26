# Análisis de decisiones del laboratorio

## 1. ¿Qué tuve que cambiar en el resto del cliente al añadir el adaptador de Anthropic? Si cambió algo más que el adaptador y la configuración, ¿qué mejoraría del contrato?

La incorporación de Anthropic requiere crear un adaptador que implemente el contrato existente y añadir su destino y sus modelos a `config.json`. La aplicación y el resumidor no deberían necesitar cambios, porque consumen el contrato propio y no conocen el proveedor.

### ¿Qué mejoraría del contrato?

El contrato inicial cumple el objetivo básico, pero puede evolucionar:

1. **Parámetros de generación:** incorporaría un objeto común `GenerationOptions` con `max_tokens`, `temperature`, `top_p` y otros parámetros compartidos. Cada adaptador traduciría solo los que soporte.
2. **Uso de tokens más detallado:** en vez de un único entero `tokens`, utilizaría un objeto `TokenUsage` con `input_tokens`, `output_tokens` y `total_tokens`. Así se conserva más información y se evitan diferencias semánticas.
3. **Capacidades y diferencias entre proveedores:** definiría cómo tratar las funciones que no todos soportan. El contrato no debería prometer que todos los proveedores ofrecen exactamente las mismas capacidades.

La mejora más importante sería mantener un contrato común pequeño y estable, pero suficientemente expresivo para no perder información relevante al normalizar las respuestas.

## 2. ¿Por qué un HTTP 400 no debe activar el fallback?

Un HTTP 400 (`Bad Request`) indica que el servidor no puede procesar la petición porque considera que está mal formada o que alguno de sus parámetros no es válido.

Ejemplos:

- Formato de petición incorrecto.
- Mensajes con una estructura no admitida.

En estos casos, cambiar de proveedor no corrige necesariamente el problema. La misma petición puede fallar también en el siguiente destino.

**Conclusión:** el fallback debe utilizarse para tolerar fallos transitorios de infraestructura o disponibilidad, no para ocultar errores permanentes o defectos en las peticiones.
