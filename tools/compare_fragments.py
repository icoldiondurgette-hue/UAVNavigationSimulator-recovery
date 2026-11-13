"""Report function bytecode similarities; not proof of source equivalence."""
import marshal
import types
from pathlib import Path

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
        print(f'{relative}: structural_bytecode_match={signature(original) == signature(extracted)}')
    except (SyntaxError, ValueError) as exc:
        print(f'{relative}: {type(exc).__name__}: {exc}')
