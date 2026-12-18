"""Normalize a private copy of the pinned uv runtime before signing it."""
import ast
import py_compile
import subprocess
import sys
from pathlib import Path


def relocate_config(root, config):
    # uv expands the installation prefix into a literal build_time_vars dict.
    # Keep compiler flags intact, but resolve every prefix against the running
    # interpreter, including lists of paths such as DESTDIRS.
    source = config.read_text(encoding="utf-8")
    marker = "# Relocated for Horonotace\n"
    if not source.startswith(marker):
        assignment, = ast.parse(source).body
        values = ast.literal_eval(assignment.value)
        prefix = values["prefix"]
        builddir = values["abs_builddir"]
        if not Path(prefix).is_absolute():
            raise ValueError("Expected an absolute installation prefix in uv's sysconfig data")
        drop_builddir = Path(builddir).is_absolute()
        lines = [marker + "import sys", "build_time_vars = {"]
        for key, value in values.items():
            if isinstance(value, str):
                if drop_builddir:
                    value = value.replace(builddir, ".")
                expression = " + sys.base_prefix + ".join(map(repr, value.split(prefix)))
            else:
                expression = repr(value)
            lines.append(f"    {key!r}: {expression},")
        config.write_text("\n".join(lines) + "\n}\n", encoding="utf-8")

    # Previously prepared copies may also contain the absolute paths in bytecode.
    for cached in (config.parent / "__pycache__").glob(config.stem + ".*.pyc"):
        cached.unlink()
    py_compile.compile(str(config), dfile=str(config.relative_to(root)), doraise=True,
                       invalidation_mode=py_compile.PycInvalidationMode.CHECKED_HASH)


def relocate(root):
    stdlib = root / "lib/python3.12"
    site = stdlib / "site-packages"
    # The app imports jsonschema. Its CLI points to a temporary interpreter.
    (site / ".lock").unlink(missing_ok=True)
    (site / "bin/jsonschema").unlink(missing_ok=True)
    relocate_config(root, stdlib / "_sysconfigdata__darwin_darwin.py")

    library = root / "lib/libpython3.12.dylib"
    name = "@rpath/" + library.name
    if subprocess.check_output(["otool", "-D", library], text=True).splitlines()[1:] != [name]:
        subprocess.run(["install_name_tool", "-id", name, library], check=True)
        # Changing the load command invalidates the original Mach-O signature.
        subprocess.run(["codesign", "--force", "--sign", "-", library], check=True)


if __name__ == "__main__":
    relocate(Path(sys.argv[1]))
