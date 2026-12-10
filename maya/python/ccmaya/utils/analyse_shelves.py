import ast
import importlib.util
import os
import re
import sys
from maya import cmds, mel


def load_all_shelves():
    """Maya only builds a shelf's buttons once its tab has been shown."""
    top = mel.eval("global string $gShelfTopLevel; $tmp = $gShelfTopLevel;")
    shelves = cmds.tabLayout(top, q=True, childArray=True) or []
    current = cmds.tabLayout(top, q=True, selectTab=True)
    for shelf in shelves:
        cmds.tabLayout(top, e=True, selectTab=shelf)
    cmds.tabLayout(top, e=True, selectTab=current)
    return shelves


def module_location(name):
    """Find a module's file without running the tool."""
    root = name.split(".")[0]
    module = sys.modules.get(name) or sys.modules.get(root)
    if module:
        return getattr(module, "__file__", None) or "built-in"
    try:
        spec = importlib.util.find_spec(root)
    except (ImportError, ValueError):
        spec = None
    return spec.origin if spec else "NOT FOUND"


def python_imports(code):
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return set(), "syntax error line {}: {}".format(e.lineno, e.msg)
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
    return names, None


def mel_references(code):
    code = re.sub(r"//.*", "", code)
    words = set(re.findall(r"(?:^|[;{}(`])\s*([A-Za-z_]\w*)", code))
    found = {}
    for word in words:
        info = mel.eval('whatIs "{}"'.format(word))
        if "found in:" in info:
            found[word] = info.split("found in:", 1)[1].strip()
    return found


def analyse(code, source_type):
    refs, error = {}, None
    if source_type == "python":
        names, error = python_imports(code)
        refs = {n: module_location(n) for n in names}
    else:
        refs = mel_references(code)
        for path in re.findall(r'\bsource\s+"([^"]+)"', code):
            info = mel.eval('whatIs "{}"'.format(os.path.basename(path)))
            refs[path] = info.split("found in:")[-1].strip()
        for name in re.findall(r"\bimport\s+([A-Za-z_][\w.]*)", code):
            refs[name] = module_location(name)
    return refs, error


def get_advanced_skeleton():
    for shelf in load_all_shelves():
        for button in cmds.shelfLayout(shelf, q=True, childArray=True) or []:
            if cmds.objectTypeUI(button) != "shelfButton":
                continue  # separators etc.

            label = (cmds.shelfButton(button, q=True, label=True)
                     or cmds.shelfButton(button, q=True, annotation=True)
                     or button)
            code = cmds.shelfButton(button, q=True, command=True) or ""
            source_type = cmds.shelfButton(button, q=True, sourceType=True)
            if source_type != "mel":
                continue
            if label == "AdvancedSkeleton":
                return os.path.dirname(code.split('"')[1])
    return str()


