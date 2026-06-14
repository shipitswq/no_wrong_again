import json
import shutil
from datetime import date
from pathlib import Path
from typing import Optional
from backend.config import DATA_DIR


def _get_next_id(grade: str, subject: str) -> str:
    today = date.today().isoformat()
    prefix = f"{today}_"
    sub_dir = DATA_DIR / grade / subject
    if sub_dir.exists():
        existing = [d.name for d in sub_dir.iterdir() if d.is_dir() and d.name.startswith(prefix)]
        max_num = 0
        for name in existing:
            try:
                num = int(name.split("_")[-1])
                max_num = max(max_num, num)
            except (IndexError, ValueError):
                continue
        return f"{prefix}{max_num + 1:03d}"
    return f"{prefix}001"


def save_submission(grade: str, subject: str, image_bytes: bytes, image_ext: str, analysis: dict) -> dict:
    sub_id = _get_next_id(grade, subject)
    sub_dir = DATA_DIR / grade / subject / sub_id
    sub_dir.mkdir(parents=True, exist_ok=True)

    img_filename = f"original{image_ext}"
    img_path = sub_dir / img_filename
    with open(img_path, "wb") as f:
        f.write(image_bytes)

    metadata = {
        "id": sub_id,
        "grade": grade,
        "subject": subject,
        "date": date.today().isoformat(),
        "title": analysis.get("title", ""),
        "original_image": img_filename,
        "extracted_problem": analysis.get("extracted_problem", ""),
        "error_analysis": analysis.get("error_analysis", {}),
        "solution_approach": analysis.get("solution_approach", {}),
        "similar_problem": analysis.get("similar_problem", {}),
    }

    with open(sub_dir / "metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    _update_index(metadata)
    return metadata


def _update_index(metadata: dict):
    index_path = DATA_DIR / "index.json"
    if index_path.exists():
        with open(index_path, "r", encoding="utf-8") as f:
            index = json.load(f)
    else:
        index = {"records": []}

    index["records"].append({
        "id": metadata["id"],
        "grade": metadata["grade"],
        "subject": metadata["subject"],
        "title": metadata.get("title", ""),
        "date": metadata.get("date", ""),
        "error_type": metadata.get("error_analysis", {}).get("error_type", ""),
    })

    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)


def get_submissions(grade: Optional[str] = None, subject: Optional[str] = None) -> list:
    index_path = DATA_DIR / "index.json"
    if not index_path.exists():
        return []

    with open(index_path, "r", encoding="utf-8") as f:
        index = json.load(f)

    records = index.get("records", [])
    if grade:
        records = [r for r in records if r["grade"] == grade]
    if subject:
        records = [r for r in records if r["subject"] == subject]

    records.sort(key=lambda r: (r.get("date", ""), r.get("id", "")), reverse=True)
    return records


def get_submission_detail(sub_id: str) -> Optional[dict]:
    index_path = DATA_DIR / "index.json"
    if not index_path.exists():
        return None

    with open(index_path, "r", encoding="utf-8") as f:
        index = json.load(f)

    record = None
    for r in index.get("records", []):
        if r["id"] == sub_id:
            record = r
            break

    if not record:
        return None

    meta_path = DATA_DIR / record["grade"] / record["subject"] / sub_id / "metadata.json"
    if not meta_path.exists():
        return None

    with open(meta_path, "r", encoding="utf-8") as f:
        return json.load(f)


def delete_submission(sub_id: str) -> bool:
    index_path = DATA_DIR / "index.json"
    if not index_path.exists():
        return False

    with open(index_path, "r", encoding="utf-8") as f:
        index = json.load(f)

    new_records = []
    removed = None
    for r in index.get("records", []):
        if r["id"] == sub_id:
            removed = r
        else:
            new_records.append(r)

    if not removed:
        return False

    index["records"] = new_records
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)

    sub_dir = DATA_DIR / removed["grade"] / removed["subject"] / sub_id
    if sub_dir.exists():
        shutil.rmtree(sub_dir)

    _clean_empty_dirs(DATA_DIR / removed["grade"] / removed["subject"])
    _clean_empty_dirs(DATA_DIR / removed["grade"])

    return True


def _clean_empty_dirs(path: Path):
    if path.exists() and not any(path.iterdir()):
        path.rmdir()


def get_subject_tree() -> dict:
    if not DATA_DIR.exists():
        return {}

    tree = {}
    for grade_dir in sorted(DATA_DIR.iterdir()):
        if not grade_dir.is_dir() or grade_dir.name.startswith("_"):
            continue
        subjects = []
        for subject_dir in sorted(grade_dir.iterdir()):
            if subject_dir.is_dir():
                subjects.append(subject_dir.name)
        if subjects:
            tree[grade_dir.name] = subjects

    return tree
