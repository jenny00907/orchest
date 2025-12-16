"""LangGraph 노드 구현 모듈"""
from typing import Literal
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from state import AgentState
from tools import calendar_tool, weather_tool
from datetime import datetime, timedelta


def get_llm():
    """LLM 인스턴스를 지연 초기화하여 반환"""
    # 시뮬레이션 모드 확인
    if os.getenv("SIMULATION_MODE", "false").lower() == "true":
        return None  # 시뮬레이션 모드에서는 None 반환
    
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None  # API 키가 없으면 시뮬레이션 모드로 동작
    
    # 환경 변수에서 모델 이름을 가져오거나 기본값 사용
    # 사용 가능한 모델: gemini-flash-lite-latest (가장 저렴), gemini-2.0-flash-lite, gemini-2.5-flash 등
    # python list_models.py로 사용 가능한 모델 목록 확인 가능
    # lite 버전이 가장 저렴하므로 기본값으로 설정
    model_name = os.getenv("GEMINI_MODEL", "gemini-flash-lite-latest")
    
    try:
        return ChatGoogleGenerativeAI(model=model_name, temperature=0, api_key=api_key)
    except Exception:
        return None  # 초기화 실패 시 시뮬레이션 모드로 동작


def planner_node(state: AgentState) -> AgentState:
    """
    사용자 요청을 기반으로 단계별 실행 계획을 수립하는 노드
    
    Args:
        state: 현재 에이전트 상태
    
    Returns:
        업데이트된 상태 (plan 필드 포함)
    """
    user_request = state["messages"][-1] if state["messages"] else ""
    
    llm = get_llm()
    
    # 시뮬레이션 모드: LLM 없이 규칙 기반 계획 생성
    if llm is None:
        plan_lines = []
        if "캘린더" in user_request or "calendar" in user_request.lower():
            plan_lines.append("1. 사용자 캘린더 확인")
        if "날씨" in user_request or "weather" in user_request.lower():
            plan_lines.append("2. 날씨 정보 조회")
        if not plan_lines:
            plan_lines = [
                "1. 사용자 캘린더 확인",
                "2. 날씨 정보 조회"
            ]
    else:
        # 실제 LLM 사용
        try:
            prompt = ChatPromptTemplate.from_messages([
                ("system", """당신은 작업 계획을 세우는 전문가입니다. 
사용자의 요청을 분석하여 단계별 실행 계획을 수립하세요.
각 단계는 명확하고 실행 가능해야 합니다.
계획은 리스트 형태로 제공하세요."""),
                ("human", "사용자 요청: {request}\n\n단계별 실행 계획을 세워주세요. 각 단계를 번호와 함께 명확하게 작성하세요.")
            ])
            
            chain = prompt | llm
            response = chain.invoke({"request": user_request})
            
            # LLM 응답에서 계획 추출 (간단한 파싱)
            plan_text = response.content
            plan_lines = [line.strip() for line in plan_text.split("\n") if line.strip() and (line.strip().startswith(("1.", "2.", "3.", "4.", "5.", "-", "*")) or any(keyword in line.lower() for keyword in ["캘린더", "날씨", "확인", "조회"]))]
        except Exception as e:
            # LLM 호출 실패 시 시뮬레이션 모드로 전환
            plan_lines = []
            if "캘린더" in user_request or "calendar" in user_request.lower():
                plan_lines.append("1. 사용자 캘린더 확인")
            if "날씨" in user_request or "weather" in user_request.lower():
                plan_lines.append("2. 날씨 정보 조회")
            if not plan_lines:
                plan_lines = [
                    "1. 사용자 캘린더 확인",
                    "2. 날씨 정보 조회"
                ]
            state["messages"].append(f"LLM 호출 실패, 시뮬레이션 모드로 전환: {str(e)[:100]}")
    
    # 계획이 비어있으면 기본 계획 생성
    if not plan_lines:
        plan_lines = [
            "1. 사용자 캘린더 확인",
            "2. 날씨 정보 조회"
        ]
    
    state["plan"] = plan_lines
    state["current_step"] = 0
    state["messages"].append(f"계획 수립 완료: {len(plan_lines)}단계")
    
    return state


