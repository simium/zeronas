# Roadmap

1. Bootstrap: layer, pinned revisions, candidate distro/image, documentation,
   storage benchmark and host checks.
2. Validate local BitBake parsing and image build; boot on spare microSD;
   provision Wi-Fi and administrative access safely.
3. Runtime UUID-based storage configuration and automatic hotplug activation.
4. Authenticated SMB2/3 with fail-closed mount dependencies and negative tests.
5. Network and SMB benchmarks, disk health monitoring, backup workflow.
6. Lightweight administration interface and production HDD validation.

PR #4 addresses runtime compatibility issues found during initial Samba setup;
automatic hotplug activation remains a separate future milestone.

No future milestone is considered complete until supported by actual tests.
