"""Exercise the same release path for first installs, upgrades and rollback."""
import json,sys,tempfile
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
project=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(project/'tools'))
import install as updater

def run():
    report=json.loads((project/'.ref/verified-release.json').read_text(encoding="utf-8"))
    new=updater.version((project/'DeltaSim/DeltaSim.toc').read_bytes())
    src=updater.load(new)
    with tempfile.TemporaryDirectory(prefix="deployment-",dir=project/'.ref') as path:
        root=Path(path).resolve()
        addons=root/'Interface'/'AddOns'
        addons.mkdir(parents=True)
        folder=addons/'DeltaSim'
        with patch.multiple(updater,addon=folder,addons=addons),patch.object(sys,'argv',['install.py','--apply']):
            with patch.object(sys,'argv',['install.py','--apply','--defer-in-game']),patch.object(updater,'game_open',return_value=True):
                try:updater.main()
                except RuntimeError as err:assert "WoW is open" in str(err)
                else:raise AssertionError('Installation while game open')
                assert not folder.exists()
            with patch.object(sys,'argv',['install.py','--apply','--wait-for-exit']),patch.object(updater,'game_open',side_effect=[True,True,False,False,False]),patch.object(updater.time,'sleep') as sleep:
                updater.main()
                sleep.assert_called_once_with(10)
            assert updater.matches(folder,src)
            updater.main()
            assert report['zip']=='DeltaSim-'+new+'.zip'
            marker=folder/'DeltaSim.toc'
            marker.write_bytes(src[marker.name]+b'local edit')
            try:updater.main()
            except RuntimeError as err:assert 'Local changes' in str(err)
            else:raise AssertionError('Modified version accepted')
            assert marker.read_bytes().endswith(b'local edit')
            folder.rename(root/'first-install')
            original=Path.rename
            def fail(self,target):
                if target==folder and self.parent.name.startswith('DeltaSim-stage-'):
                    raise OSError('simulated activation failure')
                return original(self,target)
            for name in ('RogueSim','DeltaSim'):
                prior=addons/name
                prior.mkdir()
                old={name+'.toc':b'## Version: 0.1.0\n','Old.lua':b'-- legacy'}
                for key,data in old.items():(prior/key).write_bytes(data)
                with ZipFile(root/(name+'-0.1.0.zip'),'w') as archive:
                    for key,data in old.items():archive.writestr(name+'/'+key,data)
                with patch.object(updater,'root',root):
                    old=updater.load('0.1.0',name)
                load=updater.load
                def fixture(ver,kind='DeltaSim'):
                    return old if kind==name and ver=='0.1.0' else load(ver,kind)
                with patch.object(updater,'load',fixture):
                    with patch.object(Path,'rename',fail):
                        try:updater.main()
                        except OSError as err:assert str(err)=='simulated activation failure'
                        else:raise AssertionError('Failure injection missed')
                    assert updater.matches(prior,old) and updater.current()==prior
                    updater.main()
                    assert updater.matches(folder,src) and updater.current()==folder
                    assert any(updater.matches(p,old) for p in addons.parent.glob('DeltaSim-backup-*/'+name))
                    folder.rename(root/('from-'+name))
            print("Isolated clean install, legacy replacement, upgrade, refusal and rollback OK")
if __name__=="__main__":run()
