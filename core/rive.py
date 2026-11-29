"""Writes a Rive runtime file (.riv, format 7) and still SVG poses from one scene description (decision 0022).

The binary layout follows Rive's published format (https://rive.app/docs/runtimes/advanced-topic/format) and
the object and property keys follow the generated headers of the MIT-licensed rive-runtime
(https://github.com/rive-app/rive-runtime, include/rive/generated). Only the objects a scene can name are here.
"""
import math
import struct

UINT, STRING, FLOAT, COLOR = range(4)

# Grammar of the format: object type key, then property name -> (property key, field type).
TYPES = {"Backboard": 23, "Artboard": 1, "Node": 2, "Shape": 3, "Ellipse": 4, "Rectangle": 7, "Fill": 20, "Stroke": 24,
         "SolidColor": 18, "RadialGradient": 17, "GradientStop": 19, "TrimPath": 47, "CubicEaseInterpolator": 28,
         "LinearAnimation": 31, "KeyedObject": 25, "KeyedProperty": 26, "KeyFrameDouble": 30, "StateMachine": 53,
         "StateMachineNumber": 56, "StateMachineLayer": 57, "AnimationState": 61, "AnyState": 62, "EntryState": 63,
         "ExitState": 64, "StateTransition": 65, "TransitionNumberCondition": 70, "ViewModel": 435,
         "ViewModelPropertyColor": 440, "ViewModelInstance": 437, "ViewModelInstanceColor": 426, "DataBindContext": 447}
KEYS = {"name": (4, STRING), "parentId": (5, UINT), "width": (7, FLOAT), "height": (8, FLOAT), "x": (13, FLOAT), "y": (14, FLOAT),
        "rotation": (15, FLOAT), "scaleX": (16, FLOAT), "scaleY": (17, FLOAT), "opacity": (18, FLOAT), "pathWidth": (20, FLOAT),
        "pathHeight": (21, FLOAT), "cornerRadius": (31, FLOAT), "startX": (42, FLOAT), "startY": (33, FLOAT), "endX": (34, FLOAT),
        "endY": (35, FLOAT), "colorValue": (37, COLOR), "stopColor": (38, COLOR), "position": (39, FLOAT), "thickness": (47, FLOAT),
        "cap": (48, UINT), "objectId": (51, UINT), "propertyKey": (53, UINT), "animationName": (55, STRING), "fps": (56, UINT),
        "duration": (57, UINT), "loopValue": (59, UINT), "x1": (63, FLOAT), "y1": (64, FLOAT), "x2": (65, FLOAT), "y2": (66, FLOAT),
        "frame": (67, UINT), "interpolationType": (68, UINT), "interpolatorId": (69, UINT), "value": (70, FLOAT), "start": (114, FLOAT),
        "end": (115, FLOAT), "offset": (116, FLOAT), "trimMode": (117, UINT), "componentName": (138, STRING), "animationId": (149, UINT),
        "stateToId": (151, UINT), "inputId": (155, UINT), "opValue": (156, UINT), "conditionValue": (157, FLOAT),
        "transitionDuration": (158, UINT), "clip": (196, UINT), "defaultStateMachineId": (236, UINT), "propertyId": (554, UINT),
        "instanceColor": (555, COLOR), "viewModelName": (557, STRING), "instanceOf": (566, UINT), "viewModelId": (583, UINT),
        "bindPropertyKey": (586, UINT), "sourcePathIds": (588, STRING)}
LOOP, LINEAR, CUBIC, ROUND, SEQUENTIAL = 1, 1, 2, 1, 1


class SceneError(ValueError):
    """A scene names something that does not exist or that cannot be played."""


def varuint(n):
    out = bytearray()
    while True:
        out.append((n & 127) | (128 if n > 127 else 0))
        n >>= 7
        if not n:
            return bytes(out)


def field(kind, value):
    if kind == UINT:
        return varuint(int(value))
    if kind == STRING:
        raw = value if isinstance(value, bytes) else value.encode("utf-8")
        return varuint(len(raw)) + raw
    if kind == FLOAT:
        return struct.pack("<f", value)
    return struct.pack("<I", int(value.lstrip("#"), 16))


