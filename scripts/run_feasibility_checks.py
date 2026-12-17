"""Run dependent audit checks sequentially, retaining bounded logs locally."""
import os,pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parents[1]
out=pathlib.Path(os.environ['DEALPROOF_AUDIT_OUT'])
for script in ['verify_audit_summary.py','profile_feasibility.py','check_formats.py','inspect_cases.py','check_portfolio_join.py','complete_feasibility.py','verify_feasibility.py','verify_current_sources.py']:
 log=out/('profile_run.log' if script=='profile_feasibility.py' else script.replace('.py','.log'))
 print('Running '+script,flush=True)
 with log.open('w') as f:
  result=subprocess.run([sys.executable,str(root/'scripts'/script)],stdout=f,stderr=subprocess.STDOUT,env=os.environ)
 if result.returncode:
  print('FAILED: '+script+'; inspect local log',flush=True)
  sys.exit(result.returncode)
 print('PASS: '+script,flush=True)
