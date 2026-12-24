# Integração Android e Rainbomizer sobre sa_modern

A base é o commit `c529eb8dd5359a9b8cc37e512fc392ffc7ebf9f2` de
[sa_modern](https://github.com/Almamu/sa_modern), sob GPL-3.0.

## Patches de plataforma

Os arquivos `0001` a `0004` permanecem como patches porque representam as adaptações Android do port:

- plataforma Android, tela e entrada;
- ModLoader;
- suporte a gamepads;
- correções gráficas de mipmaps e profundidade.

Eles são aplicados em ordem sobre o commit upstream fixado.

## Implementação Rainbomizer

A implementação Rainbomizer não usa mais patches diff. Os arquivos-fonte completos ficam em
`overlays/sa_modern/src/Game/` e são instalados por:

```sh
python3 scripts/install_rainbomizer_overlay.py upstream/sa_modern
```

O instalador valida o manifesto de nove arquivos, copia cada arquivo para o caminho correspondente
no checkout e compara os bytes após a cópia. Assim, alterações de linhas no upstream não provocam
falhas de contexto ou de contagem de hunks.

Para adicionar ou modificar uma integração Rainbomizer, edite o arquivo completo correspondente
dentro de `overlays/sa_modern/` e atualize o manifesto do instalador se um novo arquivo for incluído.
