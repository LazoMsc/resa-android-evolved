import configparser
import json
import re
import sys
from pathlib import Path
import jsonschema
from inspect_textures import inspect


def validate(root):
    root = root.resolve()

    def resource(name):
        p = (root/name).resolve()
        if not p.is_relative_to(root) or not p.is_file():
            raise ValueError(f'Recurso invalido: {name}')
        return p

    def read(name):
        path = resource(name+'.json')
        if path.stat().st_size > 262144:
            raise ValueError(name)
        obj = json.loads(path.read_text(encoding='utf8'))
        schema = Path(__file__).resolve().parents[1]/'schemas'/(name+'.schema.json')
        jsonschema.validate(obj, json.loads(schema.read_text()))
        return obj

    files = []
    for p in sorted(root.rglob('*')):
        if p.is_symlink():
            raise ValueError(p)
        if not p.is_file():
            continue
        rel = p.relative_to(root)
        if (len(rel.as_posix()) > 240 or p.suffix.lower() in {'.so','.dll','.asi','.exe','.apk','.dex','.jar','.cleo'}
                or any(not re.fullmatch('[a-zA-Z0-9_ -][a-zA-Z0-9_ .-]*', part) for part in rel.parts)):
            raise ValueError(rel)
        files.append(rel)
    if (len(files)>4096 or len({str(p).lower() for p in files})!=len(files)
            or sum((root/p).stat().st_size for p in files)>268435456):
        raise ValueError('Limites ZIP')
    if (root/'mod.json').exists():
        doc = read('mod')
        for key in ('dependencies','conflicts'):
            if doc['id'] in doc.get(key,[]):
                raise ValueError(key)
        for name in doc.get('modules',{}).values():
            resource(name)
    if (root/'textures.json').exists():
        for row in read('textures')['textures']:
            inspect(resource(row['replacement']))
    for p in (root/'textures/replace').glob('*.png'):
        inspect(p)
    for ini in root.rglob('resa_graficos.ini'):
        cfg = configparser.ConfigParser(interpolation=None, inline_comment_prefixes=(';',))
        cfg.read(ini,encoding='utf8')
        for section in cfg.sections():
            if section.lower().startswith('pase'):
                resource(ini.parent/cfg[section]['shader'])
    return files


if __name__ == '__main__':
    print(len(validate(Path(sys.argv[1]))), 'archivos validados')
