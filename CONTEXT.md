# Workspace workflow
ICM pipeline: reference rules → calculation → verification. Each stage has its own contract. Reference repositories are read-only research material, not runtime dependencies. Run from the project root; generated chart JSON belongs outside source code. The CLI streams to stdout; save with shell redirection. This avoids requiring an output directory per invocation.

