#!/usr/bin/env python3
"""NVK boost defaults, lease renewal and WindowServer's adaptive policy.

Applications default to a boost lease that submissions renew at most once a second. WindowServer submits even on an
idle desktop, so it defaults to the GPU's own clock policy. This compiles the policy from the patch with a simulated
clock and a recording stand-in for the resource manager.

usage: test_nvk_boost_burst.py [patch]   (default nvk/nvk-perf-boost-burst.patch)"""
import pathlib, re, shutil, subprocess, sys, tempfile

root = pathlib.Path(__file__).resolve().parents[1]
patch = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root / "nvk/nvk-perf-boost-burst.patch"
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("ok   " if ok else "FAIL ") + name + (f" ({detail})" if detail else ""))
    fails += 0 if ok else 1


# the text as it reads after the patch: context lines and added lines, not the removed ones
added = "\n".join(l[1:] for l in patch.read_text().split("\n") if l[:1] in (" ", "+") and not l.startswith("+++"))

m = re.search(r"#define NVKMD_NVRM_BOOST_LEASE_S.*?\n}\n", added, re.S)
mode = re.search(r"static int\nnvkmd_nvrm_boost_mode\([^\n]+\)\n\{.*?\n\}\n", added, re.S)
adaptive = re.search(r"int\nnvkmd_nvrm_interactive_boost\([^\n]+\)\n\{.*?\n\}\n", added, re.S)
check("the patch defines nvkmd_nvrm_boost_burst", m is not None)
check("the patch defines nvkmd_nvrm_boost_mode", mode is not None)
check("the patch defines the adaptive RM bridge", adaptive is not None)
if not m or not mode or not adaptive:
    print(f"{fails} failed")
    sys.exit(1)
func = m.group(0)

# --- text arms -----------------------------------------------------------------------------------------------------
hold = re.search(r"if \(pdev->boostMode == NVKMD_NVRM_BOOST_HOLD\) \{.*?\n   \}", added, re.S)
check("the infinite boost at device creation happens only in hold mode",
      hold is not None and "DURATION_INFINITE" in hold.group(0) and "DURATION_INFINITE" not in func)
check("a lease never carries the compute-context flag",
      "CUDA_YES" not in func and "CMD_BOOST_TO_MAX," in func)
check("device creation applies the boost policy to the configured value and process",
      'pdev->boostMode = nvkmd_nvrm_boost_mode(nvrm610_value("BOOST"), getprogname());' in added)
check("command submission calls the lease policy",
      re.search(r"nvkmd_nvrm_dev_api_ctl\(pdev, &rm\);\n\+?\s*\n?\+?\s*nvkmd_nvrm_boost_burst\(pdev\);", patch.read_text()) is not None
      or "nvkmd_nvrm_boost_burst(pdev);" in added)
check("teardown clears a boost that may still be leased or held",
      "__atomic_load_n(&pdev->boostMode, __ATOMIC_RELAXED) != NVKMD_NVRM_BOOST_OFF" in added)
plugin = (root / "plugin/nvmtl_vk.c").read_text()
check("the Metal plugin queries support and uses a bounded maximum hint",
      set(re.findall(r"\bpnvk_interactive_boost\(g_dev,\s*([^)]*)\)", plugin)) == {"0", "2"})

