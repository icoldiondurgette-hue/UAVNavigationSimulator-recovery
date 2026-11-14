"""Report function bytecode similarities; not proof of source equivalence."""
import marshal
import types
import argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--details', action='store_true')
args = parser.parse_args()

def differences(old, new, path):
    for name in ('co_code', 'co_names', 'co_varnames', 'co_argcount', 'co_kwonlyargcount'):
        if getattr(old, name) != getattr(new, name):
            print(f'  {path}: {name} differs')
    if len(old.co_consts) != len(new.co_consts):
        print(f'  {path}: constants count {len(old.co_consts)} != {len(new.co_consts)}')
    for i, (a, b) in enumerate(zip(old.co_consts, new.co_consts)):
        if isinstance(a, types.CodeType) and isinstance(b, types.CodeType):
            differences(a, b, f'{path}/{a.co_name}')
        elif a != b and not (i == 0 and isinstance(a, str) and isinstance(b, str)):
            print(f'  {path}: constant {i} differs: {repr(a)[:120]} != {repr(b)[:120]}')

root = Path(__file__).resolve().parents[1]
fragments, runtime = root / 'recovered_fragments', root / 'recovered_runtime'
for source in sorted(fragments.rglob('*.py')):
    relative = source.relative_to(fragments)
    binary = (runtime / relative).with_suffix('.pyc')
    if not binary.exists():
        continue
    try:
        original = marshal.loads(binary.read_bytes()[16:])
        extracted = compile(source.read_text(encoding='utf-8'), str(source), 'exec')
        def signature(code):
            constants = []
            for index, value in enumerate(code.co_consts):
                if isinstance(value, types.CodeType):
                    constants.append(signature(value))
                elif index == 0 and isinstance(value, str):
                    constants.append('<possible-docstring>')
                else:
                    constants.append(value)
            return (code.co_name, code.co_code, code.co_names, code.co_varnames,
                    code.co_argcount, code.co_kwonlyargcount, tuple(constants))
        match = signature(original) == signature(extracted)
        print(f'{relative}: structural_bytecode_match={match}')
        if args.details and not match:
            differences(original, extracted, str(relative))
    except (SyntaxError, ValueError) as exc:
        print(f'{relative}: {type(exc).__name__}: {exc}')
