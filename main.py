"""LangGraph 기반 API 조합 호출 비서 에이전트 메인 실행 파일"""
import os
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END
from state import AgentState
from nodes import (
    planner_node,
    executor_node,
    validator_node,
    replan_node,
    final_answer_node
)

# 환경 변수 로드
load_dotenv()


def create_agent_graph() -> StateGraph:
    """
    LangGraph 워크플로우를 구성하고 컴파일된 그래프를 반환
    
    Returns:
        컴파일된 StateGraph
    """
    # StateGraph 생성
    workflow = StateGraph(AgentState)
    
    # 노드 추가
    workflow.add_node("planner", planner_node)
    workflow.add_node("executor", executor_node)
    workflow.add_node("replan", replan_node)
    workflow.add_node("final_answer", final_answer_node)
    
    # Entry Point 설정
    workflow.set_entry_point("planner")
    
    # Normal Edge 추가
    workflow.add_edge("planner", "executor")
    workflow.add_edge("replan", "executor")  # 루프 재시작
    
    # Conditional Edge 추가 (executor 후 validator_node로 검증하여 분기)
    workflow.add_conditional_edges(
        "executor",
        validator_node,  # 조건 함수 (validator_node는 문자열만 반환)
        {
            "complete": "final_answer",
            "incomplete": "replan",
            "error": "replan"
        }
    )
    
    # Final Answer 노드에서 종료
    workflow.add_edge("final_answer", END)
    
    # 그래프 컴파일
    app = workflow.compile()
    
    return app


def main():
    """메인 실행 함수"""
    # Google API Key 확인
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("경고: GOOGLE_API_KEY 환경 변수가 설정되지 않았습니다.")
        print("실제 LLM 호출은 실패할 수 있지만, 시뮬레이션 모드로 실행됩니다.")
    
    # 에이전트 그래프 생성
    app = create_agent_graph()
    
    # 테스트 시나리오: 권한 에러 발생 후 재시도
    initial_state: AgentState = {
        "messages": ["내 캘린더를 확인하고, 내일 오후 3시에 비어있다면 뉴욕 날씨를 알려줘."],
        "plan": None,
        "tool_output": None,
        "user_access_token": "user_token_12345",  # 시뮬레이션용 토큰
        "error_message": None,
        "current_step": None,
        "retry_count": 0
    }
    
    print("=" * 80)
    print("LangGraph 기반 API 조합 호출 비서 에이전트 실행")
    print("=" * 80)
    print(f"\n사용자 요청: {initial_state['messages'][0]}\n")
    print("-" * 80)
    
    # 그래프 실행 (재귀 제한 증가)
    try:
        config = {"recursion_limit": 50}  # 기본값 25에서 50으로 증가
        final_state = app.invoke(initial_state, config)
        
        print("\n" + "=" * 80)
        print("최종 결과")
        print("=" * 80)
        print(f"\n최종 답변:\n{final_state.get('tool_output', 'N/A')}\n")
        print("-" * 80)
        print("\n전체 메시지 기록:")
        for i, msg in enumerate(final_state.get("messages", []), 1):
            print(f"{i}. {msg}")
        
    except Exception as e:
        print(f"\n에러 발생: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

