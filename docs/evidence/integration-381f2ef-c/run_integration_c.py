from pathlib import Path
import subprocess,os,json,datetime,shutil
r=Path(__file__).resolve().parent
repo=Path(r'C:\Users\znz\labbooking_c_integration_381f2ef')
prefix=r/'envs/labbooking-final-c'
out=r/'integration-evidence-381f2ef';out.mkdir(exist_ok=True)
sha='381f2ef0ac726074dd05329e1a1f710438430ba5'
git=['git','-c','safe.directory='+repo.as_posix(),'-C',str(repo)]
assert subprocess.check_output(git+['rev-parse','HEAD']).decode().strip()==sha
assert not subprocess.check_output(git+['diff','5233cb9',sha,'--','labbooking','migrations','conda-win-64.lock'])
env=os.environ.copy();env.update(PSYCOPG_IMPL='c',PYTHONIOENCODING='utf-8',PYTHONPATH=str(r),LABBOOKING_PG_BIN=r'C:\Users\znz\labbooking_pr5_c_repro_20261126\edb-verified\pgsql\bin',LABBOOKING_EVIDENCE_DIR=str(out/'normal'),C_INTEGRATION_EVIDENCE=str(out),C_CLOSEOUT_EVIDENCE=str(out),GITHUB_SHA=sha,LABBOOKING_TEST_COMMIT=sha)
env['PATH']=os.pathsep.join([str(prefix),str(prefix/'Library/bin'),str(prefix/'Scripts'),env['PATH']])
py=str(prefix/'python.exe')
meta={'commit':sha,'start':datetime.datetime.now().astimezone().isoformat(),'driver':'c','product_migrations_lock_unchanged':True,'commands':[]}
def run(name,args):
    with (out/(name+'.log')).open('w',encoding='utf-8') as f:result=subprocess.run([py,*args],cwd=repo,env=env,stdout=f,stderr=subprocess.STDOUT)
    meta['commands'].append({'name':name,'args':args,'exit':result.returncode})
    (out/'execution.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    print(name,'exit',result.returncode,flush=True)
    if result.returncode:print((out/(name+'.log')).read_text(encoding='utf-8')[-4500:],flush=True)
    return result.returncode==0
assert run('preflight',['-c',"import json,sys,psycopg; from psycopg import pq; from tools.verify_runtime import check_conda_lock; check_conda_lock(); print(json.dumps({'python':sys.version.split()[0],'psycopg':psycopg.__version__,'implementation':pq.__impl__,'libpq':pq.version()})); assert pq.__impl__=='c'"])
full=run('full',['-m','pytest','-q','tests','-p','integration_capture','--tb=short','--junitxml='+str(out/'full.xml')])
if full:
    shutil.copyfile(repo/'docs/evidence/closeout-20261205/source/tests/test_c_closeout.py',repo/'tests/test_c_closeout_independent.py')
    shutil.copyfile(repo/'docs/evidence/5233cb9/c_acceptance.py',repo/'tests/test_c_http_independent.py')
    run('independent',['-m','pytest','-q','tests/test_c_closeout_independent.py','tests/test_c_http_independent.py','--tb=short','--junitxml='+str(out/'independent.xml')])
meta['end']=datetime.datetime.now().astimezone().isoformat()
(out/'execution.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
