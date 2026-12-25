# SPDX-License-Identifier: MIT
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "launcher/unreal-fab-fix"
CEF = "128.4.13+ge76af7e+chromium-128.0.6613.138"
OVERRIDE = "-ini:Engine:[ConsoleVariables]:r.CEFGPUAcceleration="
DESKTOP = "unreal-fab-linux-fix.desktop"


@unittest.skipIf(os.geteuid() == 0, "Run functional tests as an unprivileged user")
class LauncherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="uefab-")
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.home = root / "home"
        self.home.mkdir()
        self.env = dict(os.environ, HOME=str(self.home),
                        XDG_CONFIG_HOME=str(self.home / ".config"),
                        XDG_DATA_HOME=str(self.home / ".local/share"))
        self.env.pop("LD_PRELOAD", None)
        self.engine = root / "UE_5.6.1"
        self.editor = self.engine / "Engine/Binaries/Linux/UnrealEditor"
        self.lib = self.engine / "Engine/Binaries/ThirdParty/CEF3/Linux" / CEF / "libcef.so"
        self.build = self.engine / "Engine/Build/Build.version"
        for p in (self.editor, self.lib, self.build):
            p.parent.mkdir(parents=True, exist_ok=True)
        self.build.write_text(json.dumps(dict(MajorVersion=5, MinorVersion=6, PatchVersion=1)))
        # Use an actual minimal ELF editor and preload library; no Epic files.
        cc = shutil.which("cc")
        if not cc:
            self.fail("C compiler required for the test fixture")
        c = root / "editor.c"
        c.write_text('#include <stdio.h>\n#include <stdlib.h>\nint main(int n,char**v){printf("PRELOAD=%s\\n",getenv("LD_PRELOAD"));for(int i=1;i<n;i++)puts(v[i]);return 0;}\n')
        subprocess.run([cc, str(c), "-o", str(self.editor)], check=True)
        c.write_text('#include <stdio.h>\n__attribute__((constructor)) static void init(void){puts("MOCK_CEF_LOADED");}\n')
        subprocess.run([cc, "-shared", "-fPIC", str(c), "-o", str(self.lib)], check=True)
        self.config = self.home / ".config/unreal-fab-linux-fix/config.json"
        self.bin = self.home / ".local/bin/unreal-fab-fix"
        self.app = self.home / ".local/share/applications" / DESKTOP

    def run_tool(self, *args, path=TOOL, ok=True, env=None):
        r = subprocess.run([str(path), *map(str,args)], env=env or self.env,
                           text=True, capture_output=True)
        self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def install(self, *args):
        return self.run_tool("install", "--engine", self.engine, *args)

    def test_install_launch_uninstall(self):
        original = self.home / "Desktop/Unreal Engine.desktop"
        original.parent.mkdir()
        original.write_text("ORIGINAL")
        self.install("--desktop")
        self.assertTrue(self.bin.is_file())
        self.assertTrue(self.config.is_file())
        self.assertTrue(self.app.is_file())
        self.assertIn("Fab Fix", self.app.read_text())
        self.assertTrue((original.parent / DESKTOP).is_file())
        self.assertEqual(self.config.stat().st_mode & 0o777, 0o600)
        project = "/some folder/SpaceGame.uproject"
        out = self.run_tool("launch", "--", project, "-log", path=self.bin)
        self.assertIn("MOCK_CEF_LOADED", out)
        self.assertIn("PRELOAD=" + str(self.lib), out)
        self.assertIn(OVERRIDE + "0", out)
        self.assertIn(project + "\n-log", out)
        self.run_tool("uninstall", path=self.bin)
        self.assertFalse(self.bin.exists())
        self.assertFalse(self.app.exists())
        self.assertFalse(self.config.exists())
        self.assertFalse((original.parent / DESKTOP).exists())
        self.assertEqual(original.read_text(), "ORIGINAL")
        self.assertTrue(self.lib.exists())

    def test_configure_gpu_override(self):
        self.install()
        self.run_tool("configure", "--gpu", "on", path=self.bin)
        self.assertIn(OVERRIDE + "1", self.run_tool("launch", "--dry-run", path=self.bin))
        self.assertIn(OVERRIDE + "0", self.run_tool("launch", "--gpu", "off", "--dry-run", path=self.bin))

    def test_wrong_version_and_missing_cef(self):
        self.build.write_text(json.dumps(dict(MajorVersion=5, MinorVersion=7, PatchVersion=0)))
        self.assertIn("only 5.6.1", self.run_tool("install", "--engine", self.engine, ok=False))
        self.assertFalse(self.bin.exists())
        self.build.write_text(json.dumps(dict(MajorVersion=5, MinorVersion=6, PatchVersion=1)))
        self.lib.unlink()
        self.assertIn("library missing", self.run_tool("install", "--engine", self.engine, ok=False))

    def test_reject_space_and_colon(self):
        for name in ("Space Path", "Colon:Path"):
            moved = self.engine.parent / name
            self.engine.rename(moved)
            self.assertIn("LD_PRELOAD cannot escape", self.run_tool("install", "--engine", moved, ok=False))
            moved.rename(self.engine)

    def test_collision_and_modified_file(self):
        self.app.parent.mkdir(parents=True)
        self.app.write_text("other app")
        self.assertIn("Refusing", self.run_tool("install", "--engine", self.engine, ok=False))
        self.assertFalse(self.bin.exists())
        self.app.unlink()
        self.install()
        self.app.write_text("user edit")
        self.assertIn("Refusing", self.run_tool("configure", path=self.bin, ok=False))
        self.assertIn("Preserved modified files", self.run_tool("uninstall", path=self.bin))
        self.assertEqual(self.app.read_text(), "user edit")

    def test_inherited_preload_and_conflict(self):
        self.install()
        env = dict(self.env, LD_PRELOAD="libm.so.6")
        self.assertIn("Existing LD_PRELOAD", self.run_tool("launch", "--dry-run", path=self.bin, env=env, ok=False))
        self.assertIn("conflicting CEF override", self.run_tool("launch", "--", OVERRIDE+"1", path=self.bin, ok=False))

    def test_idempotent_install(self):
        self.install()
        self.install()
        self.assertTrue(self.bin.is_file())

    def test_unconfigured_dry_run(self):
        out = self.run_tool("launch", "--engine", self.engine, "--dry-run")
        self.assertIn(str(self.lib), out)
        self.assertIn(OVERRIDE+"0", out)
        self.assertFalse(self.config.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
