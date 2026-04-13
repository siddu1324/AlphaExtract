import json
import subprocess
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
PACKAGE_JSON_PATH = ROOT_DIR / "package.json"
WORKFLOW_PATH = ROOT_DIR / ".github" / "workflows" / "release-preflight.yml"
VALIDATOR_PATH = ROOT_DIR / "infra" / "scripts" / "validate-vercel-services.mjs"
EXPECTED_RELEASE_PREFLIGHT = (
    "npm run check:deploy && npm run lint:web && npm run lint:api && "
    "npm run test:web && npm run test:api"
)


def test_root_package_json_exposes_release_preflight_scripts() -> None:
    package = json.loads(PACKAGE_JSON_PATH.read_text())
    scripts = package["scripts"]

    assert scripts["check:deploy"] == "node infra/scripts/validate-vercel-services.mjs"
    assert scripts["preflight:release"] == EXPECTED_RELEASE_PREFLIGHT


def test_vercel_services_validator_accepts_current_repo_manifest() -> None:
    result = subprocess.run(
        ["node", str(VALIDATOR_PATH)],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "Vercel Services manifest is valid for AlphaExtract Live." in result.stdout


def test_release_preflight_workflow_bootstraps_node_and_conda() -> None:
    workflow = WORKFLOW_PATH.read_text()

    assert "pull_request" in workflow
    assert "push" in workflow
    assert "actions/setup-node" in workflow
    assert "conda-incubator/setup-miniconda" in workflow
    assert "environment-file: apps/api/environment.yml" in workflow
    assert "npm ci" in workflow
    assert "npm run preflight:release" in workflow
