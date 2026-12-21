# Texturas experimentales

Usa textures/replace/nombre.png o textures.json según [el ejemplo](../../tools/resa_mod_sdk/examples/texture_mod/textures.json). dictionary es el nombre del TXD sin extensión. Si se omite, la regla es global. Usa nombres internos ASCII de 1 a 32 caracteres. La primera coincidencia gana, con las reglas JSON antes de las simples dentro de una carpeta. El hash se calcula como CRC32 del nombre en mayúsculas con inversión final adicional.

PNG de potencia de dos hasta 2048 por lado. CTxdStore procesa diccionarios al terminar la carga. Conserva RwTexture y cambia su raster si la conversión funciona. Solicita mipmaps automáticos si los había. No cubre diccionarios fuera de CTxdStore. Validar alpha, mipmaps, liberación y presión de memoria en GPU antes de distribuir.

Activa el registro de texturas en Mods y reinicia. logs/textures.tsv registra hasta 50000 cargas por proceso con hash, nombre, dimensiones, formato RW y referencias antes del reemplazo. La escritura síncrona puede ralentizar el streaming. Desactívala tras la captura.
