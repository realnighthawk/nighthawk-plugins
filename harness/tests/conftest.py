import sys
import types
from pathlib import Path

# A skill's scripts import their siblings by name, as they do when the harness puts their directory on the module path.
for scripts in Path(__file__).resolve().parent.parent.glob("skills/*/scripts"):
    sys.path.insert(0, str(scripts))


# The harness provides `tenant_worker.skill_sdk` to a skill's scripts. Tests get a stand-in with the same surface; a test that
# needs a tool or the network replaces the function it uses.
class ToolRefused(Exception):
    pass


def _unwired(name):
    def fn(*args, **kwargs):
        raise AssertionError(f"this test did not provide skill_sdk.{name}")
    return fn


_sdk = types.ModuleType("tenant_worker.skill_sdk")
_sdk.ToolRefused = ToolRefused
_sdk.call_tool = _unwired("call_tool")
_sdk.http_get_json = _unwired("http_get_json")
_sdk.data_dir = lambda: str(Path(__file__).resolve().parent / ".skill-data")
_package = types.ModuleType("tenant_worker")
_package.__path__ = []
_package.skill_sdk = _sdk
sys.modules["tenant_worker"], sys.modules["tenant_worker.skill_sdk"] = _package, _sdk
