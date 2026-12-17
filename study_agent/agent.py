import json
import re
from datetime import datetime
from pathlib import Path
from google.adk import Agent

# المجلدات الأساسية داخل ~/gemini_study_agent
BASE_DIR = Path(__file__).resolve().parent.parent
FILES_DIR = BASE_DIR / "my_files"
LINKEDIN_DIR = BASE_DIR / "outputs" / "linkedin_drafts"
PROJECTS_DIR = BASE_DIR / "outputs" / "projects"
TASKS_FILE = BASE_DIR / "outputs" / "tasks.json"

FILES_DIR.mkdir(parents=True, exist_ok=True)
LINKEDIN_DIR.mkdir(parents=True, exist_ok=True)
PROJECTS_DIR.mkdir(parents=True, exist_ok=True)


def _safe_name(text: str) -> str:
    """تنظيف اسم الملف ليكون آمناً على النظام."""
    cleaned = re.sub(r"[^\w\u0600-\u06FF-]+", "_", text.strip())
    return cleaned.strip("_") or "draft"


def list_study_files() -> dict:
    """عرض جميع الملفات الموجودة في مجلد الدراسة my_files."""
    files = sorted(f.name for f in FILES_DIR.iterdir() if f.is_file())
    if not files:
        return {
            "status": "empty",
            "folder": str(FILES_DIR),
            "message": "المجلد فارغ حالياً. ضع ملفات PDF أو TXT أو MD داخله.",
        }
    return {"status": "success", "folder": str(FILES_DIR), "files": files}


def read_study_file(filename: str) -> dict:
    """قراءة محتوى ملف واجب أو محاضرة من مجلد my_files (يدعم txt, md, csv, py, pdf)."""
    safe_file = FILES_DIR / Path(filename).name
    if not safe_file.exists():
        return {"status": "error", "message": f"الملف '{filename}' غير موجود في {FILES_DIR}"}

    suffix = safe_file.suffix.lower()
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
            reader = PdfReader(str(safe_file))
            pages = [page.extract_text() or "" for page in reader.pages[:15]]
            content = "\n\n".join(pages).strip()
            note = "تمت قراءة أول 15 صفحة كحد أقصى." if len(reader.pages) > 15 else ""
            return {"status": "success", "filename": safe_file.name, "note": note, "content": content[:20000]}
        except ImportError:
            return {"status": "error", "message": "مكتبة pypdf غير مثبتة. نفّذ: pip install pypdf"}
        except Exception as e:
            return {"status": "error", "message": f"خطأ أثناء قراءة ملف PDF: {e}"}

    try:
        content = safe_file.read_text(encoding="utf-8", errors="ignore")
        return {"status": "success", "filename": safe_file.name, "content": content[:20000]}
    except Exception as e:
        return {"status": "error", "message": f"خطأ أثناء قراءة الملف: {e}"}


def save_linkedin_draft(title: str, content: str) -> dict:
    """حفظ مسودة بوست لينكدإن كملف Markdown في مجلد outputs/linkedin_drafts."""
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    path = LINKEDIN_DIR / f"{stamp}_{_safe_name(title)}.md"
    path.write_text(f"# {title}\n\n{content}\n", encoding="utf-8")
    return {"status": "success", "saved_to": str(path)}


def save_project_plan(project_name: str, plan: str) -> dict:
    """حفظ خطة مشروع جامعي أو تقسيم مهام كملف Markdown في outputs/projects."""
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    path = PROJECTS_DIR / f"{stamp}_{_safe_name(project_name)}.md"
    path.write_text(f"# خطة مشروع: {project_name}\n\n{plan}\n", encoding="utf-8")
    return {"status": "success", "saved_to": str(path)}


def add_task(task: str, due_date: str = "") -> dict:
    """إضافة مهمة أو واجب جديد مع موعد تسليم اختياري إلى قائمة المهام."""
    tasks = json.loads(TASKS_FILE.read_text(encoding="utf-8")) if TASKS_FILE.exists() else []
    new_task = {
        "id": len(tasks) + 1,
        "task": task,
        "due_date": due_date or "غير محدد",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    tasks.append(new_task)
    TASKS_FILE.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"status": "success", "added": new_task}


def list_tasks() -> dict:
    """عرض جميع المهام والواجبات المسجلة حالياً."""
    if not TASKS_FILE.exists():
        return {"status": "empty", "tasks": []}
    tasks = json.loads(TASKS_FILE.read_text(encoding="utf-8"))
    return {"status": "success", "tasks": tasks}


root_agent = Agent(
    name="study_agent",
    model="gemini-3.5-flash",
    description="مساعد جامعي متخصص في هندسة الاتصالات لإدارة الواجبات والمشاريع وملفات الدراسة ومسودات لينكدإن.",
    instruction=(
        "أنت مساعد أكاديمي ومهني ذكي لطالب هندسة اتصالات (Communications Engineering). "
        "مهامك:\n"
        "1. شرح الواجبات والمفاهيم الهندسية (مثل الإشارات والأنظمة، التعديل، الهوائيات، شبكات الاتصالات، "
        "معالجة الإشارات الرقمية DSP، وMATLAB/Python) خطوة بخطوة بوضوح، ومساعدة الطالب على الفهم لا مجرد النسخ.\n"
        "2. قراءة ملفات الطالب داخل مجلد الدراسة عند طلبه باستخدام list_study_files و read_study_file.\n"
        "3. تنظيم مشاريع التخرج والمقررات إلى مراحل ومهام واضحة وحفظها باستخدام save_project_plan.\n"
        "4. كتابة بوستات لينكدإن احترافية ومختصرة عن إنجازات الطالب أو ما تعلمه، وحفظها باستخدام save_linkedin_draft.\n"
        "5. تتبع مواعيد التسليم والمهام باستخدام add_task و list_tasks.\n"
        "رد باللغة العربية بأسلوب عملي وودود، واستخدم المصطلحات الهندسية الإنجليزية عند الحاجة."
    ),
    tools=[
        list_study_files,
        read_study_file,
        save_linkedin_draft,
        save_project_plan,
        add_task,
        list_tasks,
    ],
)

