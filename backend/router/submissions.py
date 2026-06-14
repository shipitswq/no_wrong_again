import json
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import HTMLResponse, FileResponse
from jinja2 import Environment, FileSystemLoader
from starlette.requests import Request

from backend.config import DATA_DIR, TEMPLATES_DIR
from backend.services import ai_service, storage_service

router = APIRouter(prefix="/api")
jinja_env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))


@router.get("/submissions")
async def list_submissions(grade: str = "", subject: str = ""):
    g = grade.strip() or None
    s = subject.strip() or None
    records = storage_service.get_submissions(grade=g, subject=s)
    return {"records": records}


@router.post("/submissions")
async def create_submission(
    grade: str = Form(...),
    subject: str = Form(...),
    image: UploadFile = File(...),
):
    image_bytes = await image.read()
    if not image_bytes:
        raise HTTPException(400, "图片不能为空")

    ext = Path(image.filename).suffix.lower() if image.filename else ".jpg"
    if ext not in (".jpg", ".jpeg", ".png", ".webp"):
        ext = ".jpg"

    temp_dir = DATA_DIR / "__temp__"
    temp_dir.mkdir(parents=True, exist_ok=True)
    temp_path = temp_dir / f"temp{ext}"
    with open(temp_path, "wb") as f:
        f.write(image_bytes)

    try:
        analysis = ai_service.analyze_problem(temp_path)
    except Exception as e:
        if temp_path.exists():
            temp_path.unlink()
        raise HTTPException(500, f"AI 分析失败：{str(e)}")

    if temp_path.exists():
        temp_path.unlink()

    try:
        metadata = storage_service.save_submission(grade, subject, image_bytes, ext, analysis)
    except Exception as e:
        raise HTTPException(500, f"保存失败：{str(e)}")

    return {"success": True, "submission": metadata}


@router.get("/submissions/{sub_id}")
async def get_submission(sub_id: str):
    detail = storage_service.get_submission_detail(sub_id)
    if not detail:
        raise HTTPException(404, "错题不存在")
    return detail


@router.delete("/submissions/{sub_id}")
async def delete_submission(sub_id: str):
    success = storage_service.delete_submission(sub_id)
    if not success:
        raise HTTPException(404, "错题不存在")
    return {"success": True}


@router.get("/print/{sub_id}", response_class=HTMLResponse)
async def print_submission(request: Request, sub_id: str):
    detail = storage_service.get_submission_detail(sub_id)
    if not detail:
        raise HTTPException(404, "错题不存在")
    # 转换 Markdown 表格为 HTML 表格（兼容已有数据）
    if detail.get("extracted_problem"):
        detail["extracted_problem"] = ai_service.markdown_table_to_html(detail["extracted_problem"])
    if detail.get("similar_problem", {}).get("question"):
        detail["similar_problem"]["question"] = ai_service.markdown_table_to_html(detail["similar_problem"]["question"])
    template = jinja_env.get_template("print.html")
    html = template.render(request=request, submission=detail)
    return HTMLResponse(html)


@router.get("/subjects")
async def get_subjects():
    tree = storage_service.get_subject_tree()
    return tree


@router.get("/images/{sub_id}")
async def get_submission_image(sub_id: str):
    detail = storage_service.get_submission_detail(sub_id)
    if not detail:
        raise HTTPException(404, "错题不存在")

    img_path = DATA_DIR / detail["grade"] / detail["subject"] / sub_id / detail["original_image"]
    if not img_path.exists():
        raise HTTPException(404, "图片不存在")

    return FileResponse(str(img_path))
