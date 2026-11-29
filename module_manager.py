"""NEXORA local module manager."""
from __future__ import annotations
import importlib.util
import shutil
from pathlib import Path
import re

def _module_name(name: str) -> str:
    name = name.lower()
    if not re.fullmatch(r"[a-z][a-z0-9_-]*", name):
        raise ValueError("Invalid NEXORA module name.")
    return name

def _load(name: str, target: Path):
    spec = importlib.util.spec_from_file_location(f"nexora_module_{name}", target)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load NEXORA module: {name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def install_module(name: str, repo_root: Path, home: Path) -> None:
    name = _module_name(name)
    source = repo_root / "modules" / "available" / f"{name}.py"
    if not source.is_file():
        raise ValueError(f"NEXORA module not found: {name}")
    target_dir = home / "modules"
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"{name}.py"
    if target.exists():
        print(f"{name} is already installed.")
        return
    shutil.copy2(source, target)
    try:
        module = _load(name, target)
        setup = getattr(module, "install", None)
        if callable(setup):
            setup()
    except Exception:
        target.unlink(missing_ok=True)
        raise
    print(f"Installed NEXORA module: {name}")
    if name == "copilot":
        print("Launch the official GitHub Copilot CLI with: jarvis")

def list_modules(home: Path) -> list[str]:
    folder = home / "modules"
    if not folder.exists():
        return []
    return sorted(p.stem for p in folder.glob("*.py") if p.is_file())

def remove_module(name: str, home: Path) -> bool:
    name = _module_name(name)
    target = home / "modules" / f"{name}.py"
    if not target.is_file():
        return False
    module = _load(name, target)
    uninstall = getattr(module, "uninstall", None)
    if callable(uninstall):
        uninstall()
    target.unlink()
    print(f"Removed NEXORA module: {name}")
    return True

def launch_module(name: str, home: Path) -> bool:
    name = _module_name(name)
    target = home / "modules" / f"{name}.py"
    if not target.is_file():
        return False
    module = _load(name, target)
    run = getattr(module, "run", None)
    if not callable(run):
        raise RuntimeError(f"Module {name} does not provide run().")
    run()
    return True
