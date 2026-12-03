FROM my-harness-openhands-local:trial
USER root
# The process-runtime trial only needs shell, file editing, and tests.
# Disable browser startup and the optional VS Code plugin to isolate runtime behavior.
RUN python3 - <<'PY'
from pathlib import Path
p=Path('/app/openhands/core/config/openhands_config.py')
s=p.read_text().replace('enable_browser: bool = Field(default=True)', 'enable_browser: bool = Field(default=False)')
p.write_text(s)
p=Path('/app/openhands/runtime/impl/local/local_runtime.py')
s=p.read_text().replace("            if not headless_mode:\n                plugins.append(VSCodeRequirement())", "            if False and not headless_mode:\n                plugins.append(VSCodeRequirement())")
p.write_text(s)
p=Path('/app/openhands/runtime/base.py')
s=p.read_text().replace("        if not headless_mode:\n            self.plugins.append(VSCodeRequirement())", "        if False and not headless_mode:\n            self.plugins.append(VSCodeRequirement())")
p.write_text(s)
PY
