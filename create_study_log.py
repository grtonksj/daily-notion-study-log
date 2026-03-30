import anthropic
import requests
import os
from datetime import datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))
today = datetime.now(KST).strftime("%Y-%m-%d")

ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
NOTION_TOKEN = os.environ["NOTION_TOKEN"]
NOTION_PARENT_PAGE_ID = os.environ["NOTION_PARENT_PAGE_ID"]

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

prompt = f"""
오늘({today}) 외국어 학습 로그를 만들어줘.

사용자 정보:
- 직업: 웹 개발자
- 영어 수준: 토익 900+
- 영어 목표: LLM 프롬프트를 영어로 작성하기
- 일본어 수준: N3
- 일본어 목표: 일본 여행 중 불편함 없이 소통하기

아래 형식으로 정확히 작성해줘 (다른 말 없이):

🇺🇸 English — LLM Prompting
📌 오늘의 문장
[실용적인 LLM 프롬프트 영어 문장 1개]
📝 해석: [한국어 해석]
💡 포인트: [웹 개발자에게 유용한 활용 팁]

---

🇯🇵 日本語 — 여행 회화
📌 오늘의 문장
[일본 여행에서 쓸 수 있는 N4 수준 문장 1개]
📝 해석: [한국어 해석]
💡 포인트: [문법 또는 여행 상황 설명]
"""

message = client.messages.create(
    model="claude-opus-4-20250514",
    max_tokens=1000,
    messages=[{"role": "user", "content": prompt}]
)

content_text = message.content[0].text
paragraphs = content_text.strip().split("\n")

children = []
for line in paragraphs:
    if line.strip():
        children.append({
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [{"type": "text", "text": {"content": line}}]
            }
        })

headers = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}

data = {
    "parent": {"page_id": NOTION_PARENT_PAGE_ID},
    "icon": {"type": "emoji", "emoji": "📚"},
    "properties": {
        "title": [{"text": {"content": f"{today} 외국어 학습 로그"}}]
    },
    "children": children
}

res = requests.post("https://api.notion.com/v1/pages", headers=headers, json=data)
result = res.json()

if res.status_code == 200:
    print(f"✅ 페이지 생성 완료: {result['url']}")
else:
    print(f"❌ 실패: {result}")
    exit(1)