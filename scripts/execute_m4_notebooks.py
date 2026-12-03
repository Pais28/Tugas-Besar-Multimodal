"""Execute the four M4 notebooks using this interpreter, retaining real outputs."""
import json
import argparse
import hashlib
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
deps = ROOT / '.cache/comparison-deps'
if deps.is_dir():
    sys.path.insert(0, str(deps))

import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager
from m4_paths import ROLES, artifact


def run(selected_roles=None):
    for key, relative in [('IPYTHONDIR', '.cache/ipython'),
                          ('JUPYTER_RUNTIME_DIR', '.cache/jupyter-runtime'),
                          ('MPLCONFIGDIR', '.cache/matplotlib')]:
        path = ROOT / relative
        path.mkdir(parents=True, exist_ok=True)
        os.environ[key] = str(path)
    selected_roles = set(selected_roles or ROLES)
    previous = artifact('notebook_validation.json')
    rows = []
    if previous.exists():
        rows = [r for r in json.loads(previous.read_text())['notebooks'] if r['role'] not in selected_roles]
    for role, folder in ROLES.items():
        if role not in selected_roles:
            continue
        files = list(folder.glob('*.ipynb'))
        assert len(files) == 1, files
        path = files[0]
        print(f'Executing {path.relative_to(ROOT)}', flush=True)
        nb = nbformat.read(path, as_version=4)
        nbformat.validate(nb)
        manager = KernelManager(kernel_name='python3')
        manager.kernel_spec.argv = [sys.executable, '-m', 'ipykernel_launcher', '-f', '{connection_file}']
        client = NotebookClient(nb, timeout=600, kernel_manager=manager,
                                resources={'metadata': {'path': str(folder)}}, allow_errors=False)
        start = time.perf_counter()
        try:
            client.execute(cleanup_kc=True)
        finally:
            nbformat.write(nb, path)
        nbformat.validate(nb)
        cells = [cell for cell in nb.cells if cell.cell_type == 'code']
        assert all(cell.execution_count is not None for cell in cells)
        assert not any(out.output_type == 'error' for cell in cells for out in cell.outputs)
        rows.append({'role': role, 'notebook': str(path.relative_to(ROOT)),
                     'code_cells_executed': len(cells), 'elapsed_seconds': time.perf_counter() - start,
                     'notebook_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                     'status': 'passed'})
        print(f'Passed role {role}: {len(cells)} code cells', flush=True)
    artifact('notebook_validation.json').write_text(json.dumps({
        'status': 'passed', 'interpreter': sys.executable,
        'training_mode': 'reuse_existing_checkpoints',
        'evaluation_mode': 'executed_from_checkpoints', 'notebooks': sorted(rows, key=lambda r: r['role']),
    }, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--roles', nargs='+', choices=list(ROLES))
    run(parser.parse_args().roles)
