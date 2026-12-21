# Parches de reSA Android Evolved sobre sa_modern

`0001-resa-android.patch` se aplica sobre `upstream/sa_modern` en el commit `c529eb8` (rama principal de
[sa_modern](https://github.com/gtasa-pc-matching/sa_modern), GPL-3.0):

```
git -C upstream/sa_modern checkout c529eb8
git -C upstream/sa_modern apply ../../patches/sa_modern/0001-resa-android.patch
git -C upstream/sa_modern apply ../../patches/sa_modern/0002-modloader.patch
git -C upstream/sa_modern apply ../../patches/sa_modern/0003-android-gamepads.patch
git -C upstream/sa_modern apply ../../patches/sa_modern/0004-graficos-mipmaps-profundidad.patch
```

Todo va bajo `#ifdef __ANDROID__`:

- plataforma: `funopen`, el modo de pantalla mayor y que los sensores sin VID/PID no cuenten como mando;
- pantalla ancha real, mando por defecto y sin ratón en tercera persona;
- HUD para móvil: radar arriba a la izquierda, escala 1,3×, ayudas centradas, bloque de arma, vida y dinero alineado;
- rendimiento: modos al 85, 75, 67 y 50 % de la pantalla, la resolución de render elegida en el editor
  (`$RESA_RESOLUCION`) y el contador de FPS (`resa_fotograma`);
- CLEO: los ganchos que llaman a `native/sa/android/cleo.cpp` (órdenes 0A8C+, arranque, no guardar los scripts CLEO, GXT propios).

Los parches se aplican en orden y cada uno parte del anterior: un cambio nuevo va en el parche de su tema, generado como la diferencia entre `c529eb8` con los parches anteriores aplicados y el árbol actual. `0004` añade a los pases de gráficos los mipmaps de la imagen y la copia de la profundidad del mundo (ver `docs/modloader/SHADER_API.md`).
