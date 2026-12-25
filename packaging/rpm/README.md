# Build an RPM on Fedora or Nobara

Run as a normal user, not root. Install the tools using your distribution package manager:

```bash
sudo dnf install rpm-build gcc python3
```

From the extracted package directory:

```bash
./packaging/rpm/build-rpm.sh
```

The script creates an isolated temporary RPM build tree and copies the finished RPMs into `dist/`. It uses this repository's source only. No network or proprietary engine files are needed for the build.

Install the resulting binary RPM (not the source RPM) using `sudo dnf install ./dist/unreal-fab-linux-fix-0.1.0-0.1.alpha*.noarch.rpm`, then configure as your ordinary user:

```bash
unreal-fab-fix configure --engine /opt/UE_5.6.1 --desktop
unreal-fab-fix launch
```

Before uninstalling the RPM, remove user-specific launchers and settings:

```bash
unreal-fab-fix uninstall
sudo dnf remove unreal-fab-linux-fix
```

If you previously used the portable installer, uninstall it first. The noarch RPM contains Python source; runtime validation restricts execution to x86-64 Linux because of the original engine distribution.

**RPM build and live installation remain unverified in this environment.**