def serialize(objects):
    """The file of a list of (type name, {property name: value}): header, table of contents, objects."""
    used = sorted({KEYS[p][0]: KEYS[p][1] for _, props in objects for p in props}.items())
    out = bytearray(b"RIVE") + varuint(7) + varuint(0) + varuint(0)
    for key, _ in used:
        out += varuint(key)
    out += varuint(0)
    for i in range(0, len(used), 4):
        out += struct.pack("<I", sum(kind << (2 * j) for j, (_, kind) in enumerate(used[i:i + 4])))
    for name, props in objects:
        out += varuint(TYPES[name])
        for prop, value in props.items():
            key, kind = KEYS[prop]
            out += varuint(key) + field(kind, value)
        out += varuint(0)
    return bytes(out)


REST = {"x": 0, "y": 0, "rotation": 0, "scaleX": 1, "scaleY": 1, "opacity": 1}


SIZE = {"path.width": 0, "path.height": 1}
PARTS = {"trim.start": "start", "trim.end": "end", "trim.offset": "offset", "path.width": "pathWidth", "path.height": "pathHeight"}


def rest(node, prop):
    if prop.startswith("trim."):
        start, end = node["trim"]
        return {"trim.start": start, "trim.end": end, "trim.offset": 0}[prop]
    if prop in SIZE:
        return node["rect"][SIZE[prop]]
    return node.get(prop, REST[prop])


def channels(scene):
    """Every channel any state keys. Each state must key all of them, or a value would stay where the last state left it."""
    nodes = {n["id"]: n for n in scene["nodes"]}
    names = []
    for state in scene["states"].values():
        names += [k for k in state["keys"] if k not in names]
    out = {}
    for name in names + [k for o in scene["overlays"].values() for k in o["keys"]]:
        node, _, prop = name.partition(".")
        if node not in nodes or not (prop in REST or prop in PARTS and ("trim" if prop.startswith("trim.") else "rect") in nodes[node]):
            raise SceneError(f"scene channel {name}: no such node or property")
        out[name] = rest(nodes[node], prop)
    both = set(names) & {k for o in scene["overlays"].values() for k in o["keys"]}
    if both:
        raise SceneError(f"scene channels {sorted(both)} are keyed by a state and by an overlay")
    return {k: out[k] for k in names}


def check_keys(scene):
    for kind in ("states", "overlays"):
        for name, part in scene[kind].items():
            for channel, keys in part["keys"].items():
                times = [k[0] for k in keys]
                if times != sorted(set(times)) or times[0] != 0 or times[-1] > part["duration"]:
                    raise SceneError(f"{name}.{channel}: key times must rise from 0 to the duration")
                turn = channel.endswith("rotation") and (keys[-1][1] - keys[0][1]) % 1 == 0
                # A value may jump back when its loop restarts only while its node is invisible at that moment.
                fade = part["keys"].get(channel.split(".")[0] + ".opacity", [[0, 1]])
                unseen = fade[0][1] == 0 and fade[-1][1] == 0
                if len(keys) > 1 and not turn and not unseen and keys[0][1] != keys[-1][1]:
                    raise SceneError(f"{name}.{channel}: a loop must end where it starts")


