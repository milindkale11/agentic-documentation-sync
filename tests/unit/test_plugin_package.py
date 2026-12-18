import json
from pathlib import Path


def test_agent_plugin_manifest_and_profile_are_packaged() -> None:
    repository_root = Path(__file__).parents[2]
    manifest_path = repository_root / "plugin.json"
    agent_path = (
        repository_root
        / "com.github.copilot"
        / "agents"
        / "documentation-sync.agent.md"
    )

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert manifest["$schema"] == (
        "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
    )
    assert manifest["name"] == "automated-documentation-sync"
    assert agent_path.is_file()
    assert "name: Documentation Sync" in agent_path.read_text(encoding="utf-8")
