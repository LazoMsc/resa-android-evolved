# reSA Mod Development Kit

Ejecuta desde esta carpeta con Python 3.10 o posterior.

    py -m pip install -r requirements.txt
    py tools/validate_mod.py examples/shader_mod
    py tools/inspect_textures.py examples/texture_mod
    py tools/pack_mod.py examples/texture_mod texture.zip

El ZIP debe ser nuevo. El inspector informa tamaño RGBA estimado sin mipmaps. Para crear un paquete copia un ejemplo, cambia id, nombre y versión, valida y empaqueta. Instala desde Mods y reinicia. [Contrato](../../docs/modloader/MODLOADER_API_CONTRACT.md).