def riv(scene):
    """The .riv bytes: one artboard, one view model of theme colours, one state machine driven by a number input."""
    rest_values = channels(scene)
    check_keys(scene)
    color_ids = {name: i for i, name in enumerate(scene["colors"])}
    objects = [("Backboard", {}), ("ViewModel", {"viewModelName": scene["name"]})]
    objects += [("ViewModelPropertyColor", {"viewModelName": name}) for name in color_ids]
    objects.append(("ViewModelInstance", {"instanceOf": 0, "name": "theme"}))
    objects += [("ViewModelInstanceColor", {"propertyId": i, "instanceColor": scene["colors"][name]}) for name, i in color_ids.items()]
    board, ids = [], {}

    def add(name, props):
        board.append((name, props))
        return sum(1 for n, _ in board if n != "DataBindContext") - 1

    def bind(color, prop):
        board.append(("DataBindContext", {"bindPropertyKey": KEYS[prop][0], "sourcePathIds": varuint(0) + varuint(color_ids[color])}))

    add("Artboard", {"name": scene["name"], "width": scene["size"], "height": scene["size"], "clip": 0, "defaultStateMachineId": 0, "viewModelId": 0})

    def place(node):
        props = {"name": node["id"], "parentId": ids.get(node.get("parent"), 0)}
        for prop in REST:
            if prop in node:
                props[prop] = node[prop]
        ids[node["id"]] = add("Node" if is_group(node) else "Shape", props)
        if not is_group(node):
            me = ids[node["id"]]
            if "ellipse" in node:
                add("Ellipse", {"parentId": me, "pathWidth": node["ellipse"], "pathHeight": node["ellipse"]})
            else:
                w, h, r = node["rect"]
                ids[node["id"] + ".path"] = add("Rectangle", {"parentId": me, "pathWidth": w, "pathHeight": h, "cornerRadius": r})
            if "stroke" in node:
                paint = add("Stroke", {"parentId": me, "thickness": node["width"], "cap": ROUND})
                add("SolidColor", {"parentId": paint, "colorValue": scene["colors"][node["stroke"]]})
                bind(node["stroke"], "colorValue")
                if "trim" in node:
                    ids[node["id"] + ".trim"] = add("TrimPath", {"parentId": paint, "start": node["trim"][0], "end": node["trim"][1], "offset": 0, "trimMode": SEQUENTIAL})
            else:
                paint = add("Fill", {"parentId": me})
                if "gradient" in node:
                    fx, fy = node.get("focus", [0, 0])
                    fill = add("RadialGradient", {"parentId": paint, "startX": fx, "startY": fy, "endX": fx + node.get("reach", node["ellipse"] / 2), "endY": fy})
                    for i, color in enumerate(node["gradient"]):
                        add("GradientStop", {"parentId": fill, "stopColor": scene["colors"][color], "position": float(i)})
                        bind(color, "stopColor")
                else:
                    add("SolidColor", {"parentId": paint, "colorValue": scene["colors"][node["fill"]]})
                    bind(node["fill"], "colorValue")

    # A scene lists what lies behind first. The runtime paints an earlier object over a later one, so shapes go in
    # reverse; a parent must precede its children, so the groups go before every shape.
    is_group = lambda n: "ellipse" not in n and "rect" not in n
    seen = set()
    for node in scene["nodes"]:
        if node.get("parent") and node["parent"] not in seen:
            raise SceneError(f"scene node {node['id']}: parent {node['parent']} must be a group listed before it")
        if is_group(node):
            seen.add(node["id"])
            place(node)
    for node in reversed([n for n in scene["nodes"] if not is_group(n)]):
        place(node)
    eases = {name: add("CubicEaseInterpolator", dict(zip(("x1", "y1", "x2", "y2"), map(float, v)))) for name, v in scene["eases"].items()}

    def animation(name, part, values):
        frames = lambda t: round(t * scene["fps"])
        board.append(("LinearAnimation", {"animationName": name, "fps": scene["fps"], "duration": frames(part["duration"]), "loopValue": LOOP}))
        by_object = {}
        for channel, value in values.items():
            node, _, prop = channel.partition(".")
            target = ids[node + "." + prop.split(".")[0]] if prop in PARTS else ids[node]
            by_object.setdefault(target, []).append((PARTS.get(prop, prop), part["keys"].get(channel, [[0, value]])))
        for target, props in by_object.items():
            board.append(("KeyedObject", {"objectId": target}))
            for prop, keys in props:
                board.append(("KeyedProperty", {"propertyKey": KEYS[prop][0]}))
                for key in keys:
                    frame = {"frame": frames(key[0]), "interpolationType": CUBIC if len(key) > 2 else LINEAR}
                    if len(key) > 2:
                        frame["interpolatorId"] = eases[key[2]]
                    frame["value"] = key[1] * (2 * math.pi if prop == "rotation" else 1)
                    board.append(("KeyFrameDouble", frame))

    for name, part in scene["states"].items():
        animation(name, part, rest_values)
    for name, part in scene["overlays"].items():
        animation(name, part, {k: 0 for k in part["keys"]})
    board.append(("StateMachine", {"animationName": scene["stateMachine"]}))
    board.append(("StateMachineNumber", {"componentName": scene["input"]}))
    # Layer 1: the any-state goes to the state whose number the input holds; layers after it: overlays that always play.
    board.append(("StateMachineLayer", {"componentName": "mode"}))
    board += [("EntryState", {}), ("StateTransition", {"stateToId": 3}), ("AnyState", {})]
    for i in range(len(scene["states"])):
        board.append(("StateTransition", {"stateToId": 3 + i, "transitionDuration": round(scene["mix"] * 1000)}))
        board.append(("TransitionNumberCondition", {"inputId": 0, "opValue": 0, "conditionValue": float(i)}))
    board.append(("ExitState", {}))
    board += [("AnimationState", {"animationId": i}) for i in range(len(scene["states"]))]
    for j, name in enumerate(scene["overlays"]):
        board += [("StateMachineLayer", {"componentName": name}), ("EntryState", {}), ("StateTransition", {"stateToId": 3}),
                  ("AnyState", {}), ("ExitState", {}), ("AnimationState", {"animationId": len(scene["states"]) + j})]
    return serialize(objects + board)


