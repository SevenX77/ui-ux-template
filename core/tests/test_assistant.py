import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build
import rive

CORE = Path(build.__file__).parent
STATES = ["idle", "listening", "thinking", "working"]


def read_riv(data):
    """The objects of a .riv as (type key, {property key: raw value}), read by its own table of contents."""
    at = 4

    def varuint():
        nonlocal at
        result = shift = 0
        while True:
            byte = data[at]
            at += 1
            result |= (byte & 127) << shift
            shift += 7
            if byte < 128:
                return result
    header = (data[:4], varuint(), varuint(), varuint())
    keys = []
    while True:
        key = varuint()
        if not key:
            break
        keys.append(key)
    kinds = {}
    for i in range(0, len(keys), 4):
        word = int.from_bytes(data[at:at + 4], "little")
        at += 4
        for j, key in enumerate(keys[i:i + 4]):
            kinds[key] = (word >> (2 * j)) & 3
    objects = []
    while at < len(data):
        kind, props = varuint(), {}
        while True:
            key = varuint()
            if not key:
                break
            if kinds[key] == rive.UINT:
                props[key] = varuint()
            else:
                size = varuint() if kinds[key] == rive.STRING else 4
                props[key] = data[at:at + size]
                at += size
        objects.append((kind, props))
    return header, objects


class AssistantTests(unittest.TestCase):
    def setUp(self):
        self.scene = build.assistant_scene()

    def test_file_reads_back(self):
        header, objects = read_riv(rive.riv(self.scene))
        self.assertEqual(header, (b"RIVE", 7, 0, 0))
        count = lambda name: sum(1 for kind, _ in objects if kind == rive.TYPES[name])
        self.assertEqual([count("Artboard"), count("StateMachine"), count("StateMachineNumber")], [1, 1, 1])
        self.assertEqual(count("LinearAnimation"), len(STATES) + len(self.scene["overlays"]))
        self.assertEqual(count("ViewModelPropertyColor"), len(self.scene["colors"]))
        # The any-state leads to every state, on the input value that is the state's index.
        values = [p[157] for kind, p in objects if kind == rive.TYPES["TransitionNumberCondition"]]
        self.assertEqual(values, [rive.field(rive.FLOAT, float(i)) for i in range(len(STATES))])

    def test_every_state_keys_every_channel(self):
        _, objects = read_riv(rive.riv(self.scene))
        animations = []
        for kind, props in objects:
            if kind == rive.TYPES["LinearAnimation"]:
                animations.append(0)
            elif kind == rive.TYPES["KeyedProperty"]:
                animations[-1] += 1
        self.assertEqual(animations[:len(STATES)], [len(rive.channels(self.scene))] * len(STATES))

    def test_references_point_at_components(self):
        _, objects = read_riv(rive.riv(self.scene))
        board = objects[next(i for i, (kind, _) in enumerate(objects) if kind == rive.TYPES["Artboard"]):]
        end = next(i for i, (kind, _) in enumerate(board) if kind == rive.TYPES["LinearAnimation"])
        components = [kind for kind, _ in board[:end] if kind != rive.TYPES["DataBindContext"]]
        movable = {rive.TYPES[n] for n in ("Node", "Shape", "Rectangle", "TrimPath")}
        for kind, props in board:
            if kind == rive.TYPES["KeyedObject"]:
                self.assertIn(components[props[51]], movable)
            if kind == rive.TYPES["KeyFrameDouble"] and 69 in props:
                self.assertEqual(components[props[69]], rive.TYPES["CubicEaseInterpolator"])

    def test_stills_cover_the_states_and_differ(self):
        page = build.assistant(self.scene)
        self.assertEqual(page["states"], STATES)
        self.assertEqual(len(set(page["stills"].values())), len(STATES))
        for svg in page["stills"].values():
            ElementTree.fromstring(svg)

    def test_a_bad_scene_is_refused(self):
        for change in (lambda s: s["states"]["idle"]["keys"].update({"nobody.x": [[0, 1]]}),
                       lambda s: s["states"]["idle"]["keys"].update({"face.x": [[0, 0], [6, 5]]}),
                       lambda s: s["states"]["idle"]["keys"].update({"face.x": [[0, 0], [3, 5], [2, 0]]}),
                       lambda s: s["states"]["idle"]["keys"].update({"lids.scaleY": [[0, 1]]}),
                       lambda s: s["nodes"].insert(0, {"id": "early", "parent": "orb"})):
            scene = copy.deepcopy(self.scene)
            change(scene)
            with self.assertRaises(rive.SceneError):
                rive.riv(scene)

    def test_vendored_runtime_is_unmodified(self):
        folder = CORE / "vendor/rive"
        package = json.loads((folder / "package.json").read_text(encoding="utf-8"))
        for name, digest in package["sha256"].items():
            self.assertEqual(hashlib.sha256((folder / name).read_bytes()).hexdigest(), digest, name)


if __name__ == "__main__":
    unittest.main()
