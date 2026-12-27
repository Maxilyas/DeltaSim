"""Run independent test functions side by side, one process each, and keep their output apart. DELTASIM_CORES: how many at once,
instead of every core of the machine."""
import io,os,sys,traceback
from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout
from importlib import import_module

def one(job):
    module,name,args=job
    out=io.StringIO()
    try:
        with redirect_stdout(out):getattr(import_module(module),name)(*args)
        return True,out.getvalue()
    except Exception:
        return False,out.getvalue()+traceback.format_exc()

def run(module,jobs):
    """jobs: (function name, arguments). Prints in order and fails after the last one."""
    failed=[]
    with ProcessPoolExecutor(max_workers=min(len(jobs),int(os.environ.get('DELTASIM_CORES') or os.cpu_count() or 1))) as pool:
        for job,(ok,text) in zip(jobs,pool.map(one,[(module,n,a) for n,a in jobs])):
            print(text,end='' if text.endswith('\n') else '\n',flush=True)
            if not ok:failed.append(job[0]+str(job[1]))
    if failed:sys.exit('Failed: '+', '.join(failed))
