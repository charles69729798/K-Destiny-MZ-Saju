import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, Dict, Any, List
from pydantic import BaseModel
import os
import json
import sys
import subprocess
from dotenv import load_dotenv
import hashlib
from datetime import datetime
import random
from saju_engine import analyze_destiny
from ai_search import search_idol_perplexity

# Load environment variables
load_dotenv()

app = FastAPI(
    title="K-Destiny AI API",
    description="Real-time Saju + MBTI Matching via Wikipedia + 나무위키"
)

# CORS setup
# 환경 변수에 관계없이 모든 도메인/포트에서의 접근을 허용하여 접속 포트 불일치 근본 원인 해결
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "Welcome to K-Destiny AI API", "status": "active"}


@app.get("/api/idols/popular")
def get_popular_idols():
    pool = [
        {"name_kr": "장원영", "name_en": "Wonyoung", "group": "IVE"},
        {"name_kr": "카리나", "name_en": "Karina", "group": "aespa"},
        {"name_kr": "정국", "name_en": "Jungkook", "group": "BTS"},
        {"name_kr": "차은우", "name_en": "Cha Eun-woo", "group": "ASTRO"},
        {"name_kr": "윈터", "name_en": "Winter", "group": "aespa"},
        {"name_kr": "제니", "name_en": "Jennie", "group": "BLACKPINK"},
        {"name_kr": "지수", "name_en": "Jisoo", "group": "BLACKPINK"},
        {"name_kr": "한소희", "name_en": "Han So-hee", "group": "Actor"},
        {"name_kr": "고윤정", "name_en": "Go Youn-jung", "group": "Actor"},
        {"name_kr": "이도현", "name_en": "Lee Do-hyun", "group": "Actor"},
        {"name_kr": "송강", "name_en": "Song Kang", "group": "Actor"},
        {"name_kr": "변우석", "name_en": "Byeon Woo-seok", "group": "Actor"},
        {"name_kr": "로제", "name_en": "Rosé", "group": "BLACKPINK"},
        {"name_kr": "민지", "name_en": "Minji", "group": "NewJeans"},
        {"name_kr": "하니", "name_en": "Hanni", "group": "NewJeans"}
    ]
    
    # 매일 자정에 추천 목록이 변동되도록, 현재 날짜 문자열을 Random Seed로 사용
    today_str = datetime.now().strftime("%Y-%m-%d")
    seed_val = int(hashlib.md5(today_str.encode()).hexdigest(), 16)
    
    rng = random.Random(seed_val)
    selected = rng.sample(pool, 5) # 5명 랜덤 추출
    
    # 추출된 5명에게 순차적인 고정 이미지 ID (1~5) 부여하여 썸네일 랜덤 매핑 방지
    popular_list = []
    for idx, idol in enumerate(selected):
        popular_list.append({
            "id": idx + 1,
            "name_kr": idol["name_kr"],
            "name_en": idol["name_en"],
            "group": idol["group"],
            "img_id": str(idx + 1)
        })
        
    return {"status": "success", "data": popular_list}


@app.get("/api/idol/candidates")
def get_idol_candidates(name: str = Query(..., min_length=1)):
    """
    Wikipedia에서 이름과 일치하는 후보 목록을 반환합니다.
    복수의 候補가 있을 경우 프론트엔드에서 사용자에게 선택을 요청합니다.
    """
    print(f"🔍 [API] Candidates Request: {name}")
    try:
        script_path = os.path.join(os.path.dirname(__file__), "run_search.py")

        # get_candidates를 subprocess로 실행
        result = subprocess.run(
            [sys.executable, "-c",
             f"import sys; sys.path.insert(0, r'{os.path.dirname(__file__)}'); "
             f"from run_search import get_candidates; import json; "
             f"print(json.dumps(get_candidates({repr(name)}), ensure_ascii=False))"],
            capture_output=True, text=True, encoding="utf-8", timeout=30
        )
        if result.returncode == 0 and result.stdout.strip():
            candidates = json.loads(result.stdout.strip())
            if candidates:
                return {"status": "success", "candidates": candidates}

        return {"status": "not_found", "candidates": []}
    except Exception as e:
        print(f"❌ Candidates Error: {e}")
        return {"status": "error", "candidates": []}


@app.get("/api/idol/search")
def search_idol_info(
    name: str = Query(..., min_length=1),
    wiki_title: str = Query("", description="Confirmed Wikipedia page title"),
    wiki_lang: str = Query("en", description="Wikipedia language (en/ko)"),
):
    """
    아이돌 정보 검색.
    - wiki_title 없음: 일반 검색 (상위 후보 자동 선택)
    - wiki_title 있음: 사용자가 선택한 Wikipedia 항목으로 정확 조회
    """
    print(f"🚀 [API] Search: {name} | wiki_title={wiki_title}")

    try:
        ai_result = search_idol_perplexity(name, wiki_title=wiki_title, wiki_lang=wiki_lang)

        if ai_result and ai_result.get("birth_date"):
            return {"status": "success", "data": ai_result}

        return {
            "status": "not_found",
            "message": f"Could not find verified data for {name}. Please enter manually.",
            "data": {
                "name": name,
                "birth_date": "",
                "gender": "female",
                "mbti": ""
            }
        }
    except Exception as e:
        print(f"❌ API Error: {e}")
        return {"status": "error", "message": str(e), "data": None}


@app.get("/api/idol/assistant")
def assistant_search(name: str):
    """
    정규 데이터가 없을 때 구글/DuckDuckGo 스니펫 검색을 통해 생년월일과 MBTI를 유추해줍니다.
    """
    try:
        from run_search import get_assistant_info
        info = get_assistant_info(name)
        return {"status": "success", "data": info}
    except Exception as e:
        print(f"❌ Assistant API Error: {e}")
        return {"status": "error", "message": str(e), "data": {"birth_date": "", "mbti": ""}}

@app.get("/api/saju/analyze")
def analyze_saju(
    birth_date: str, 
    gender: str = "female",
    user_mbti: str = "",
    idol_name: str = "",
    idol_mbti: str = "",
    idol_birth_date: str = "",
    lang: str = "ko"
):
    result = analyze_destiny(birth_date, gender, user_mbti, idol_name, idol_mbti, idol_birth_date, lang)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"status": "success", "analysis": result}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