# --- behaviour arms: the function against a simulated clock --------------------------------------------------------
harness = r'''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#include <stdbool.h>
#include "nvmtl_gpu_boost.h"
typedef uint32_t NV_STATUS; typedef uint32_t NvU32; typedef uint32_t NvHandle;
#define NV_OK 0
#define NV2080_CTRL_PERF_BOOST_FLAGS_CMD_BOOST_1LEVEL 1
#define NV2080_CTRL_PERF_BOOST_FLAGS_CMD_BOOST_TO_MAX 2
#define NV2080_CTRL_PERF_BOOST_FLAGS_CUDA_YES 1
#define NV2080_CTRL_CMD_PERF_BOOST 0x2080200a
typedef struct { NvU32 flags; NvU32 duration; } NV2080_CTRL_PERF_BOOST_PARAMS;
struct NvRmApi { int fd; NvHandle hClient; const char *nodeName; };
enum { NVKMD_NVRM_BOOST_OFF, NVKMD_NVRM_BOOST_BURST, NVKMD_NVRM_BOOST_HOLD, NVKMD_NVRM_BOOST_ADAPTIVE };
struct nvkmd_pdev { char unused; };
struct nvkmd_dev { struct nvkmd_pdev *pdev; };
struct nvkmd_nvrm_pdev {
    struct nvkmd_pdev base;
    int boostMode; uint64_t boostRenewNs; NvHandle hSubdevice, hClient; int ctlFd; char *devName;
};
static struct nvkmd_nvrm_pdev *nvkmd_nvrm_pdev(struct nvkmd_pdev *p) { return (struct nvkmd_nvrm_pdev *)p; }
static uint64_t g_now;
static uint64_t os_time_get_nano(void) { return g_now; }
static bool nvkmd_nvrm_diag_on(void) { return false; }
static void nvkmd_nvrm_dev_api_ctl(struct nvkmd_nvrm_pdev *p, struct NvRmApi *rm) { rm->fd = p->ctlFd; rm->hClient = p->hClient; }
static int g_calls, g_bad; static unsigned g_flags, g_dur; static NV_STATUS g_rc; static int g_refuse_1level;
static pthread_mutex_t g_mu = PTHREAD_MUTEX_INITIALIZER;
static NV_STATUS nvRmApiControl(struct NvRmApi *rm, NvHandle h, NvU32 cmd, void *p, NvU32 n)
{
    NV2080_CTRL_PERF_BOOST_PARAMS *bp = p;
    pthread_mutex_lock(&g_mu);
    g_calls++; g_flags = bp->flags; g_dur = bp->duration;
    if (cmd != NV2080_CTRL_CMD_PERF_BOOST || n != sizeof *bp) g_bad++;
    pthread_mutex_unlock(&g_mu);
    /* a card that knows only BOOST_TO_MAX (Ada returns INVALID_ARGUMENT for 1LEVEL) */
    if (g_refuse_1level && bp->flags == NV2080_CTRL_PERF_BOOST_FLAGS_CMD_BOOST_1LEVEL) return 0x1f;
    return g_rc;
}
''' + mode.group(0) + func + adaptive.group(0) + r'''
static struct nvkmd_nvrm_pdev P;
static void reset(int mode) { P.boostMode = mode; P.boostRenewNs = 0; g_calls = 0; g_rc = NV_OK; g_refuse_1level = 0; g_now = 1000000000ull; }
static void *hammer(void *a) { for (int i = 0; i < 20000; i++) nvkmd_nvrm_boost_burst(&P); return a; }
int main(void)
{
    const uint64_t S = 1000000000ull, MS = 1000000ull;
    /* idle: no submissions, no calls */
    reset(NVKMD_NVRM_BOOST_BURST); g_now += 60 * S;
    printf("idle %d\n", g_calls);
    reset(nvkmd_nvrm_boost_mode(-1, "WindowServer"));
    for (int i = 0; i < 6000; i++) {
        g_now += 10 * MS;
        nvkmd_nvrm_boost_burst(&P);
    }
    printf("desktop %d\n", g_calls);
    printf("defaults %d %d %d %d\n", nvkmd_nvrm_boost_mode(-1, "WindowServerHelper"),
           nvkmd_nvrm_boost_mode(-1, NULL), nvkmd_nvrm_boost_mode(0, "WindowServer"),
           nvkmd_nvrm_boost_mode('?', "WindowServer"));
    printf("overrides %d %d %d %d %d\n", nvkmd_nvrm_boost_mode('1', "WindowServer"),
           nvkmd_nvrm_boost_mode('h', "WindowServer"), nvkmd_nvrm_boost_mode('H', "WindowServer"),
           nvkmd_nvrm_boost_mode('0', "WindowServer"), nvkmd_nvrm_boost_mode('0', "Game"));
    /* steady work: a submission every millisecond for 10 s */
    reset(nvkmd_nvrm_boost_mode(-1, "Game")); uint64_t last = 0, worst = 0; int lastcalls = 0;
    for (int i = 0; i < 10000; i++) { g_now += MS; nvkmd_nvrm_boost_burst(&P);
        if (g_calls != lastcalls) { if (last) { uint64_t gap = g_now - last; if (gap > worst) worst = gap; } last = g_now; lastcalls = g_calls; } }
    printf("steady %d flags %u dur %u bad %d worstgap_ms %llu\n", g_calls, g_flags, g_dur, g_bad, (unsigned long long)(worst / MS));
    /* a burst, silence, another burst */
    reset(NVKMD_NVRM_BOOST_BURST); nvkmd_nvrm_boost_burst(&P); g_now += 30 * S; nvkmd_nvrm_boost_burst(&P);
    printf("bursts %d\n", g_calls);
    /* two submissions inside one second */
    reset(NVKMD_NVRM_BOOST_BURST); nvkmd_nvrm_boost_burst(&P); g_now += 400 * MS; nvkmd_nvrm_boost_burst(&P);
    printf("quick %d\n", g_calls);
    /* off and hold never ask per submission */
    reset(NVKMD_NVRM_BOOST_OFF);  for (int i = 0; i < 100; i++) { g_now += S; nvkmd_nvrm_boost_burst(&P); } printf("off %d\n", g_calls);
    reset(NVKMD_NVRM_BOOST_HOLD); for (int i = 0; i < 100; i++) { g_now += S; nvkmd_nvrm_boost_burst(&P); } printf("hold %d\n", g_calls);
    /* the resource manager refuses: ask once, then stop */
    reset(NVKMD_NVRM_BOOST_BURST); g_rc = 0x56; for (int i = 0; i < 20; i++) { g_now += 2 * S; nvkmd_nvrm_boost_burst(&P); }
    printf("refused %d mode %d\n", g_calls, P.boostMode);
    /* eight threads submitting at the same instant: one renewal */
    reset(NVKMD_NVRM_BOOST_BURST); pthread_t t[8];
    for (int i = 0; i < 8; i++) pthread_create(&t[i], 0, hammer, 0);
    for (int i = 0; i < 8; i++) pthread_join(t[i], 0);
    printf("threads %d\n", g_calls);

    const int ws_mode = nvkmd_nvrm_boost_mode('a', "WindowServer");
    reset(ws_mode);
    struct nvkmd_dev dev = { &P.base };
    const int supported = nvkmd_nvrm_interactive_boost(&dev, 0);
    const int invalid = nvkmd_nvrm_interactive_boost(&dev, 3);
    nvkmd_nvrm_boost_burst(&P);
    printf("adaptive_mode %d %d %d\n", supported, invalid, g_calls);

    reset(nvkmd_nvrm_boost_mode('a', "Game"));
    for (int i = 0; i < 6000; ++i) {
        g_now += 10 * MS;
        nvkmd_nvrm_boost_burst(&P);
    }
    printf("adaptive_app %d %d %d\n", g_calls, P.boostMode, nvkmd_nvrm_interactive_boost(&dev, 0));
    reset(ws_mode);

    struct nvmtl_gpu_boost policy = {0};
    unsigned background_requests = 0;
    for (int i = 0; i < 1500; ++i)
        background_requests += nvmtl_boost_note_hid(&policy, S + i * 40 * MS, S);
    printf("adaptive_idle %u\n", background_requests);

    policy = (struct nvmtl_gpu_boost){0};
    const bool first_poll = nvmtl_boost_poll_hid(&policy, S);
    const bool first_hint = nvmtl_boost_note_hid(&policy, S, MS);
    const bool early_poll = nvmtl_boost_poll_hid(&policy, S + MS);
    const bool next_poll = nvmtl_boost_poll_hid(&policy, S + 40 * MS);
    if (first_hint) nvkmd_nvrm_interactive_boost(&dev, 1);
    printf("adaptive_input %d %d %d %d %u %u\n",
           first_poll, early_poll, next_poll, first_hint, g_flags, g_dur);

    /* A second input edge inside the active lease and a long drag never renew it. */
    const bool quiet_during_lease = nvmtl_boost_note_hid(&policy, S + 160 * MS, 120 * MS);
    const bool edge_during_lease = nvmtl_boost_note_hid(&policy, S + 200 * MS, MS);
    unsigned drag_requests = 0;
    for (int i = 1; i <= 60; ++i)
        drag_requests += nvmtl_boost_note_hid(&policy, S + (200 + i * 40) * MS, MS);
    printf("adaptive_drag %d %d %u\n", quiet_during_lease, edge_during_lease, drag_requests);

    const bool quiet = nvmtl_boost_note_hid(&policy, 4 * S, 200 * MS);
    const bool next_interaction = nvmtl_boost_note_hid(&policy, 4 * S + 40 * MS, MS);
    const bool after_submit_gap = nvmtl_boost_note_hid(&policy, 6 * S, MS);
    printf("adaptive_resume %d %d %d\n", quiet, next_interaction, after_submit_gap);

    /* one level is refused by this card: the same hint retries as a one-second maximum lease */
    reset(ws_mode); g_refuse_1level = 1;
    const int fallback = nvkmd_nvrm_interactive_boost(&dev, 1);
    printf("adaptive_1level_fallback %d %d %u %u %d\n", fallback, P.boostMode, g_flags, g_dur, g_calls);

    reset(ws_mode); g_rc = 0x56;
    const int refused = nvkmd_nvrm_interactive_boost(&dev, 1);
    const int after_refusal = nvkmd_nvrm_interactive_boost(&dev, 1);
    printf("adaptive_refused %d %d %d %d\n", refused, after_refusal, P.boostMode, g_calls);
    return 0;
}
'''