def number(v):
    return ("%.3f" % v).rstrip("0").rstrip(".")


def still(scene, state):
    """The state's pose as SVG. The pose time falls on a key of every moving channel or between two, read linearly."""
    part, values = scene["states"][state], channels(scene)

    def at(channel):
        keys, t = part["keys"].get(channel, [[0, values[channel]]]), part["pose"]
        for a, b in zip(keys, keys[1:]):
            if a[0] <= t <= b[0]:
                return a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0])
        return keys[-1][1]

    defs = []

    def draw(node):
        v = {p: at(f"{node['id']}.{p}") if f"{node['id']}.{p}" in values else node.get(p, REST[p]) for p in REST}
        if v["opacity"] == 0:
            return ""
        move = []
        if v["x"] or v["y"]:
            move.append(f"translate({number(v['x'])} {number(v['y'])})")
        if v["rotation"]:
            move.append(f"rotate({number(v['rotation'] * 360)})")
        if v["scaleX"] != 1 or v["scaleY"] != 1:
            move.append(f"scale({number(v['scaleX'])} {number(v['scaleY'])})")
        attrs = (f' transform="{" ".join(move)}"' if move else "") + (f' opacity="{number(v["opacity"])}"' if v["opacity"] != 1 else "")
        if "ellipse" not in node and "rect" not in node:
            inner = "".join(draw(n) for n in scene["nodes"] if n.get("parent") == node["id"])
            return f"<g{attrs}>{inner}</g>" if inner else ""
        if "gradient" in node:
            gid, (fx, fy) = f"av-{state}-{node['id']}", node.get("focus", [0, 0])
            stops = "".join(f'<stop offset="{i}" style="stop-color:var(--av-{c})"/>' for i, c in enumerate(node["gradient"]))
            defs.append(f'<radialGradient id="{gid}" gradientUnits="userSpaceOnUse" cx="{number(fx)}" cy="{number(fy)}" r="{number(node.get("reach", node["ellipse"] / 2))}">{stops}</radialGradient>')
            paint = f' fill="url(#{gid})"'
        elif "stroke" in node:
            paint = f' fill="none" style="stroke:var(--av-{node["stroke"]})" stroke-width="{number(node["width"])}" stroke-linecap="round"'
            if "trim" in node:
                end = at(f"{node['id']}.trim.end") if f"{node['id']}.trim.end" in values else node["trim"][1]
                paint += f' pathLength="1" stroke-dasharray="{number(end - node["trim"][0])} 1" stroke-dashoffset="{number(-node["trim"][0])}"'
        else:
            paint = f' style="fill:var(--av-{node["fill"]})"'
        if "ellipse" in node:
            return f'<circle r="{number(node["ellipse"] / 2)}"{attrs}{paint}/>'
        w, h = (at(f"{node['id']}.{p}") if f"{node['id']}.{p}" in values else node["rect"][i] for p, i in SIZE.items())
        r = min(node["rect"][2], w / 2, h / 2)
        return f'<rect x="{number(-w / 2)}" y="{number(-h / 2)}" width="{number(w)}" height="{number(h)}" rx="{number(r)}"{attrs}{paint}/>'

    shapes = "".join(draw(n) for n in scene["nodes"] if not n.get("parent"))
    return f'<svg viewBox="0 0 {scene["size"]} {scene["size"]}" aria-hidden="true"><defs>{"".join(defs)}</defs>{shapes}</svg>'


def stills(scene):
    return {state: still(scene, state) for state in scene["states"]}
