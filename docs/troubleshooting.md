# Troubleshooting

1. **Engine not detected:** specify `--engine /opt/UE_5.6.1`. The launcher intentionally does not scan all drives.
2. **Path contains spaces:** the ELF loader splits LD_PRELOAD on whitespace and colons. Use a space-free existing mount. Example for a previously established engine install:
   ```bash
   sudo mkdir -p /opt/UE_5.6.1
   sudo mount --bind "/path/to/Games and Apps/Unreal Engine/UE_5.6.1" /opt/UE_5.6.1
   findmnt -T /opt/UE_5.6.1
   ```
   Replace the source with your real engine folder. Confirm the destination is not already a mounted filesystem before binding. This is manual; the launcher never runs sudo or edits fstab. Temporary bind mounts disappear on reboot.
3. **Store opens but login is required:** use Fab's normal sign-in flow. Do not enter credentials in debug logs or issue reports. Authentication and asset import must be verified independently.
4. **Store blank or graphics errors:** the tested workaround defaults to embedded CEF GPU acceleration off. The editor's main Vulkan renderer is unchanged. Some CEF ANGLE errors may remain. Try `launch --gpu on` only as a separate test; exit normally before changing modes. If that fails, launch normally for regular work.
5. **Still DNS failure:** run the diagnostic script and check `cef3.log` in the project's Saved/Logs or the Unreal user config Saved/Logs. Share only relevant, redacted errors. Do not replace system GLIBC, disable TLS or change DNS globally for this fix.
6. **Existing LD_PRELOAD:** launch from a clean shell with `env -u LD_PRELOAD ~/.local/bin/unreal-fab-fix launch`. The launcher refuses to silently override an unrelated preload.
7. **Modified desktop entry:** the installer refuses to overwrite it, and uninstall preserves it. Move the edited entry to another filename if you want to preserve it before reinstalling.
8. **KDE shortcut:** use the new application menu entry, or right-click the new desktop shortcut and trust it if prompted. The original shortcut is untouched.
9. **Unexpected build/helper error:** close the fixed editor and use your original shortcut for builds. The preload is inherited by child processes; that behaviour is known and not yet broadly tested.
