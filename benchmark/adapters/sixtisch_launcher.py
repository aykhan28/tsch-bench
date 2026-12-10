#!/usr/bin/env python3
"""Run the unmodified 6TiSCH Simulator, optionally registering a plugin SchedulingFunction class first.  [PROPOSED]

  sixtisch_launcher.py --config=<config.json> [--plugin=/abs/path/file.py:ClassName]

The class is set as an attribute of SimEngine.Mote.sf, where the SchedulingFunction factory resolves
'SchedulingFunction<sf_class>' (sf.py:22-26). runSim.py is then executed as __main__ in this process.
"""
import importlib.util
import os
import runpy
import sys

WS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SIM = os.path.join(WS, "repos", "6tisch-simulator")


def main():
    plugin = [a for a in sys.argv[1:] if a.startswith("--plugin=")]
    rest = [a for a in sys.argv[1:] if not a.startswith("--plugin=")]
    sys.path.insert(0, SIM)
    sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))  # sixtisch_sdk for plugins
    if plugin:
        path, cls_name = plugin[0].split("=", 1)[1].rsplit(":", 1)
        import SimEngine.Mote.sf as sfmod
        spec = importlib.util.spec_from_file_location("bench_sf_plugin", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        cls = getattr(mod, cls_name)
        assert cls_name.startswith("SchedulingFunction"), cls_name
        setattr(sfmod, cls_name, cls)
    sys.argv = [os.path.join(SIM, "bin", "runSim.py")] + rest
    runpy.run_path(sys.argv[0], run_name="__main__")


if __name__ == "__main__":
    main()
