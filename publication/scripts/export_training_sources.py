"""Materialize a separate, relocatable historical fit workspace without executing fitting or changing the release."""
import argparse
from pathlib import Path
import shutil
from frozen import PUB,REPO,require
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('out',type=Path);p.add_argument('--native',type=Path,required=True)
    p.add_argument('--data',type=Path,required=True);a=p.parse_args()
    dst=a.out.resolve();require(not dst.exists() and not dst.is_relative_to(REPO),'use a new external directory')
    scripts=dst/'scripts';scripts.mkdir(parents=True)
    for name in ['imitation','collect_traces','exp3_fit','exp5_dagger','exp8_lite_fit','timing']:
        s=(PUB/'history/submission'/(name+'.py.txt')).read_text()
        s=s.replace(";sys.path.insert(0,'/home/user/ccd-final-ml/scripts')",'')
        s=s.replace("Path('/home/user/ccd-final-ml')","Path(__file__).resolve().parents[1]")
        s=s.replace("W='/home/user/ccd-final-ml/'","W=str(Path(__file__).resolve().parents[1])+'/'")
        if name=='exp8_lite_fit':s='from pathlib import Path\n'+s
        (scripts/(name+'.py')).write_text(s)
    (dst/'data').symlink_to(a.data.resolve(),target_is_directory=True)
    b=dst/'ws/ccd-ml/build';b.mkdir(parents=True);(b/'final').symlink_to((a.native/'final').resolve(),target_is_directory=True)
    for sub in ['results','tmp','models']:(dst/sub).mkdir()
    (dst/'README.md').write_text('Historical training workspace. All generated models and traces go here. The publication freeze uses the saved parameters. The original fit was described as scikit-learn 1.9. Exact build and bitwise refit equivalence are unverified.\n')
    print('Wrote sources only. For tracing pointer teachers use CCD_LAYOUT=pointer CCD_FEATURES=F13 FIN_WARM=0.')
if __name__=='__main__':main()
