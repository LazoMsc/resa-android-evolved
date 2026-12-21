# Cambios de la versión preliminar

SaActivity, MenuMods, ModPlan y ModZip incorporan descubrimiento, preferencias e instalación. modloader.cpp consume el orden y las reglas PNG. graficos_gl.cpp expone u_aspecto. Los parches 0002 y 0003 integran CTxdStore y detección SDL. Aplicar en orden según patches/sa_modern/README.md. Se incorporan SDK y pruebas Java.

# 0.4.8

Los pases de gráficos pueden pedir `mipmaps=1` (desenfoques amplios, brillo y exposición baratos) y `profundidad=1` (la profundidad del mundo, con funciones para la distancia y la posición). La cabecera de los shaders pasa a `RESA_FX 2` y añade `resa_nivel`, que lee un nivel exacto de la imagen con `GL_EXT_shader_texture_lod`. Parche `0004-graficos-mipmaps-profundidad.patch`.
