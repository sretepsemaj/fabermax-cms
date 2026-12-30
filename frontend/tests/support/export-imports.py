"""Inspect the export service's Node command and collect the pages it stages for Astro."""
import ast
import json
import os
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch


def node_entries(caller):
    """Recognize subprocess.run(["node", str(frontend / "..."), ...])."""
    for call in ast.walk(ast.parse(caller.read_text(), filename=str(caller))):
        if not isinstance(call, ast.Call) or ast.unparse(call.func) != 'subprocess.run' or not call.args:
            continue
        argv = call.args[0]
        if not isinstance(argv, (ast.List, ast.Tuple)) or len(argv.elts) < 2:
            continue
        node, script = argv.elts[:2]
        if not isinstance(node, ast.Constant) or node.value != 'node':
            continue
        if isinstance(script, ast.Call) and ast.unparse(script.func) == 'str' and len(script.args) == 1:
            script = script.args[0]
        parts = []
        while isinstance(script, ast.BinOp) and isinstance(script.op, ast.Div):
            if not isinstance(script.right, ast.Constant) or not isinstance(script.right.value, str):
                break
            parts.insert(0, script.right.value)
            script = script.left
        if parts and isinstance(script, ast.Name) and script.id == 'frontend':
            yield '/'.join(parts)
        elif isinstance(script, ast.Constant) and isinstance(script.value, str) and any(
            kw.arg == 'cwd' and ast.unparse(kw.value) == 'frontend' for kw in call.keywords
        ):
            yield script.value
        else:
            raise ValueError(f'Unrecognized Node script in {caller}:{call.lineno}')


def staged_pages(frontend, temp):
    from app.services.export import builder

    pages = {}
    source = frontend / 'src/pages'
    scratch = temp / 'frontend'
    shutil.copytree(source, scratch / 'src/pages')
    (temp / 'site.json').write_text('{}')

    def collect(*, export_src_dir, **kwargs):
        for page in (export_src_dir / 'pages').rglob('*'):
            if page.suffix not in {'.astro', '.ts', '.js'} or not page.is_file():
                continue
            path = page.relative_to(export_src_dir)
            original = frontend / 'src' / path
            if not original.is_file() or original.read_bytes() != page.read_bytes():
                pages[f'src/{path.as_posix()}'] = page.read_text()

    # Run the real staging logic, stopping at the Astro invocation. Neither the
    # drawing checker nor a database/build is needed to observe these imports.
    with patch.object(builder, 'FRONTEND_ROOT', scratch), patch.object(builder, 'check_picture_first'), \
         patch.object(builder, '_run_static_build', collect):
        builder.build_static_astro_export(snapshot_dir=temp, public_dir=temp / 'public', dist_dir=temp / 'dist',
                                          workspace=temp / 'workspace', public_site_url='https://export.invalid')
    return pages


def main(frontend):
    backend = frontend.parent / 'backend'
    service = backend / 'app/services/export'
    checker = service / 'picture_first.py'
    with TemporaryDirectory() as tmp:
        temp = Path(tmp)
        os.environ.update(DATA_DIR=str(temp / 'data'), DB_PATH=str(temp / 'db'), DATABASE_URL='sqlite:///:memory:')
        sys.path.insert(0, str(backend))
        print(json.dumps({'entries': list(node_entries(checker)) if checker.is_file() else [],
                          'pages': staged_pages(frontend, temp) if (service / 'builder.py').is_file() else {}}))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
