# Pases GLSL ES 2

Usa resa_graficos.ini con una sección [pase_prueba], etapa=final y shader=identity.frag. final se ejecuta antes del HUD. filtro_color sustituye el filtro de color. El motor proporciona v_uv, sampler2D u_escena, vec2 u_texel y u_resolucion, vec4 u_color1, u_color2, u_clima, u_param y u_param2, float u_tiempo y u_aspecto (ancho dividido por alto). No redeclares estos símbolos. Ver examples/shader_mod en el SDK.

## Versión 2 de la cabecera (`RESA_FX 2`)

Desde reSA 0.4.8 la cabecera define `RESA_FX 2`. Comprueba `#if defined(RESA_FX)` antes de usar lo siguiente, para que el shader también compile en motores anteriores.

| Clave del pase | Qué da |
| --- | --- |
| `mipmaps=1` | `u_escena` con mipmaps. `float u_mips` es el índice del último nivel, el de 1 píxel, que equivale a la media de la imagen (0 sin mipmaps). `vec4 resa_nivel(vec2 uv, float n)` lee el nivel `n`. |
| `profundidad=1` | La profundidad del mundo en `sampler2D u_profundidad` (unidad 1), con `float u_hay_profundidad` a 1 si se pudo copiar. También `vec2 u_planos` (planos cercano y lejano, en metros) y `vec2 u_ventana` (tangentes del medio ángulo de visión). |

Funciones:

- `resa_nivel(uv, n)`: el nivel `n` exacto con `GL_EXT_shader_texture_lod` (en ese caso la cabecera define `RESA_LOD`). El juego usa un contexto OpenGL ES 3, y ahí los drivers no suelen ofrecer esa extensión (la Adreno 830 no la tiene). Entonces `n` se usa como bias, que solo equivale al nivel si las coordenadas avanzan un píxel por píxel.
- `resa_profundidad(uv)`: el valor del búfer de profundidad, de 0 a 1 (1 en el cielo).
- `resa_cielo(uv)`: 1 si el píxel es cielo.
- `resa_distancia(uv)`: la distancia a lo largo de la vista, en metros.
- `resa_posicion(uv)`: la posición en el espacio de la vista (x a la derecha, y hacia arriba, z la distancia).

> **Con `mipmaps=1`, no leas `u_escena` dentro de una rama que cambie de un píxel a otro** (por ejemplo, `if (borde) { texture2D(...) }`). Ahí la GPU no tiene derivadas válidas, lee un nivel equivocado y salen puntos sueltos en los bordes. Lee siempre y elige el resultado con `mix` y `step`.

Generar mipmaps y copiar la profundidad tiene un coste por fotograma, así que pídelos solo si el shader los usa. Si la copia de profundidad falla, el registro lo indica con «graficos: no se puede copiar la profundidad»: el pase sigue funcionando con `u_hay_profundidad` a 0.
