# Manifiesto opcional

Guarda mod.json UTF-8 de hasta 256 KiB en la raíz. Requiere schema_version 1, id en minúsculas, name y version. author se muestra en Mods. modloader_version admite 1.0 y 2.0. El único mínimo GLES admitido es 2.0. Ver [esquema](../../tools/resa_mod_sdk/schemas/mod.schema.json).

priority es un entero con signo de 32 bits, por defecto cero. Gana el mayor y luego el nombre de carpeta sin distinguir mayúsculas. enabled vale true por defecto. dependencies y conflicts son listas de IDs. Los ciclos, duplicados activos y requisitos ausentes bloquean la carga. El conflicto favorece al primero y se revalidan dependencias sin volver a elegir perdedores. Una dependencia exige presencia activa, sin cambiar la prioridad. Sin rangos de versión, perfiles ni dependencias opcionales. modules solo sirve para validar referencias en el SDK. El motor busca nombres convencionales.
