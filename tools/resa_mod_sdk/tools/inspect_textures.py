"""Inspeccion local de PNG, sin cargar el juego."""
from pathlib import Path
import sys
from PIL import Image


def inspect(path):
    with Image.open(path) as im:
        if im.format != 'PNG' or any(n > 2048 or n & (n-1) for n in im.size):
            raise ValueError(f'{path}: dimensiones o formato')
        im.verify()
    with Image.open(path) as im:
        im.load()
        return dict(path=str(path), width=im.width, height=im.height, mode=im.mode,
                    alpha='A' in im.mode or 'transparency' in im.info,
                    rgba_bytes=im.width*im.height*4)


if __name__ == '__main__':
    for p in Path(sys.argv[1]).rglob('*.png'):
        print(inspect(p))
