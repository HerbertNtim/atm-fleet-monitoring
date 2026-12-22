
from pathlib import Path

project_root = Path(__file__).resolve().parent
requirements_path = project_root / "src" / "requirements.txt"

# Dependencies required by AWS Lambda handlers only.
lambda_dependencies = [
    "boto3>=1.35,<2",
]

requirements_path.write_text(
    "\n".join(lambda_dependencies) + "\n",
    encoding="utf-8",
)

print(f"Generated Lambda requirements: {requirements_path}")
