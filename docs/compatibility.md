# Compatibility

| Environment | Status |
|---|---|
| Nobara 44, UE 5.6.1, x86-64, CEF 128, GLIBC 2.43, RTX 3060 | Original workaround reported working by maintainer |
| Packaged launcher, Debian Linux x86-64, mock ELF fixtures | Functional tests passed |
| Fedora/Nobara RPM installation | Not tested |
| Other Linux distributions and GPUs | Not tested |
| Other engine versions or CEF builds | Not supported by this alpha |
| Fab account sign-in, download, add-to-project | Individual outcomes not recorded in original session; retest required |

## Release acceptance checklist

- [ ] Run the packaged installer on a clean Nobara 44 user session.
- [ ] Validate package-provided menu shortcut, desktop shortcut and project argument.
- [ ] Test Fab storefront, sign-in, owned asset download and import into a disposable test project.
- [ ] Verify project C++ builds and Marketplace plugins under the fixed launcher and normal launch.
- [ ] Verify the CEF GPU acceleration option separately, document remaining ANGLE faults.
- [ ] Verify RPM build/install/uninstall on Fedora/Nobara and test after reboot.
- [ ] Test collision and rollback with real KDE desktop entries.
- [ ] Review licenses, security and documentation; get maintainer approval before public release.

No stable compatibility claim is made yet.
