import hashlib
import importlib.util
from pathlib import Path

import pytest


# The registry is a standalone script, not an installed Python package.
spec = importlib.util.spec_from_file_location(
    "registry", Path(__file__).resolve().parents[1] / "scripts" / "registry.py"
)
registry = importlib.util.module_from_spec(spec)
spec.loader.exec_module(registry)


@pytest.fixture
def skill(tmp_path):
    skill_dir = tmp_path / "sample"
    skill_dir.mkdir()
    (skill_dir / "SKILL.md").write_text(
        "---\nname: sample\ndescription: Fixture skill\n---\n"
        "# Sample\n\n[Usage](references/usage.md)\n",
        encoding="utf-8",
    )
    references = skill_dir / "references"
    references.mkdir()
    (references / "usage.md").write_text("Usage notes.\n", encoding="utf-8")
    return skill_dir


def test_missing_skill_file(tmp_path):
    assert registry.validate_skill(tmp_path) == ["missing SKILL.md"]


@pytest.mark.parametrize(
    ("name", "description", "problem"),
    [
        ("different", "Fixture skill", "frontmatter name 'different' must equal the folder name 'sample'"),
        ("sample", "", "frontmatter description is required"),
        ("sample", "x" * 1025, "description is 1025 characters (max 1024)"),
    ],
)
def test_invalid_frontmatter(skill, name, description, problem):
    (skill / "SKILL.md").write_text(
        f'---\nname: {name}\ndescription: "{description}"\n---\n',
        encoding="utf-8",
    )
    assert registry.validate_skill(skill) == [problem]


def test_rejects_file_outside_references(skill):
    (skill / "extra.md").write_text("Not a reference.\n", encoding="utf-8")
    assert registry.validate_skill(skill) == [
        "extra.md: only SKILL.md and references/<name>.md are allowed"
    ]


def test_rejects_symlink(skill):
    link = skill / "references" / "alias.md"
    try:
        link.symlink_to("usage.md")
    except OSError as exc:
        # Windows may prohibit creating symlinks without Developer Mode.
        if getattr(exc, "winerror", None) != 1314:
            raise
        pytest.skip("Windows does not grant symlink creation privilege")
    assert registry.validate_skill(skill) == ["references/alias.md: symlinks are not allowed"]


def test_rejects_non_utf8_file(skill):
    (skill / "references" / "invalid.md").write_bytes(b"\xff")
    assert registry.validate_skill(skill) == ["references/invalid.md: not UTF-8 text"]


def test_rejects_link_to_missing_reference(skill):
    (skill / "references" / "usage.md").unlink()
    assert registry.validate_skill(skill) == [
        "SKILL.md links to missing file references/usage.md"
    ]


def test_valid_skill_and_index_hashes(skill):
    assert registry.validate_skill(skill) == []
    entry = registry.entry(skill)
    assert entry["name"] == "sample"
    assert entry["path"] == "skills/sample"
    expected_files = []
    for path in ("SKILL.md", "references/usage.md"):
        contents = (skill / path).read_bytes()
        expected_files.append(
            {"path": path, "sha256": hashlib.sha256(contents).hexdigest(), "size": len(contents)}
        )
    assert sorted(entry["files"], key=lambda file: file["path"]) == expected_files
