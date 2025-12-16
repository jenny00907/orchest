"""Google Generative AI SDK를 사용하여 사용 가능한 모델 목록 확인"""
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")

if not api_key:
    print("❌ GOOGLE_API_KEY 또는 GEMINI_API_KEY 환경 변수가 설정되지 않았습니다.")
    exit(1)

try:
    import google.generativeai as genai
    
    genai.configure(api_key=api_key)
    
    print("사용 가능한 모델 목록 조회 중...\n")
    
    # 사용 가능한 모델 목록 가져오기
    models = genai.list_models()
    
    print("="*80)
    print("사용 가능한 모델 목록:")
    print("="*80)
    
    available_models = []
    for model in models:
        # generateContent를 지원하는 모델만 필터링
        if 'generateContent' in model.supported_generation_methods:
            model_name = model.name
            # models/ 접두사 제거
            if model_name.startswith('models/'):
                model_name = model_name.replace('models/', '')
            available_models.append(model_name)
            print(f"✅ {model_name}")
            print(f"   전체 이름: {model.name}")
            print(f"   지원 메서드: {', '.join(model.supported_generation_methods)}")
            print()
    
    if available_models:
        print("="*80)
        print(f"총 {len(available_models)}개의 사용 가능한 모델을 찾았습니다.")
        print(f"\n권장 모델: {available_models[0]}")
        print("\n.env 파일에 다음을 추가하세요:")
        print(f"GEMINI_MODEL={available_models[0]}")
    else:
        print("❌ 사용 가능한 모델을 찾을 수 없습니다.")
        
except ImportError:
    print("❌ google-generativeai 패키지가 설치되지 않았습니다.")
    print("다음 명령으로 설치하세요: pip install google-generativeai")
except Exception as e:
    print(f"❌ 오류 발생: {e}")
    import traceback
    traceback.print_exc()



