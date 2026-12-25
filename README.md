# Unreal Engine Fab Linux Fix

**0.1.0-alpha · independent, unofficial compatibility workaround**

Launch Unreal Engine **5.6.1** on Linux with its own bundled CEF 128 library loaded early. This addresses a reported Fab embedded-browser DNS failure (`ERR_NAME_NOT_RESOLVED (-105)`, `Cannot find getaddrinfo with dlsym`) without rebuilding the engine, replacing its libraries, or changing system DNS.

The original workaround was confirmed by the project maintainer on Nobara 44, x86-64, GLIBC 2.43, Unreal Engine 5.6.1, CEF 128.4.13.3057, and an NVIDIA RTX 3060. The packaged launcher itself has been tested with mock ELF fixtures, not a live Unreal installation. Other configurations are unverified.

## Install (Nobara / Fedora / other Linux)

Requirements: Python 3.8+, Bash, x86-64 Linux, an existing lawful Unreal Engine 5.6.1 installation with the bundled CEF 128 runtime. No Epic files are included. Run as your normal user, not with sudo.

If you have an engine path with spaces, use a space-free bind mount; the dynamic loader splits `LD_PRELOAD` on spaces and colons. For the original setup, the existing bind mount is `/opt/UE_5.6.1`. If it is missing after reboot, see [troubleshooting](docs/troubleshooting.md).

From the extracted archive directory:

```bash
./install.sh --engine /opt/UE_5.6.1 --desktop
```

Omit `--desktop` to add only a new entry to your applications menu. The separate entry is named **Unreal Engine 5.6.1 (Fab Fix)**. Your existing desktop shortcut is left untouched. KDE may ask you to trust the newly created desktop shortcut.

The installer checks the engine's Build.version, the expected CEF file and the x86-64 ELF header. It refuses to overwrite unrelated or locally edited files. Omit `--engine` to try a small set of common install locations.

## Launch

```bash
~/.local/bin/unreal-fab-fix launch
```

For a project with spaces in its name:

```bash
~/.local/bin/unreal-fab-fix launch -- "/path/to/My Project/MyProject.uproject" -log
```

Inspect the command without starting the engine:

```bash
~/.local/bin/unreal-fab-fix launch --dry-run
```

The default is the exact combination that allowed Fab to render on the maintainer's machine: preload the supplied CEF library and set `r.CEFGPUAcceleration=0`. This setting concerns the embedded browser, not the editor's Vulkan renderer.

You may test GPU acceleration separately, but it is not yet validated:

```bash
~/.local/bin/unreal-fab-fix launch --gpu on
```

To make that choice persistent for the fixed launcher, use `configure --gpu on`; use `off` to restore the tested default. Existing config is preserved on reinstall. Use the original shortcut to start the engine without this workaround.

## Diagnostics

```bash
./diagnose.sh --engine /opt/UE_5.6.1
```

Checks file presence and architecture, engine version, configured CEF mode, local GLIBC version and external system DNS resolution for www.fab.com. No telemetry, account tokens or authentication logs are collected. A DNS success does not prove CEF itself works.

## Uninstall / rollback

Close Unreal before changing launcher configuration. To remove the user installation:

```bash
~/.local/bin/unreal-fab-fix uninstall
```

Or run `./uninstall.sh` from the extracted source. Only tracked, unmodified launcher files and this tool's config are removed; edited files are retained with a warning. Your engine, Epic binaries, original shortcuts, projects, plugins and system DNS are not changed. Installation is reversible by using the original shortcut at any time.

## RPM package

A Fedora/Nobara RPM spec and reproducible source archive build script are included. The RPM installs the command system-wide; configuration and desktop integration remain user-specific. The RPM build is not verified in this alpha. See [RPM instructions](packaging/rpm/README.md). Choose one installation method at a time; uninstall the old method before switching.

## Test and release status

```bash
python3 tests/test_launcher.py
```

The tests require a C compiler and an ordinary non-root Linux user. They exercise a minimal ELF executable and preload library without Epic code. See [compatibility](docs/compatibility.md) and [technical details](docs/technical-analysis.md).

**This is an alpha, not an official Epic patch.** Store browsing was confirmed on the original setup; the user subsequently reported it working again. Full authentication and asset import were not individually documented. Some CEF ANGLE/EGL errors persisted even when the storefront was visible. Do not publish a stable release until those checks and distribution testing are complete.

MIT license applies only to this repository's original code and documentation. Unreal Engine, Fab and Epic Games are third-party products; their software and trademarks are not licensed by this repository. No affiliation or endorsement is claimed.
