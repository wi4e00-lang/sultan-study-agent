import os
from pathlib import Path
from dotenv import load_dotenv
from google.adk import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from study_agent.agent import root_agent

# تحميل المفاتيح من study_agent/.env
load_dotenv(Path(__file__).resolve().parent / "study_agent" / ".env")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

APP_NAME = "study_agent_telegram"
session_service = InMemorySessionService()
runner = Runner(agent=root_agent, app_name=APP_NAME, session_service=session_service)


async def ensure_session(user_id: str, session_id: str) -> None:
    existing = await session_service.get_session(
        app_name=APP_NAME, user_id=user_id, session_id=session_id
    )
    if existing is None:
        await session_service.create_session(
            app_name=APP_NAME, user_id=user_id, session_id=session_id
        )


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "أهلاً! أنا Sultan’s agent 🤖📡\n"
        "تقدر تطلب مني شرح واجبات، تنظيم مشروع، إضافة مهام، أو كتابة بوستات لينكدإن."
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return

    user_id = str(update.effective_user.id)
    session_id = str(update.effective_chat.id)
    await ensure_session(user_id, session_id)

    content = types.Content(role="user", parts=[types.Part(text=update.message.text)])
    reply_text = "ما وصلني رد، جرّب ترسل رسالتك مرة ثانية."

    async for event in runner.run_async(
        user_id=user_id, session_id=session_id, new_message=content
    ):
        if event.is_final_response() and event.content and event.content.parts:
            text_parts = [p.text for p in event.content.parts if getattr(p, "text", None)]
            if text_parts:
                reply_text = "\n".join(text_parts)

    # تقسيم الرد لو كان أطول من حد تيليجرام (4096 حرف)
    for i in range(0, len(reply_text), 4000):
        await update.message.reply_text(reply_text[i : i + 4000])


def main() -> None:
    if not TELEGRAM_TOKEN:
        raise ValueError("أضف TELEGRAM_BOT_TOKEN داخل ملف study_agent/.env أولاً.")
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("🤖 البوت شغال الحين! أرسل له رسالة في تيليجرام (لإيقافه اضغط Ctrl+C).")
    app.run_polling()


if __name__ == "__main__":
    main()
