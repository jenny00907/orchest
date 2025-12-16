"""사용 가능한 Gemini 모델 목록 확인 스크립트"""
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")

if not api_key:
    print("❌ GOOGLE_API_KEY 또는 GEMINI_API_KEY 환경 변수가 설정되지 않았습니다.")
    exit(1)

print(f"✅ API Key 확인됨: {api_key[:10]}...")
print("\n사용 가능한 모델 테스트 중...\n")

# 테스트할 모델 이름들
test_models = [
    "gemini-pro",
    "gemini-1.5-pro",
    "gemini-1.5-flash",
    "gemini-1.5-pro-latest",
    "models/gemini-pro",
    "models/gemini-1.5-pro",
    "models/gemini-1.5-flash",
]

for model_name in test_models:
    try:
        print(f"테스트 중: {model_name}...", end=" ")
        llm = ChatGoogleGenerativeAI(model=model_name, temperature=0, api_key=api_key)
        response = llm.invoke("안녕")
        print(f"✅ 성공! (응답: {response.content[:50]}...)")
        print(f"\n🎉 사용 가능한 모델: {model_name}\n")
        break
    except Exception as e:
        error_msg = str(e)
        if "404" in error_msg or "NOT_FOUND" in error_msg:
            print("❌ 모델을 찾을 수 없음")
        elif "401" in error_msg or "403" in error_msg or "API key" in error_msg.lower():
            print(f"❌ 인증 오류: {error_msg[:100]}")
            print("\n⚠️  API 키가 유효하지 않을 수 있습니다.")
            break
        else:
            print(f"❌ 오류: {error_msg[:100]}")

print("\n" + "="*80)
print("테스트 완료")



