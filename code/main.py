"""Run the study end to end in this folder: python3 main.py   (after bash fetch_inputs.sh)

Compiles the C dispatch kernels, then runs the scripts in one session in the order the
paper used. Tables are written to this folder; ../results holds the archived ones.
"""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
KERNELS = ["dispatch", "dispatch_starts", "dispatch_ops"]
SCRIPTS = ["setup23.py", "sens23.py", "run_v24_cells.py", "run_v32_cells.py",
           "run_v34_cells.py", "run_v35_cells.py"]

os.chdir(HERE)
for k in KERNELS:
    subprocess.run(["cc", "-O3", "-shared", "-fPIC", "-o", f"{k}.so", f"{k}.c"], check=True)
session = {"__name__": "session"}
for s in SCRIPTS:
    print("running", s, flush=True)
    exec(compile(open(s, encoding="utf-8").read(), s, "exec"), session)
subprocess.run(["python3", "make_fig8.py", "failure_rate.csv", "fig8_availability.png"], check=True)
print("done")