def executor_node(state: AgentState) -> AgentState:
    """
    계획의 다음 단계를 실행하는 노드
    실제 외부 API (Tool) 호출을 시뮬레이션
    
    Args:
        state: 현재 에이전트 상태
    
    Returns:
        업데이트된 상태 (tool_output 또는 error_message 포함)
    """
    if not state["plan"] or state["current_step"] is None:
        state["error_message"] = "실행할 계획이 없습니다."
        return state
    
    current_step = state["current_step"]
    plan = state["plan"]
    
    if current_step >= len(plan):
        state["tool_output"] = "모든 계획이 완료되었습니다."
        return state
    
    step_description = plan[current_step]
    access_token = state["user_access_token"]
    
    state["error_message"] = None
    state["tool_output"] = None
    
    try:
        # 계획 단계에 따라 적절한 툴 호출
        if "캘린더" in step_description or "calendar" in step_description.lower():
            # 내일 오후 3시 추출 (간단한 시뮬레이션)
            tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
            result = calendar_tool.check_availability(access_token, tomorrow, "15:00")
            state["tool_output"] = result.get("message", str(result))
            state["messages"].append(f"캘린더 확인 완료: {state['tool_output']}")
        
        elif "날씨" in step_description or "weather" in step_description.lower():
            # 요청에서 지역 추출 (간단한 시뮬레이션)
            location = "뉴욕"  # 기본값
            if "뉴욕" in state["messages"][0] or "new york" in state["messages"][0].lower():
                location = "뉴욕"
            elif "서울" in state["messages"][0]:
                location = "서울"
            elif "런던" in state["messages"][0] or "london" in state["messages"][0].lower():
                location = "런던"
            
            result = weather_tool.get_weather(access_token, location)
            state["tool_output"] = result.get("message", str(result))
            state["messages"].append(f"날씨 조회 완료: {state['tool_output']}")
        
        else:
            state["tool_output"] = f"단계 '{step_description}' 실행 완료 (시뮬레이션)"
            state["messages"].append(state["tool_output"])
        
        # 다음 단계로 이동
        state["current_step"] = current_step + 1
        
    except Exception as e:
        state["error_message"] = str(e)
        state["tool_output"] = None
        state["messages"].append(f"에러 발생: {state['error_message']}")
    
    return state


def validator_node(state: AgentState) -> Literal["complete", "incomplete", "error"]:
    """
    tool_output과 원래 요청을 비교하여 작업 상태를 판단하는 노드
    
    Args:
        state: 현재 에이전트 상태
    
    Returns:
        "complete", "incomplete", 또는 "error"
    """
    # 에러가 발생한 경우
    if state.get("error_message"):
        return "error"
    
    # 재시도 횟수 확인 (무한 루프 방지)
    retry_count = state.get("retry_count", 0)
    if retry_count >= 5:  # 최대 5회 재시도
        # 강제로 완료 처리하여 루프 종료
        return "complete"
    
    # 모든 계획이 완료되었는지 확인
    if state.get("plan") and state.get("current_step") is not None:
        plan = state["plan"]
        current_step = state["current_step"]
        
        # 모든 단계가 완료되었는지 확인
        if current_step >= len(plan):
            # 최종 결과 확인
            user_request = state["messages"][0] if state["messages"] else ""
            all_messages_text = " ".join(state["messages"]).lower()
            
            # 요청에 필요한 정보가 모두 수집되었는지 확인
            needs_calendar = "캘린더" in user_request or "calendar" in user_request.lower()
            needs_weather = "날씨" in user_request or "weather" in user_request.lower()
            
            has_calendar_info = "캘린더" in all_messages_text or "calendar" in all_messages_text
            has_weather_info = "날씨" in all_messages_text or "weather" in all_messages_text
            
            # 필요한 정보가 모두 수집되었으면 완료
            if needs_calendar and not has_calendar_info:
                return "incomplete"
            if needs_weather and not has_weather_info:
                return "incomplete"
            
            # tool_output이 있으면 완료로 간주
            if state.get("tool_output"):
                return "complete"
    
    # 아직 실행할 계획이 남아있는 경우
    if state.get("plan") and state.get("current_step") is not None:
        if state["current_step"] < len(state["plan"]):
            return "incomplete"
    
    # tool_output이 있고 계획이 없거나 완료된 경우
    if state.get("tool_output") and (not state.get("plan") or state.get("current_step", 0) >= len(state.get("plan", []))):
        return "complete"
    
    # 그 외의 경우는 incomplete
    return "incomplete"


