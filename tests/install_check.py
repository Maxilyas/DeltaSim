"""Exercise release deployment, refusal and rollback in an isolated test directory."""
import os,sys,shutil,tempfile
from pathlib import Path
from unittest.mock import patch
project=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(project/'tools'))
import install as updater
def run():
    old=updater.version((updater.addon/'RogueSim.toc').read_bytes())
    new=updater.version((project/'RogueSim/RogueSim.toc').read_bytes())
    if old==new:
        updater.main()
        return
    assert old!=new
    ref=(project/'.ref').resolve()
    work=Path(tempfile.mkdtemp(prefix="deployment-",dir=ref)).resolve()
    assert work.parent==ref and work.name.startswith('deployment-')
    try:
        folder=work/'RogueSim'
        folder.mkdir()
        (folder/'Art').mkdir()
        with patch.object(updater,'addon',folder),patch.object(updater,'addons',work),patch.object(sys,'argv',['install.py','--apply']):
            baseline=updater.load(old)
            for path,data in baseline.items():path.write_bytes(data)
            assert updater.matches(baseline)
            marker=folder/'README.md'
            marker.write_bytes(b'local edit')
            try:updater.main()
            except RuntimeError as err:assert 'Local changes' in str(err)
            else:raise AssertionError('Modified version accepted')
            assert marker.read_bytes()==b'local edit'
            marker.write_bytes(baseline[marker])
            original=updater.write
            written=0
            def fail(path,data):
                nonlocal written
                written+=1
                if written==2:raise OSError('simulated copy failure')
                original(path,data)
            with patch.object(updater,'write',fail):
                try:updater.main()
                except OSError as err:assert str(err)=='simulated copy failure'
                else:raise AssertionError('Failure injection missed')
            assert updater.matches(baseline)
            updater.main()
            assert updater.matches(updater.load(new))
            print("Isolated preflight, interrupted update rollback and redeployment OK")
    finally:
        if work.resolve()==work and work.parent==ref and work.name.startswith('deployment-'):shutil.rmtree(work)
if __name__=="__main__":run()
