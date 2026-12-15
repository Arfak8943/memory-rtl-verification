"""Run baseline and three design mutations with reproducible seeds."""
import csv, pathlib, re, shutil, subprocess, sys
ROOT=pathlib.Path(__file__).resolve().parent

def main():
    if not all(shutil.which(x) for x in ('iverilog','vvp')):
        sys.exit('Install Icarus Verilog (iverilog and vvp) first.')
    out=ROOT/'results'; out.mkdir(exist_ok=True)
    rows=[]
    for fault in range(4):
        exe=out/f'fault{fault}.vvp'
        subprocess.run(['iverilog','-g2012','-s','tb',f'-Ptb.FAULT={fault}','-o',str(exe),str(ROOT/'ram.sv'),str(ROOT/'tb.sv')],check=True)
        for seed in (42,123,2026):
            run=subprocess.run(['vvp',str(exe),f'+SEED={seed}'],cwd=out,capture_output=True,text=True)
            log=run.stdout+run.stderr
            (out/f'fault{fault}_seed{seed}.log').write_text(log)
            wave=out/'memory.vcd'
            if wave.exists(): wave.replace(out/f'fault{fault}_seed{seed}.vcd')
            m=re.search(r'SUMMARY checks=(\d+) failures=(\d+)',log)
            checks,failures=map(int,m.groups()) if m else (0,-1)
            ok=checks==640 and ((fault==0 and failures==0 and run.returncode==0) or (fault!=0 and failures>0 and run.returncode!=0))
            rows.append(dict(fault=fault,seed=seed,checks=checks,failures=failures,verified=ok))
    with (out/'summary.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]); writer.writeheader(); writer.writerows(rows)
    for row in rows: print(row)
    return 0 if all(r['verified'] for r in rows) else 1
if __name__=='__main__': sys.exit(main())
