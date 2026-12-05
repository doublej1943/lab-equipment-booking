from pathlib import Path
import subprocess,os,json,datetime,hashlib,sys
runtime=Path(__file__).resolve().parent
repo=Path(r'C:\Users\znz\labbooking_c_retest_8acb1d8_20261205')
envroot=runtime/'envs/labbooking-final-c'
evidence=runtime/'closeout-evidence-20261205'
evidence.mkdir(exist_ok=True)
env=os.environ.copy()
env.update(PSYCOPG_IMPL='c',LABBOOKING_PG_BIN=r'C:\Users\znz\labbooking_pr5_c_repro_20261126\edb-verified\pgsql\bin',PYTHONPATH=str(runtime),PYTHONIOENCODING='utf-8',C_CLOSEOUT_EVIDENCE=str(evidence),LABBOOKING_EVIDENCE_DIR=str(evidence/'normal'))
env['PATH']=os.pathsep.join([str(envroot),str(envroot/'Library/bin'),str(envroot/'Scripts'),env['PATH']])
git=['git','-c','safe.directory='+repo.as_posix(),'-C',str(repo)]
sha=subprocess.check_output(git+['rev-parse','HEAD']).decode().strip()
assert sha.startswith('8acb1d8')
mode='risk' if len(sys.argv)>1 and sys.argv[1]=='risk' else 'probes'
metafile=evidence/('risk-execution.json' if mode=='risk' else 'execution.json')
metadata={'commit':sha,'started':datetime.datetime.now().astimezone().isoformat(),'driver_requested':'c','python':str(envroot/'python.exe'),'scope':mode+' only; existing full-load evidence reused'}
metafile.write_text(json.dumps(metadata,indent=2),encoding='utf-8')
commands=[('preflight',[str(envroot/'python.exe'),'-c',"import sys,json,psycopg; from psycopg import pq; from tools.verify_runtime import check_conda_lock; check_conda_lock(); print(json.dumps({'python':sys.version.split()[0],'psycopg':psycopg.__version__,'implementation':pq.__impl__,'libpq':pq.version()})); assert pq.__impl__=='c'"]),('probes',[str(envroot/'python.exe'),'-m','pytest','-q','tests/test_load_evidence.py','-p','closeout_capture','--tb=short','--junitxml='+str(evidence/'probes.xml')])]
if mode=='risk':
    commands=[('risk',[str(envroot/'python.exe'),'-m','pytest','-q','tests/test_c_closeout.py','--tb=short','--junitxml='+str(evidence/'risk.xml')])]
for name,args in commands:
    with (evidence/(name+'.log')).open('w',encoding='utf-8') as stream:
        result=subprocess.run(args,cwd=repo,env=env,stdout=stream,stderr=subprocess.STDOUT)
    print(name,'exit',result.returncode,flush=True)
    metadata[name+'_exit']=result.returncode
    metafile.write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    if result.returncode:
        print((evidence/(name+'.log')).read_text(encoding='utf-8')[-6000:],flush=True)
        break
metadata['finished']=datetime.datetime.now().astimezone().isoformat()
metafile.write_text(json.dumps(metadata,indent=2),encoding='utf-8')
