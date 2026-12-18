import json
import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="PROMETHEUS", version="0.1.0", description="Multi-agent task planning prototype")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


class TaskRequest(BaseModel):
    task: str = Field(min_length=8, max_length=2000)


def demo_result(task: str) -> dict[str, Any]:
    """Transparent offline demo: planning only, no code is generated or executed."""
    return {
        "mode": "demo",
        "summary": "تم استلام المهمة وتحويلها إلى خطة أولية. هذه نتيجة تجريبية دون اتصال بنموذج ذكاء اصطناعي.",
        "agents": [
            {
                "name": "الباحث",
                "role": "تحليل المتطلبات",
                "status": "completed",
                "result": f"المهمة: {task}\nتم تحديد الهدف العام. يلزم توضيح المدخلات والنتيجة المطلوبة والقيود قبل التنفيذ."
            },
            {
                "name": "المهندس",
                "role": "تصميم الحل",
                "status": "completed",
                "result": "اقتراح أولي: تقسيم الحل إلى وحدات صغيرة، تحديد التقنيات، ثم بناء نموذج أولي محدود الصلاحيات."
            },
            {
                "name": "المختبِر",
                "role": "مراجعة المخاطر والجودة",
                "status": "completed",
                "result": "قبل التنفيذ: إعداد حالات اختبار، منع الوصول غير المصرح به للملفات أو الشبكة، وعدم تشغيل أي كود مولّد على الخادم."
            }
        ],
        "next_steps": [
            "تحويل الخطة إلى مواصفات تقنية قابلة للتنفيذ.",
            "بناء الأداة داخل بيئة اختبار معزولة.",
            "تشغيل اختبارات الجودة والأمان قبل عرض النتيجة."
        ],
        "notice": "الإصدار 0.1 يخطط للمهام فقط. لا ينشئ ملفات تنفيذية ولا يشغّل كوداً."
    }


async def ai_result(task: str) -> dict[str, Any]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return demo_result(task)

    try:
        from openai import AsyncOpenAI
        client = AsyncOpenAI(api_key=api_key)
        model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
        prompt = f"""
أنت نواة PROMETHEUS، نظام تنسيق وكلاء ذكاء اصطناعي.
حلّل طلب المستخدم التالي وأنشئ خطة آمنة قابلة للتنفيذ لاحقاً.
لا تدّعِ تنفيذ أي عمل. لا تقترح تجاوز الصلاحيات أو تشغيل كود غير موثوق.
أعد JSON فقط بالشكل:
{{
 "summary": "ملخص عربي",
 "agents": [
  {{"name":"الباحث","role":"تحليل المتطلبات","status":"completed","result":"..."}},
  {{"name":"المهندس","role":"تصميم الحل","status":"completed","result":"..."}},
  {{"name":"المختبِر","role":"مراجعة المخاطر والجودة","status":"completed","result":"..."}}
 ],
 "next_steps": ["...", "...", "..."],
 "notice": "..."
}}
اجعل النتائج محددة بالنسبة للطلب ولا تخترع حقائق.
المهمة: {task}
"""
        response = await client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.3,
        )
        data = json.loads(response.choices[0].message.content or "{}")
        data["mode"] = "ai"
        data.setdefault("agents", [])
        data.setdefault("next_steps", [])
        data.setdefault("notice", "تم إنشاء خطة بواسطة نموذج الذكاء الاصطناعي. لم يتم تنفيذ المهمة.")
        return data
    except Exception as exc:
        # Do not leak provider details or secrets to the browser.
        raise HTTPException(status_code=502, detail="تعذّر الاتصال بنموذج الذكاء الاصطناعي. تحقق من إعدادات الخادم.") from exc


@app.get("/")
async def home():
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "0.1.0", "ai_configured": bool(os.getenv("OPENAI_API_KEY"))}


@app.post("/api/plan")
async def create_plan(payload: TaskRequest):
    return await ai_result(payload.task.strip())
