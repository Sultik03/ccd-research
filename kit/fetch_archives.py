from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
from urllib.parse import quote

ARCHIVES = {
    "armadillo-rollers": (3, "armadillo-rollers"),
    "cloth-ball": (4, "cloth-ball"), "cloth-funnel": (5, "cloth-funnel"),
    "n-body-simulation": (6, "n-body-simulation"),
    "rod-twist": (7, "rod-twist-boxes+queries+mma_bool+roots"),
    "puffer-ball": (8, "puffer-ball-boxes+queries+mma_bool+roots"),
}
def fetch(item):
    scene, (i, stem) = item
    folder = Path("archives"); folder.mkdir(exist_ok=True)
    dst = folder / (scene + ".tar.gz")
    if dst.exists(): return
    url = f"https://archive.nyu.edu/bitstream/2451/74508/{i}/{quote(stem)}.tar.gz"
    temp = dst.with_suffix(".part")
    subprocess.run(["curl","-fLsS","--retry","3",url,"-o",str(temp)],check=True)
    temp.rename(dst)
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex: list(ex.map(fetch, ARCHIVES.items()))
