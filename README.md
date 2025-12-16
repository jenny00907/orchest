# LangGraph 기반 API 조합 호출 비서 에이전트

LangChain과 LangGraph를 활용하여 개인화된 Access Token을 사용하여 여러 외부 API를 순차적으로 호출하고, 실패 시 자동으로 계획을 수정하여 재시도하는 에이전트 시스템입니다.

## 기술 스택

- Python 3.8+
- LangChain
- LangGraph
- Pydantic
- Google Gemini 1.5 Pro

## 설치

```bash
pip install -r requirements.txt
```

## 환경 변수 설정

`.env` 파일을 생성하고 다음을 추가하세요:

```
GOOGLE_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-flash-lite-latest  # 선택사항: 기본값은 gemini-flash-lite-latest (가장 저렴)
SIMULATION_MODE=false  # 선택사항: true로 설정하면 LLM 없이 시뮬레이션 모드로 실행
```

**사용 가능한 모델 확인**: `python list_models.py`를 실행하여 사용 가능한 모든 모델 목록을 확인할 수 있습니다.

**권장 모델** (가격 순):
- `gemini-flash-lite-latest` (기본값, 가장 저렴)
- `gemini-2.0-flash-lite` (저렴)
- `gemini-2.5-flash` (중간 가격, 빠르고 효율적)
- `gemini-2.5-pro` (고가격, 더 강력한 성능)

**시뮬레이션 모드**: 
- API 할당량이 초과되었거나 LLM 호출 없이 테스트하고 싶을 때 `SIMULATION_MODE=true`로 설정
- 시뮬레이션 모드에서는 규칙 기반으로 계획을 생성하고 답변을 생성합니다
- LLM 호출이 실패하면 자동으로 시뮬레이션 모드로 전환됩니다

## 실행

```bash
python main.py
```

## 프로젝트 구조

- `main.py`: 메인 실행 파일 및 LangGraph 워크플로우 정의
- `state.py`: AgentState 정의
- `tools.py`: 외부 API 툴 구현 (calendar_tool, weather_tool)
- `nodes.py`: LangGraph 노드 구현