def replan_node(state: AgentState) -> AgentState:
    """
    validator_node가 'incomplete' 또는 'error'를 반환했을 때
    새로운 수정 계획을 생성하는 노드
    
    Args:
        state: 현재 에이전트 상태
    
    Returns:
        업데이트된 상태 (수정된 plan 포함)
    """
    user_request = state["messages"][0] if state["messages"] else ""
    error_msg = state.get("error_message", "")
    current_plan = state.get("plan", [])
    current_step = state.get("current_step", 0)
    
    llm = get_llm()
    
    # 시뮬레이션 모드: LLM 없이 규칙 기반 계획 수정
    if llm is None:
        error_msg_str = str(error_msg) if error_msg else ""
        if error_msg and ("권한" in error_msg_str or "token" in error_msg_str.lower() or "auth" in error_msg_str.lower()):
            plan_lines = [
                "1. Access Token 재확인 및 갱신",
                "2. 캘린더 재확인",
                "3. 날씨 정보 조회"
            ]
        else:
            plan_lines = current_plan.copy() if current_plan else ["1. 작업 재시도"]
    else:
        # 실제 LLM 사용
        try:
            prompt = ChatPromptTemplate.from_messages([
                ("system", """당신은 작업 계획을 수정하는 전문가입니다.
에러가 발생하거나 정보가 부족한 경우, 기존 계획을 수정하여 재시도 계획을 세우세요.
특히 권한 에러의 경우, 토큰 갱신이나 재인증 단계를 추가하세요."""),
                ("human", """원래 요청: {request}
현재 계획: {plan}
현재 단계: {step}
에러 메시지: {error}

수정된 실행 계획을 세워주세요. 각 단계를 번호와 함께 명확하게 작성하세요.""")
            ])
            
            chain = prompt | llm
            response = chain.invoke({
                "request": user_request,
                "plan": "\n".join(current_plan) if current_plan else "없음",
                "step": current_step,
                "error": error_msg if error_msg else "정보 부족"
            })
            
            # LLM 응답에서 수정된 계획 추출
            plan_text = response.content
            plan_lines = [line.strip() for line in plan_text.split("\n") if line.strip() and (line.strip().startswith(("1.", "2.", "3.", "4.", "5.", "-", "*")) or any(keyword in line.lower() for keyword in ["캘린더", "날씨", "확인", "조회", "재시도", "토큰"]))]
        except Exception as e:
            # LLM 호출 실패 시 시뮬레이션 모드로 전환
            error_msg_str = str(error_msg) if error_msg else ""
            if error_msg and ("권한" in error_msg_str or "token" in error_msg_str.lower() or "auth" in error_msg_str.lower()):
                plan_lines = [
                    "1. Access Token 재확인 및 갱신",
                    "2. 캘린더 재확인",
                    "3. 날씨 정보 조회"
                ]
            else:
                plan_lines = current_plan.copy() if current_plan else ["1. 작업 재시도"]
            state["messages"].append(f"LLM 호출 실패, 시뮬레이션 모드로 전환: {str(e)[:100]}")
    
    # 계획이 비어있으면 기본 수정 계획 생성
    if not plan_lines:
        error_msg_str = str(error_msg) if error_msg else ""
        if error_msg and ("권한" in error_msg_str or "token" in error_msg_str.lower() or "auth" in error_msg_str.lower()):
            plan_lines = [
                "1. Access Token 재확인 및 갱신",
                "2. 캘린더 재확인",
                "3. 날씨 정보 조회"
            ]
        else:
            plan_lines = current_plan.copy() if current_plan else ["1. 작업 재시도"]
    
    state["plan"] = plan_lines
    state["current_step"] = 0
    state["error_message"] = None  # 재시도를 위해 에러 메시지 초기화
    # 재시도 횟수 증가
    state["retry_count"] = state.get("retry_count", 0) + 1
    state["messages"].append(f"계획 수정 완료: {len(plan_lines)}단계 (재시도 {state['retry_count']}회)")
    
    return state


