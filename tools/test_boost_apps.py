#!/usr/bin/env python3
"""#685: NVRM_610_BOOST=apps keeps the compositor out of the boost lease.

WindowServer submits every frame, so a burst lease it asks for never lapses and the GPU sits in P3 with the panel on.
Upstream's v3.4.1 fix (nvk/nvk-boost-apps.patch) patched inline lines the Smoother Edition's nvk-perf-boost-burst had
already replaced, and the fork's own policy already keeps WindowServer off the lease by default, so the patch is folded
into nvk-perf-boost-burst: =apps asks it explicitly, the compositor answers with an explicit Metal hint (adaptive)
instead of a lease, and every other client stays on native scaling.

Host test: nvkmd_nvrm_boost_mode is cut out of nvk/nvk-perf-boost-burst.patch and run for each setting and process name.

usage: test_boost_apps.py [repo root]"""
import pathlib, re, subprocess, sys, tempfile

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1])
F = []


def arm(n, ok, d=''):
    print(('ok   ' if ok else 'FAIL ') + n + (f' ({d})' if d else ''))
    if not ok:
        F.append(n)


burst = (root / 'nvk/nvk-perf-boost-burst.patch').read_text()
lines = burst.splitlines()
start = next(i for i, l in enumerate(lines) if l.startswith('+nvkmd_nvrm_boost_mode(int value, const char *process)'))
start -= 1                                   # the '+static int' line above it
assert lines[start] == '+static int', lines[start]
end = start
while lines[end] != '+}':
    end += 1
func = '\n'.join(l[1:] if l.startswith('+') else l for l in lines[start:end + 1])
arm('the boost policy is in nvk-perf-boost-burst, and no second apps patch is left',
    func.count('NVKMD_NVRM_BOOST_') >= 4 and not (root / 'nvk/nvk-boost-apps.patch').exists())
chain = next((l for l in (root / 'build/build_nvk.sh').read_text().splitlines() if 'nvk-perf-boost-burst' in l and l.lstrip().startswith('CHAIN=')), '')
arm('the 3.1 chain carries the patch that owns the policy', 'nvk-perf-boost-burst' in chain)

PROG = r'''
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
enum { NVKMD_NVRM_BOOST_OFF, NVKMD_NVRM_BOOST_BURST, NVKMD_NVRM_BOOST_HOLD, NVKMD_NVRM_BOOST_ADAPTIVE };
%s
static int errors;
static void check(const char *name, int ok) { printf("%%s %%s\n", ok ? "ok  " : "FAIL", name); errors += !ok; }
int main(void) {
    check("=0 is off everywhere", nvkmd_nvrm_boost_mode('0', "WindowServer") == NVKMD_NVRM_BOOST_OFF &&
          nvkmd_nvrm_boost_mode('0', "Safari") == NVKMD_NVRM_BOOST_OFF);
    check("=1 is one lease everywhere", nvkmd_nvrm_boost_mode('1', "WindowServer") == NVKMD_NVRM_BOOST_BURST &&
          nvkmd_nvrm_boost_mode('1', "Safari") == NVKMD_NVRM_BOOST_BURST);
    check("=hold holds everywhere", nvkmd_nvrm_boost_mode('h', "WindowServer") == NVKMD_NVRM_BOOST_HOLD &&
          nvkmd_nvrm_boost_mode('H', "Safari") == NVKMD_NVRM_BOOST_HOLD);
    check("unset: the compositor never asks for a lease, applications do", nvkmd_nvrm_boost_mode(0, "WindowServer") == NVKMD_NVRM_BOOST_OFF &&
          nvkmd_nvrm_boost_mode(0, "Cyberpunk2077") == NVKMD_NVRM_BOOST_BURST);
    check("=apps: the compositor is on explicit Metal hints, applications on native scaling", nvkmd_nvrm_boost_mode('a', "WindowServer") == NVKMD_NVRM_BOOST_ADAPTIVE &&
          nvkmd_nvrm_boost_mode('A', "Safari") == NVKMD_NVRM_BOOST_OFF);
    check("a missing process name is not the compositor", nvkmd_nvrm_boost_mode('a', NULL) == NVKMD_NVRM_BOOST_OFF &&
          nvkmd_nvrm_boost_mode(0, NULL) == NVKMD_NVRM_BOOST_BURST);
    printf("%%s: %%d failures\n", errors ? "FAIL" : "PASS", errors);
    return errors ? 1 : 0;
}
'''


def run(src_fn):
    with tempfile.TemporaryDirectory(prefix='nvk-boost-apps-') as t:
        p = pathlib.Path(t)
        (p / 't.c').write_text(PROG % src_fn)
        r = subprocess.run(['xcrun', 'clang', '-O0', str(p / 't.c'), '-o', str(p / 't')], capture_output=True, text=True, timeout=120)
        if r.returncode:
            print(r.stderr[-1200:]); return None
        return subprocess.run([str(p / 't')], capture_output=True, text=True, timeout=30)


prod = run(func)
arm('the production policy compiles and every count holds', prod is not None and prod.returncode == 0)
if prod is not None:
    print(prod.stdout.rstrip())
control = run(func.replace('return window_server ? NVKMD_NVRM_BOOST_OFF : NVKMD_NVRM_BOOST_BURST;',
                           'return NVKMD_NVRM_BOOST_BURST;'))
arm('control: a policy that leases for the compositor too is caught (#685 measured that)', control is not None and control.returncode != 0)
sys.exit(0 if not F else 1)
