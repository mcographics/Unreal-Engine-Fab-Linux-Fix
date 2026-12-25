# Security

This package executes the user's locally installed Unreal Engine and preloads the existing bundled CEF shared library. Only use a trusted engine installation. Never preload an arbitrary downloaded library. Do not run the launcher or installer as root; the RPM package manager may need administrative permissions, but the application itself never does.

The tool never disables CEF's sandbox or TLS verification, writes `/etc`, modifies system libraries/DNS, or downloads proprietary binaries. Child processes inherit the preload. An existing unrelated LD_PRELOAD is rejected.

Report security issues privately to the repository maintainer. Remove tokens, cookies, account details and private paths from any diagnostic output before sharing. The diagnostic command does not collect or transmit logs.

Supported release: 0.1.0-alpha (experimental).
