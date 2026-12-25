"""Make a COPY of main.c write scenes, sprites and snow to /xmas/vlog.txt, for video captions. log_patch.py COPY/main.c"""
import sys
from pathlib import Path
p=Path(sys.argv[1]); s=p.read_text(encoding="utf8")
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
rep("static void start(uint8_t i)\n{", '''static uint8_t vf;
static void vlog(char c, int a, int b, int d, int e) { static char ln[48]; if (vf) mos_fwrite(vf, ln, (uint24_t)sprintf(ln, "%c %d %d %d %d\\n", c, a, b, d, e)); }
static void start(uint8_t i)
{''')
rep("gt[i] = 0; busy |= GM[i].res; running++;","gt[i] = 0; busy |= GM[i].res; running++; vlog('S', i, 0, 0, 0);")
rep("if (!go) { cool[i]","if (!go) { vlog('E', i, gt[i], 0, 0); cool[i]")
rep("prof(8); sprites_out(); prof(9);","""prof(8); sprites_out(); prof(9);
        { static uint16_t lt; if ((uint16_t)(T - lt) >= 30) { uint8_t q, c = 0; lt = T; for (q = 0; q < SP_N; q++) c += S[q].ovis; vlog('T', c, prog, song, weather); } }""")
rep("    t0 = last = heard = getsysvar_time();\n","    vf = mos_fopen(\"/xmas/vlog.txt\", FA_WRITE | FA_CREATE_ALWAYS); vlog('N', SP_N, GN, fast, probe_);\n    t0 = last = heard = getsysvar_time();\n")
p.write_text(s,encoding="utf8",newline="\n")
