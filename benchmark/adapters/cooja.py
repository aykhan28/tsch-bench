"""Cooja / Contiki-NG adapter (high-fidelity reference simulator).  [PROPOSED]

Each run gets a private firmware copy: submission `modules`/`sources`/`cflags` are appended to the
Makefile, `defines` replace or extend project-conf.h. Cooja is started headless from its jar with an
explicit --random-seed (same mechanism as scripts/run_cooja.sh).
"""
import glob
import os
import re
import shutil

from .base import WS, Adapter, fill, register

CONTIKI = os.path.join(WS, "repos", "contiki-ng")
COOJA = os.path.join(CONTIKI, "tools", "cooja")
ROUTING = {  # adapter 'routing' -> Makefile MAKE_ROUTING + project-conf defines (a declared scenario deviation)
    "rpl-lite": ("MAKE_ROUTING_RPL_LITE", {}),
    "rpl-classic-storing": ("MAKE_ROUTING_RPL_CLASSIC", {"RPL_CONF_MOP": "RPL_MOP_STORING_NO_MULTICAST"}),
}
PROTECTED_DEFINES = {"TSCH_CONF_DEFAULT_TIMESLOT_TIMING", "TSCH_CONF_DEFAULT_HOPPING_SEQUENCE", "TSCH_CONF_MAC_MAX_FRAME_RETRIES",
                     "TSCH_CONF_MAC_MIN_BE", "TSCH_CONF_MAC_MAX_BE", "QUEUEBUF_CONF_NUM", "RPL_CONF_OF_OCP",
                     "RPL_CONF_DIS_INTERVAL", "SEND_INTERVAL_S"}


def sha256(path):
    import hashlib
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def patched_contiki(patch):
    """Copy of the pinned Contiki-NG tree with one patch applied (adapter key contiki_patch), cached per patch hash.
    Cooja itself (tools/cooja, jar included) is copied unchanged."""
    import subprocess
    import tempfile
    patch = os.path.join(WS, patch)
    dst = os.path.join(tempfile.gettempdir(), "contiki-ng-" + sha256(patch)[:12])
    if not os.path.isdir(dst):
        tmp = "%s.tmp%d" % (dst, os.getpid())
        shutil.copytree(CONTIKI, tmp, ignore=shutil.ignore_patterns(".git"), symlinks=True)
        subprocess.run(["patch", "-p1", "-s", "-i", patch], cwd=tmp, check=True)
        try:
            os.rename(tmp, dst)
        except OSError:            # another worker finished first
            shutil.rmtree(tmp, ignore_errors=True)
    return dst


def java():
    if os.environ.get("COOJA_JAVA"):
        return os.environ["COOJA_JAVA"]
    jdks = sorted(glob.glob(os.path.expanduser("~/.gradle/jdks/eclipse_adoptium-25-*/")))
    return os.path.join(jdks[0], "bin", "java") if jdks else "java"


def apply_conf_lines(text, lines):
    if not lines:
        return text
    block = "#ifndef __ASSEMBLER__\n%s\n#endif\n" % "\n".join(lines)
    return text.replace("#endif /* PROJECT_CONF_H_ */", block + "#endif /* PROJECT_CONF_H_ */")


def apply_defines(text, defines):
    for k, v in defines.items():
        if k in PROTECTED_DEFINES:
            raise ValueError("submission may not redefine %s" % k)
        line = "#define %s %s" % (k, v)
        pat = re.compile(r"^#define\s+%s\b.*$" % re.escape(k), re.M)
        if pat.search(text):
            text = pat.sub(line, text)
        else:
            text = text.replace("#endif /* PROJECT_CONF_H_ */", "#undef %s\n%s\n#endif /* PROJECT_CONF_H_ */" % (k, line))
    return text