def final_answer_node(state: AgentState) -> AgentState:
    """
    모든 계획이 완료되면 최종 결과를 종합하여 사용자에게 전달할 응답을 생성
    
    Args:
        state: 현재 에이전트 상태
    
    Returns:
        최종 응답이 포함된 상태
    """
    user_request = state["messages"][0] if state["messages"] else ""
    all_messages = "\n".join(state["messages"][1:])  # 첫 번째 메시지(사용자 요청) 제외
    
    llm = get_llm()
    
    # 시뮬레이션 모드: LLM 없이 규칙 기반 최종 답변 생성
    if llm is None:
        # 수집된 정보에서 핵심 내용 추출
        calendar_info = ""
        weather_info = ""
        
        for msg in state["messages"]:
            if "캘린더" in msg or "calendar" in msg.lower():
                calendar_info = msg
            if "날씨" in msg or "weather" in msg.lower():
                weather_info = msg
        
        final_answer = f"요청하신 작업을 완료했습니다.\n\n"
        if calendar_info:
            final_answer += f"캘린더 정보: {calendar_info}\n\n"
        if weather_info:
            final_answer += f"날씨 정보: {weather_info}\n\n"
        if not calendar_info and not weather_info:
            final_answer += "수집된 정보를 종합하여 답변드립니다."
    else:
        # 실제 LLM 사용
        try:
            prompt = ChatPromptTemplate.from_messages([
                ("system", """당신은 사용자에게 친절하고 명확하게 답변을 제공하는 비서입니다.
수집된 모든 정보를 종합하여 사용자의 원래 요청에 대한 완전한 답변을 작성하세요."""),
                ("human", """사용자 요청: {request}

수집된 정보:
{info}

위 정보를 바탕으로 사용자에게 친절하고 명확한 최종 답변을 작성해주세요.""")
            ])
            
            chain = prompt | llm
            response = chain.invoke({
                "request": user_request,
                "info": all_messages
            })
            
            final_answer = response.content
        except Exception as e:
            # LLM 호출 실패 시 시뮬레이션 모드로 전환
            calendar_info = ""
            weather_info = ""
            
            for msg in state["messages"]:
                if "캘린더" in msg or "calendar" in msg.lower():
                    calendar_info = msg
                if "날씨" in msg or "weather" in msg.lower():
                    weather_info = msg
            
            final_answer = f"요청하신 작업을 완료했습니다.\n\n"
            if calendar_info:
                final_answer += f"캘린더 정보: {calendar_info}\n\n"
            if weather_info:
                final_answer += f"날씨 정보: {weather_info}\n\n"
            if not calendar_info and not weather_info:
                final_answer += "수집된 정보를 종합하여 답변드립니다."
            state["messages"].append(f"LLM 호출 실패, 시뮬레이션 모드로 전환: {str(e)[:100]}")
    
    state["messages"].append(f"최종 답변: {final_answer}")
    state["tool_output"] = final_answer
    
    return state

