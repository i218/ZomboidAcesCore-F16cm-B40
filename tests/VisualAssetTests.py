"""Check the generated isometric catalogue against the files shipped to players."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
MOD = "F16Falcon"
PACK = json.loads((ROOT / "workshop/package.json").read_text(encoding="utf-8"))["mods"][MOD]
MEDIA = ROOT / PACK / "42/media"
CATALOGUE = re.compile(r'^(?:F16\.IsometricModels)?\["([^"]+)"\]=\{([^}\n]+)\}', re.MULTILINE)
LUA_FIELDS = re.compile(r'(\w+)=(?:"([^"]*)"|([^,}]+))')
MODEL = re.compile(r"^\s*model (\w+)\s*\{([^{}]+)\}", re.MULTILINE)
MODEL_FIELDS = re.compile(r"(\w+)\s*=\s*([^,]+)")
LOCAL_SHADERS = re.compile(r"(?:vsc_iso_)?vsc_f16_(?:surface|aircraft)_[0-9a-f]+")


class VisualAssets(unittest.TestCase):
    def test_catalogue_matches_shipped_models_textures_and_materials(self):
        runtime = set(json.loads((ROOT / "workshop/release-files.json").read_text(encoding="utf-8"))[MOD]["runtime"])
        catalogue = (MEDIA / "lua/shared/F16/IsometricModels.lua").read_text(encoding="utf-8-sig")
        scripts = (MEDIA / "scripts/VSC_IsometricModels.txt").read_text(encoding="utf-8-sig")
        rows = CATALOGUE.findall(catalogue)
        models = {name: dict(MODEL_FIELDS.findall(fields)) for name, fields in MODEL.findall(scripts)}
        self.assertEqual(len(models), len(MODEL.findall(scripts)), "duplicate isometric model name")
        self.assertEqual(len(rows), len({name for name, _ in rows}), "duplicate Lua model name")
        self.assertGreater(len(rows), 0, "could not read generated catalogue")
        used = set()
        for name, text in rows:
            with self.subTest(name=name):
                lua = {key: string or scalar for key, string, scalar in LUA_FIELDS.findall(text)}
                alias = lua["alias"]
                used.add(alias)
                script = models[alias]
                # The Lua overlay handles reflection separately from the script alias.
                self.assertEqual(script["invertX"], "false")
                self.assertIn(lua["invertX"], ("true", "false"))
                self.assertEqual(float(lua["scale"]), float(script["scale"]))
                self.assertEqual(lua.get("texture"), script.get("texture"))
                self.assert_ships("models_X/" + script["mesh"] + ".x", runtime)
                if "texture" in script:
                    self.assert_ships("textures/" + script["texture"] + ".png", runtime)
                if lua.get("overlayOnly") != "true":
                    self.assertEqual(script["shader"], "vsc_iso_" + lua["material"])
                if LOCAL_SHADERS.fullmatch(lua["material"]):
                    self.assert_shader_pair(lua["material"], runtime)
                if LOCAL_SHADERS.fullmatch(script["shader"]):
                    self.assert_shader_pair(script["shader"], runtime)
        self.assertEqual(used, set(models), "script aliases with no generated Lua entry")

    def test_airframe_and_transport_mirror_convention(self):
        catalogue = (MEDIA / "lua/shared/F16/IsometricModels.lua").read_text(encoding="utf-8-sig")
        entries = dict(CATALOGUE.findall(catalogue))
        for name in ("Airframe_Body", "StorageDrape", "MotionTailL_Body", "MotionTailR_Body"):
            with self.subTest(name=name):
                self.assertRegex(entries["VSC_F16" + name], r"(?:^|,)invertX=true(?:,|$)")

    def test_every_local_vertex_and_fragment_stage_is_paired(self):
        path = MEDIA / "shaders"
        fragments = {file.stem for file in path.glob("*.frag")}
        vertices = {file.stem.removesuffix("_static") for file in path.glob("*_static.vert")}
        self.assertTrue(fragments)
        self.assertEqual(fragments, vertices)

    def assert_ships(self, relative, runtime):
        self.assertIn("42/media/" + relative, runtime)
        self.assertTrue((MEDIA / relative).is_file(), relative)

    def assert_shader_pair(self, shader, runtime):
        self.assert_ships(f"shaders/{shader}.frag", runtime)
        self.assert_ships(f"shaders/{shader}_static.vert", runtime)


if __name__ == "__main__":
    unittest.main()
