# Runs a stage of the ANSORI excavator build inside Revit. Usage (execute_revit_code):
#   STAGE = "members"; exec(open(r"...\run_exa.py").read())
import System
p = r"D:\BIM TWIN RESEARCH\PAPER_LLM_EXCLUSION_ZONES_AutCon2027\05_code\partD\build_ansori_excavator.py"
g = {"__revit__": __revit__, "__name__": "exa"}
out = []
try:
    exec(compile(System.IO.File.ReadAllText(p), p, "exec"), g)
    if STAGE.startswith("body:"):
        out = g["build_body"](STAGE[5:].split(","))
        raise SystemExit
    if STAGE.startswith("qa:"):
        out = g["build_qa_nested"](STAGE[3:])
        raise SystemExit
    if STAGE.startswith("only:"):
        out = g["build_only"](*STAGE[5:].split(","))
        raise SystemExit
    fn = {"members": "build_members", "body": "build_body", "main": "build_main", "all": "build_all"}[STAGE]
    out = g[fn]()
except SystemExit:
    pass
except Exception as e:
    import traceback
    out = list(g.get("LOG", [])) + ["EXC " + traceback.format_exc()[-1500:]]
for line in out[-90:]:
    print(line)
