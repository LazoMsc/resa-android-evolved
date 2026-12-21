from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED
from validate_mod import validate

root, output = (Path(p).resolve() for p in sys.argv[1:])
if output.is_relative_to(root) or not (root/'mod.json').is_file():
    raise ValueError('Usa un destino externo y un mod con manifiesto')
files = validate(root)
with ZipFile(output,'x',ZIP_DEFLATED) as archive:
    for name in files:
        archive.write(root/name, name.as_posix())
