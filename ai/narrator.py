import os
from pathlib import Path
from dotenv import load_dotenv

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

# 🔐 환경변수 로드
load_dotenv()

# =========================
# VectorStore 로드 (절대 생성 ❌)
# =========================
INDEX_PATH = Path("ai/vector_index")

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vectorstore = FAISS.load_local(
    str(INDEX_PATH),
    embeddings,
    allow_dangerous_deserialization=True
)

retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

# =========================
# narrate 함수 (요청 시 실행)
# =========================
def narrate(question: str, room=None, puzzle_state=None, story_rules_path=None) -> str:
    print("QUESTION:", question)
    print("STORY RULES PATH:", story_rules_path)

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash-lite",
        temperature=0.2,
        api_key=os.getenv("GEMINI_API_KEY"),
    )

    context = ""
    if story_rules_path and story_rules_path.exists():
        context = story_rules_path.read_text(encoding="utf-8")

    if puzzle_state:
        context += f"\n[puzzle_state]\n{puzzle_state.__dict__}"

    messages = [
        SystemMessage(
            content=(
                "너는 게임을 진행하는 진행자다.\n"
                "롤북의 정보를 바탕으로 플레이어에게 정확하게 설명해라.\n"
                "플레이어의 질문에 자연어로 답하라."
                "{\n"
                '  "narration": "플레이어에게 보여줄 설명",\n'
                '  "game_clear": false\n'
                "}\n\n"
            )
        ),
        SystemMessage(content=f"[룰북]\n{context}"),
        HumanMessage(content=question),
    ]

    return llm.invoke(messages).content
