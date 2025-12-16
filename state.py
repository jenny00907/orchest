"""AgentState 정의 모듈"""
from typing import List, Optional, TypedDict


class AgentState(TypedDict):
    """LangGraph 에이전트의 상태를 관리하는 TypedDict"""
    
    messages: List[str]
    """사용자 요청 및 LLM 응답을 누적하는 대화 기록"""
    
    plan: Optional[List[str]]
    """LLM이 세운 단계별 실행 계획"""
    
    tool_output: Optional[str]
    """가장 최근에 호출된 툴의 결과"""
    
    user_access_token: str
    """사용자별로 DB에서 로드된 외부 서비스의 Access Token"""
    
    error_message: Optional[str]
    """툴 호출 실패 시 에러 메시지"""
    
    current_step: Optional[int]
    """현재 실행 중인 계획의 단계 인덱스"""
    
    retry_count: Optional[int]
    """재시도 횟수 (무한 루프 방지)"""

