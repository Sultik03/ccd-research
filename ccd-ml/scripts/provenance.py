import json,platform,subprocess,importlib.metadata as m,os,hashlib
from pathlib import Path
P=Path(__file__).resolve().parents[1];os.chdir(P)
phase2=json.loads(Path('../ccd-p2/provenance/current.json').read_text())
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
Path('provenance.json').write_text(json.dumps(dict(cpus=sorted(os.sched_getaffinity(0)),timer_cpu=min(os.sched_getaffinity(0)),cgroup_cpu=Path('/sys/fs/cgroup/cpu.max').read_text().strip(),platform=platform.platform(),python=platform.python_version(),cpu=subprocess.check_output(['lscpu'],text=True),solver=phase2['solver'],compiler=subprocess.check_output(['g++','--version'],text=True).splitlines()[0],packages={n:m.version(n) for n in ('numpy','pandas','scipy','scikit-learn','matplotlib')},binaries={str(x):digest(x) for x in Path('build').rglob('*') if x.is_file() and x.name in ('normal','observe','pristine','historical')},protocol_sha=digest(Path('PROTOCOL.md'))),indent=2)+'\n')
