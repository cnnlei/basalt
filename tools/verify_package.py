#!/usr/bin/env python3
"""Verify an unpacked Basalt Qwen4 package without loading model weights."""
from pathlib import Path
import argparse
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="the unpacked basalt-*-windows-x64 directory")
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        raise AssertionError(f"package directory does not exist: {root}")
    sys.path.insert(0, str(root))
    required = [
        "bin/basalt.exe",
        "bin/basalt-bench.exe",
        "bin/basalt-probe.exe",
        "bin/basalt-vision.exe",
        "tools/convert/convert.py",
        "tools/model_file.py",
        "tools/gguf_reader.py",
        "tools/ggufq.py",
        "tools/convert/arch/__init__.py",
        "tools/tokenizer.py",
        "tools/migrations/config_v1_to_v2.py",
        "serve/engine/modelfile.py",
        "data/profiles/qwen4exp-40x256.prof",
        "data/draft-vocab/qwen4-mtp.txt",
        "BUILD-INFO.txt",
    ]
    missing = [name for name in required if not (root / name).is_file()]
    assert not missing, f"missing package files: {missing}"

    # Match the converter and serve.engine.modelfile import conventions.
    sys.path.insert(0, str(root / "tools" / "convert"))
    sys.path.insert(0, str(root / "tools"))
    from model_file import ModelFile  # noqa: F401
    from gguf_reader import GGUFFile  # noqa: F401
    import ggufq  # noqa: F401
    import model_sections  # noqa: F401
    import checkpoint  # noqa: F401
    import dflash2_attach  # noqa: F401
    import tools.tokenizer  # noqa: F401
    from serve.engine.modelfile import ModelSpec, model_config  # noqa: F401

    print("PASS: package layout, converter imports and server model-file imports verified")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (AssertionError, ImportError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
