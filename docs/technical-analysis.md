# Technical analysis

## Observations from the original troubleshooting session

- System DNS resolved www.fab.com successfully; HTTPS returned HTTP 200.
- Python's socket.getaddrinfo worked, and GLIBC 2.43 exported getaddrinfo with GLIBC_2.2.5.
- CEF's own log repeatedly reported `Cannot find getaddrinfo with dlsym`; dynamic linker diagnostics showed CEF's lookup failing while other modules bound the same function.
- CEF 128 was installed in a version-specific directory. There were no missing direct shared-library dependencies according to ldd.
- Preloading libc alone was ineffective.
- Turning off CEF GPU acceleration alone did not resolve DNS. Its SwANGLE software fallback still reported Vulkan/EGL initialization errors.
- Preloading the engine's exact CEF 128 library, with the GPU override disabled, allowed the user to see the Fab Store. The user subsequently reported it was working again.

## Working command (original setup)

```bash
CEF="/opt/UE_5.6.1/Engine/Binaries/ThirdParty/CEF3/Linux/128.4.13+ge76af7e+chromium-128.0.6613.138"
env LD_PRELOAD="$CEF/libcef.so" \
  /opt/UE_5.6.1/Engine/Binaries/Linux/UnrealEditor \
  '-ini:Engine:[ConsoleVariables]:r.CEFGPUAcceleration=0'
```

A plausible mechanism is that early loading changes ELF symbol lookup order for Chromium's libc interceptor. This is an inference consistent with the observed change, not a verified source-level root cause or a general fix for all glibc versions.

## Scope and trade-offs

The launcher sets LD_PRELOAD on the editor process and its descendants, matching the tested command. This may affect child processes such as automation/build helpers. It does not set the variable globally, modify system files, alter TLS checks or disable the sandbox. Do not run the editor as root. If a helper misbehaves, start the same engine normally and use the fixed launcher only when accessing Fab.

An alternative dynamic-loader --preload invocation can limit preloading to a single executable, but was not tested in the original scenario. It is deliberately not the default.

The CEF version match is intentionally strict. Do not rename a different CEF version to make it pass. Revalidate the workaround after engine, driver or system updates.

No Epic binaries, account data, private filesystem paths beyond the generic mount example, or raw user logs are distributed.