cc = shutil.which("clang") or shutil.which("cc")
if not cc:
    print("skip: no C compiler")
    sys.exit(0 if not fails else 1)
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    (d / "h.c").write_text(harness)
    r = subprocess.run([cc, "-O1", "-Wall", "-Wno-unused-function", "-I", str(root / "plugin"),
                        "-o", str(d / "h"), str(d / "h.c"), "-lpthread"],
                       capture_output=True, text=True)
    check("the patch's function compiles", r.returncode == 0, r.stderr.strip()[-300:])
    if r.returncode == 0:
        out = subprocess.run([str(d / "h")], capture_output=True, text=True, timeout=60).stdout
        v = {l.split()[0]: l.split()[1:] for l in out.strip().split("\n")}
        check("an idle process asks for nothing", v["idle"] == ["0"], out)
        check("continuous WindowServer submissions send no boost requests by default", v["desktop"] == ["0"])
        check("missing process names and other clients default to burst, and invalid values use the process default",
              v["defaults"] == ["1", "1", "0", "0"])
        check("explicit burst, hold and off settings override the process default",
              v["overrides"] == ["1", "2", "2", "0", "0"])
        s = v["steady"]
        check("ten seconds of steady submission renew about once a second (10 or 11 calls)", 10 <= int(s[0]) <= 11, s[0])
        check("each renewal is BOOST_TO_MAX with a 3 s lease and no compute flag", s[2] == "2" and s[4] == "3" and s[6] == "0",
              f"flags {s[2]} duration {s[4]}")
        check("a busy process renews well inside the lease (worst gap under 1.1 s)", int(s[8]) < 1100, f"{s[8]} ms")
        check("work after 30 s of silence asks again (2 calls for 2 bursts)", v["bursts"] == ["2"], v["bursts"][0])
        check("two submissions within one second ask once", v["quick"] == ["1"], v["quick"][0])
        check("off asks for nothing", v["off"] == ["0"], v["off"][0])
        check("hold asks for nothing per submission", v["hold"] == ["0"], v["hold"][0])
        check("a refusal is asked once and then the policy switches itself off", v["refused"] == ["1", "mode", "0"], " ".join(v["refused"]))
        check("eight threads submitting at once renew once", v["threads"] == ["1"], v["threads"][0])
        check("adaptive WindowServer requires a hint before it sends a request",
              v["adaptive_mode"] == ["1", "0", "0"])
        check("continuous app submissions in adaptive mode leave clock scaling to the GPU",
              v["adaptive_app"] == ["0", "0", "0"])
        check("periodic submissions without input send no adaptive request", v["adaptive_idle"] == ["0"])
        check("first input requests one level for one second and polling is rate-limited",
              v["adaptive_input"] == ["1", "0", "1", "1", "1", "1"])
        check("input inside the active lease and sustained dragging do not renew boost",
              v["adaptive_drag"] == ["0", "0", "0"])
        check("fresh input rearms after sampled inactivity or a gap in submissions",
              v["adaptive_resume"] == ["0", "1", "1"])
        check("a refused one-level hint retries as a one-second maximum lease and stays adaptive",
              v["adaptive_1level_fallback"] == ["1", "3", "2", "1", "2"], " ".join(v["adaptive_1level_fallback"]))
        check("adaptive requests stop after both one-level and maximum are refused", v["adaptive_refused"] == ["0", "0", "0", "2"])

print(f"{fails} failed" if fails else "all passed")
sys.exit(1 if fails else 0)
