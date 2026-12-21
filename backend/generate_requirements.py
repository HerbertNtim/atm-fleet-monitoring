import tomllib
from pathlib import Path

project_root = Path(__file__).resolve().parent
pyproject_path = project_root / "pyproject.toml"
requirements_path = project_root / "src" / "requirements.txt"

with pyproject_path.open("rb") as file:
    config = tomllib.load(file)

dependencies = config["project"]["dependencies"]

requirements_path.write_text(
    "\n".join(dependencies) + "\n",
    encoding="utf-8",
)

print(f"Generated: {requirements_path}")
