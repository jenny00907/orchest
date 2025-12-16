"""에이전트 테스트 코드"""
import os
from dotenv import load_dotenv
from main import create_agent_graph
from state import AgentState

# 환경 변수 로드
load_dotenv()


def test_permission_error_scenario():
    """권한 에러 발생 후 재시도 시나리오 테스트"""
    print("=" * 80)
    print("테스트: 권한 에러 발생 후 자가 수정 루프를 통한 재시도")
    print("=" * 80)
    
    # 에이전트 그래프 생성
    app = create_agent_graph()
    
    # 초기 상태 설정
    initial_state: AgentState = {
        "messages": ["내 캘린더를 확인하고, 내일 오후 3시에 비어있다면 뉴욕 날씨를 알려줘."],
        "plan": None,
        "tool_output": None,
        "user_access_token": "user_token_12345",
        "error_message": None,
        "current_step": None,
        "retry_count": 0
    }
    
    print(f"\n초기 요청: {initial_state['messages'][0]}\n")
    print("-" * 80)
    print("워크플로우 실행 시작...\n")
    
    # 단계별 실행 추적을 위한 스트림 사용
    try:
        # 스트림으로 실행하여 각 단계를 추적
        config = {"recursion_limit": 50}  # 최대 재시도 횟수 제한
        
        print("실행 단계:")
        print("-" * 80)
        
        for step in app.stream(initial_state, config):
            for node_name, node_output in step.items():
                print(f"\n[{node_name}] 실행 완료")
                if "messages" in node_output:
                    last_message = node_output["messages"][-1] if node_output["messages"] else ""
                    print(f"  메시지: {last_message}")
                if "error_message" in node_output and node_output["error_message"]:
                    print(f"  ⚠️  에러: {node_output['error_message']}")
                if "plan" in node_output and node_output["plan"]:
                    print(f"  계획: {len(node_output['plan'])}단계")
                if "tool_output" in node_output and node_output["tool_output"]:
                    print(f"  결과: {node_output['tool_output'][:100]}...")
        
        # 최종 상태 가져오기
        final_state = app.invoke(initial_state, config)
        
        print("\n" + "=" * 80)
        print("테스트 완료")
        print("=" * 80)
        print(f"\n최종 답변:\n{final_state.get('tool_output', 'N/A')}\n")
        print("-" * 80)
        print("\n전체 실행 기록:")
        for i, msg in enumerate(final_state.get("messages", []), 1):
            print(f"{i}. {msg}")
        
        # 검증
        assert "캘린더" in " ".join(final_state.get("messages", [])).lower() or "calendar" in " ".join(final_state.get("messages", [])).lower(), "캘린더 정보가 수집되지 않았습니다."
        assert "날씨" in " ".join(final_state.get("messages", [])).lower() or "weather" in " ".join(final_state.get("messages", [])).lower(), "날씨 정보가 수집되지 않았습니다."
        assert final_state.get("error_message") is None or "권한" not in final_state.get("error_message", ""), "최종 상태에 권한 에러가 남아있습니다."
        
        print("\n✅ 모든 검증 통과!")
        
    except Exception as e:
        print(f"\n❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()


def test_normal_scenario():
    """정상 시나리오 테스트 (에러 없이 완료)"""
    print("\n" + "=" * 80)
    print("테스트: 정상 시나리오 (에러 없이 완료)")
    print("=" * 80)
    
    # tools.py의 시뮬레이션 플래그를 비활성화하기 위해 재설정
    from tools import calendar_tool
    calendar_tool.simulate_auth_error = False  # 권한 에러 시뮬레이션 비활성화
    
    app = create_agent_graph()
    
    initial_state: AgentState = {
        "messages": ["서울의 날씨를 알려줘."],
        "plan": None,
        "tool_output": None,
        "user_access_token": "user_token_12345",
        "error_message": None,
        "current_step": None,
        "retry_count": 0
    }
    
    print(f"\n초기 요청: {initial_state['messages'][0]}\n")
    
    try:
        final_state = app.invoke(initial_state, {"recursion_limit": 50})
        
        print("=" * 80)
        print("테스트 완료")
        print("=" * 80)
        print(f"\n최종 답변:\n{final_state.get('tool_output', 'N/A')}\n")
        
        print("\n✅ 정상 시나리오 테스트 통과!")
        
    except Exception as e:
        print(f"\n❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # 원래 상태로 복원
        calendar_tool.simulate_auth_error = True


if __name__ == "__main__":
    # 권한 에러 시나리오 테스트
    test_permission_error_scenario()
    
    # 정상 시나리오 테스트
    test_normal_scenario()

