# Security and privacy

Both command-line tools read local input and write to standard output or standard error. They do not execute submitted models, install packages or contact a service.

Use small files from known sources. The tools accept up to 8 MiB per input, including a piped report. The parsed data may take more memory. Use regular files or a finite pipe and avoid device paths. Apply resource limits separately when working with untrusted data. A SHA-256 digest detects changes only when compared with a trusted reference. It does not authenticate the author or establish data provenance.

## Offline pages

The demo and report include synthetic task data and use local JavaScript. They need no credentials or remote assets. The study scripts read bundled files and run deterministic comparisons. Review any third-party modification before running it.

## Reporting a concern

Keep sensitive details out of issues and pull requests. If GitHub shows a **Report a vulnerability** option on the Security tab, use that private channel. Otherwise ask the maintainer to arrange a private contact method without sharing details of the issue. Include only the affected version, command and a minimal synthetic example in the private report.
