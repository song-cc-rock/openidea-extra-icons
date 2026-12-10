"""检查发布说明、图标资源和代表性规则，运行方式：python scripts/check_theme.py。"""
import json
from pathlib import Path
import re
import tomllib
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
manifest = tomllib.loads((ROOT / "plugin.toml").read_text(encoding="utf-8"))
notes = manifest.get("change-notes-file")
assert isinstance(notes, str) and notes.strip(), "清单缺少 change-notes-file"
notes_path = Path(notes)
notes_target = (ROOT / notes_path).resolve()
assert (
    not notes_path.is_absolute()
    and notes_target.is_relative_to(ROOT)
    and notes_path.suffix.lower() in {".md", ".markdown"}
), f"change-notes-file 必须指向包内 Markdown 文件：{notes}"
assert notes_target.is_file(), f"change-notes-file 指向的文件不存在：{notes}"
assert notes_target.read_text(encoding="utf-8").strip(), f"change-notes-file 指向的文件为空：{notes}"

theme = json.loads((ROOT / manifest["contributes"]["iconThemes"][0]["path"]).read_text(encoding="utf-8"))
definitions = theme["iconDefinitions"]
patterns = theme["patterns"]
assert manifest["id"] == "song-cc-rock.extra-icons"
assert "wasm" not in manifest and not manifest.get("capabilities")
assert manifest["engines"]["openidea"] == "^1.21"
assert theme["roleFolderNames"] == ["folder-excluded"]
assert theme["settings"] == [{"title": "图标", "items": [
    {"option": "iconSize", "label": "图标大小", "default": 16},
    {"option": "hideFiles", "invert": True, "label": "显示文件图标"},
    {"option": "hideFolders", "invert": True, "label": "显示文件夹图标"},
]}]
assert len(patterns) == 387, "移植规则数量发生变化，请核实源快照及覆盖范围"
assets = set()
for ident, variants in definitions.items():
    assert re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}", ident) and not ident.endswith("_dark"), ident
    assert "light" in variants
    for relative in variants.values():
        asset = (ROOT / relative).resolve()
        assert asset.is_relative_to(ROOT) and asset.suffix == ".svg", relative
        assert asset.stat().st_size <= 65536, relative
        svg = ET.parse(asset).getroot()
        assert svg.tag == "{http://www.w3.org/2000/svg}svg", relative
        assert svg.get("width") == svg.get("height") == "16", relative
        assert not any(node.tag.rsplit("}", 1)[-1] in {"script", "style", "foreignObject"}
                       for node in svg.iter()), relative
        assets.add(relative)
for item in patterns:
    assert item["icon"] in definitions
    assert item["target"] in {"file", "folder"}
    re.compile(item["pattern"])
assert assets == {str(path.relative_to(ROOT)).replace("\\", "/") for path in (ROOT / "icons").rglob("*.svg")}


def resolve(path, target="file"):
    path = path.replace("\\", "/")
    for item in patterns:
        if item["target"] != target:
            continue
        value = path if item.get("path") else path.rsplit("/", 1)[-1]
        if re.search(item["pattern"], value, re.I if item.get("ignoreCase") else 0):
            return item["icon"]
    return None


samples = [
    ("app/Dockerfile", "file", "docker"),
    ("app/docker-compose.yml", "file", "dockercompose"),
    ("app/compose.yml", "file", "dockercompose"),
    ("app/COMPOSE.YAML", "file", "dockercompose"),
    ("app/compose.json", "file", None),
    ("app/xcompose.yml", "file", None),
    ("app/.GITIGNORE", "file", "git"),
    ("app/package.json", "file", "packagejson"),
    ("app/pnpm-lock.yaml", "file", "pnpmlock"),
    ("app/pnpm-workspace.yaml", "file", "pnpmlock"),
    ("app/PNPM-WORKSPACE.YAML", "file", "pnpmlock"),
    ("app/xpnpm-workspace.yaml", "file", None),
    ("app/pnpm-workspace.yml", "file", None),
    ("app/vitest.config.ts", "file", "vitest"),
    ("app/vitest.config.mts", "file", "vitest"),
    ("app/vitest.config.cts", "file", "vitest"),
    ("app/vitest.config.js", "file", "vitest"),
    ("app/vitest.config.mjs", "file", "vitest"),
    ("app/VITEST.CONFIG.CJS", "file", "vitest"),
    ("app/xvitest.config.ts", "file", "typescript-ts"),
    ("app/vitest.config.json", "file", None),
    ("app/vitest.config.ts.bak", "file", "ext_back"),
    ("app/build.gradle.kts", "file", "gradle_kotlin"),
    ("app/.github/workflows/check.yml", "file", "githubactions"),
    (".github/workflows/check.yaml", "file", "githubactions"),
    ("app/.GITHUB/WORKFLOWS/check.YAML", "file", "githubactions"),
    (r"C:\work\app\.github\workflows\fixtures\legacy.yml", "file", "githubactions"),
    (r"C:\work\app\.github\workflows\fixtures\example.yaml", "file", None),
    ("app/.github/workflows/fixtures/docker-compose.yaml", "file", "dockercompose"),
    ("app/.github/workflows/fixtures/pnpm-workspace.yaml", "file", "pnpmlock"),
    ("app/plain.yaml", "file", None),
    ("app/.github/check.yaml", "file", None),
    ("app/x.github/workflows/check.yaml", "file", None),
    ("app/.github/workflows-extra/check.yaml", "file", None),
    ("app/.github/dependabot.yml", "file", "dependabot_github"),
    ("app/node_modules", "folder", "dir_node_modules"),
    ("app/.github", "folder", "dir_github"),
    ("app/unknown.zzz", "file", None),
    ("app/unknown", "folder", None),
    ("app/xpackage.json", "file", None),
    ("app/definitions/blueprint.json", "file", "onap_cba_blueprint"),
    ("app/definitions/nested/blueprint.json", "file", None),
    ("app/definitions/nested/data_types.json", "file", None),
    ("app/tosca-metadata/nested/tosca.meta", "file", None),
]
for path, target, expected in samples:
    assert resolve(path, target) == expected, (path, resolve(path, target), expected)
assert "dark" in definitions["githubactions"]
print(f"通过：发布说明、{len(patterns)} 条映射、{len(assets)} 个 SVG、{len(samples)} 个匹配/回退样例和主题设置契约。")