@register("cooja")
class CoojaAdapter(Adapter):
    sim = "cooja"

    def prepare(self, spec):
        a = spec.adapter_cfg(self.sim)
        src = os.path.join(WS, spec.scenario["materialization"]["cooja"]["firmware_dir"])
        fw = os.path.join(spec.outdir, "fw")
        os.makedirs(fw, exist_ok=True)
        for f in ("node-root.c", "node-sender.c"):
            shutil.copy(os.path.join(src, f), fw)
        a = fill(a, spec)
        routing = a.get("routing", "rpl-lite")
        make_routing, rdefs = ROUTING[routing]
        conf = apply_defines(open(os.path.join(src, "project-conf.h")).read(), dict(rdefs, **a.get("defines", {})))
        conf = apply_conf_lines(conf, a.get("conf_lines", []))
        open(os.path.join(fw, "project-conf.h"), "w").write(conf)
        mk = open(os.path.join(src, "Makefile")).read()
        contiki = patched_contiki(a["contiki_patch"]) if a.get("contiki_patch") else CONTIKI
        mk = re.sub(r"^CONTIKI = .*$", "CONTIKI = " + contiki, mk, flags=re.M)
        mk = re.sub(r"^MAKE_ROUTING = .*$", "MAKE_ROUTING = " + make_routing, mk, flags=re.M)
        for dst, f in a.get("files", {}).items():
            shutil.copy(os.path.join(WS, f), os.path.join(fw, dst))
        extra = ["# --- benchmark submission: %s ---" % spec.submission["id"]]
        extra += ["MODULES += %s" % m for m in a.get("modules", [])]
        for s in a.get("sources", []):
            shutil.copy(os.path.join(WS, s), fw)
            extra.append("PROJECT_SOURCEFILES += %s" % os.path.basename(s))
        extra += ["CFLAGS += %s" % c for c in a.get("cflags", [])]
        mk = mk.replace("include $(CONTIKI)/Makefile.include", "\n".join(extra) + "\ninclude $(CONTIKI)/Makefile.include")
        open(os.path.join(fw, "Makefile"), "w").write(mk)
        timeout_ms = int(spec.minutes * 60 * 1000)
        csc = open(spec.base_path("cooja", "csc")).read()
        csc = re.sub(r"TIMEOUT\(\d+,", "TIMEOUT(%d," % timeout_ms, csc).replace("[CONFIG_DIR]/../contiki", fw)
        csc_path = os.path.join(spec.outdir, "sim_%s.csc" % spec.profile)
        open(csc_path, "w").write(csc)
        argv = [java(), "-Xms256M", "-Xmx1536M", "--enable-native-access=ALL-UNNAMED", "-jar",
                os.path.join(COOJA, "build", "libs", "cooja.jar"), "--no-gui", "--cooja=" + COOJA,
                "--contiki=" + contiki, "--logdir=" + spec.outdir, "--random-seed=%d" % spec.seed, csc_path]
        return argv, spec.outdir, dict(os.environ)

    def run(self, spec):
        # Cooja adds motes on its simulation thread (Simulation.addMote), so a DirectedGraphMedium can read its edges
        # before the motes exist and the simulation fails to load ("Can not find mote with id" or a
        # ConcurrentModificationException in getMoteWithID). The run never started, so loading it again is safe.
        for _ in range(20):
            meta = super().run(spec)
            out = os.path.join(spec.outdir, "run.stdout")
            txt = open(out, errors="replace").read() if os.path.exists(out) else ""
            load_race = "Exception when loading simulation" in txt and "DirectedGraphMedium.setConfigXML" in txt
            # known Cooja shutdown NPE after the run (LogScriptEngine.deactivateScript, scriptThread null; see
            # benchmark/README.md "Verification of the core"): the run is repeated, as in v1.0
            shutdown_npe = '"this.scriptThread" is null' in txt
            if meta["exit_code"] == 0 or not (load_race or shutdown_npe):
                break
        shutil.rmtree(os.path.join(spec.outdir, "fw", "build"), ignore_errors=True)
        return meta
