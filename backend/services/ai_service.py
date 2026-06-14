import base64
import json
import re
from pathlib import Path

from openai import OpenAI

from backend.config import DASHSCOPE_API_KEY, QWEN_VL_MODEL

_client = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        if not DASHSCOPE_API_KEY:
            raise ValueError(
                "DASHSCOPE_API_KEY 未设置。请通过环境变量设置：\n"
                "  $env:DASHSCOPE_API_KEY='sk-xxxxxx'\n"
            )
        _client = OpenAI(
            api_key=DASHSCOPE_API_KEY,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        )
    return _client


def analyze_problem(image_path: Path) -> dict:
    client = _get_client()

    with open(image_path, "rb") as f:
        image_bytes = f.read()

    ext = image_path.suffix.lower()
    mime_map = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
    mime_type = mime_map.get(ext, "image/jpeg")

    base64_image = base64.b64encode(image_bytes).decode("utf-8")
    data_url = f"data:{mime_type};base64,{base64_image}"

    prompt = """你是一位资深教师。请分析这张错题图片中的题目，以 JSON 格式返回以下信息：

1. "extracted_problem": 提取题目原文，去除手写笔迹，还原为干净的题目文本。
   注意：如果题目中有表格，请使用 HTML <table> 标签来保留表格格式（不要用 Markdown 表格语法）。
   如果表格中包含 (    ) 类型的填空括号，请保留在原位。
   示例表格格式：
   <table>
   <thead><tr><th>名称</th><th>数量</th></tr></thead>
   <tbody><tr><td>水</td><td>100吨</td></tr></tbody>
   </table>

2. "title": 简短标题（如"水电气费用计算"）

3. "error_analysis": {
     "error_type": "概念混淆/计算失误/审题不清/方法不当/其他",
     "detail": "分析错误原因"
   }

4. "solution_approach": {
     "key_points": ["考点1", "考点2"],
     "steps": ["步骤1", "步骤2", ...],
     "answer": "正确答案"
   }

5. "similar_problem": {
     "question": "同知识点同类题（不含答案）",
     "answer": "答案"
   }

注意：extracted_problem 必须是完整的题目原文，不包含任何手写笔迹。
请确保返回的是合法 JSON。"""

    response = client.chat.completions.create(
        model=QWEN_VL_MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": data_url}},
                    {"type": "text", "text": prompt},
                ],
            }
        ],
        temperature=0.7,
        max_tokens=4096,
    )

    content = response.choices[0].message.content

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        pass

    json_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", content)
    if json_match:
        try:
            return json.loads(json_match.group(1))
        except json.JSONDecodeError:
            pass

    brace_match = re.search(r"\{[\s\S]*\}", content)
    if brace_match:
        try:
            return json.loads(brace_match.group())
        except json.JSONDecodeError:
            pass

    raise ValueError(f"AI 返回无法解析的 JSON：{content[:500]}")


def markdown_table_to_html(text: str) -> str:
    """将文本中的 Markdown 表格转换为 HTML 表格"""
    lines = text.split("\n")
    result = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("|") and line.strip().endswith("|"):
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                table_lines.append(lines[i])
                i += 1
            if len(table_lines) >= 2 and "---" in table_lines[1]:
                headers = [c.strip() for c in table_lines[0].split("|")[1:-1]]
                rows = [[c.strip() for c in row.split("|")[1:-1]] for row in table_lines[2:]]
            elif len(table_lines) >= 1:
                headers = [c.strip() for c in table_lines[0].split("|")[1:-1]]
                rows = [[c.strip() for c in row.split("|")[1:-1]] for row in table_lines[1:]]
            else:
                headers, rows = [], []
            html = '<div class="table-wrap"><table>'
            if headers:
                html += "<thead><tr>" + "".join(f"<th>{h}</th>" for h in headers) + "</tr></thead>"
            if rows:
                html += "<tbody>"
                for row in rows:
                    html += "<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>"
                html += "</tbody>"
            html += "</table></div>"
            result.append(html)
        else:
            result.append(line)
            i += 1
    return "\n".join(result)
