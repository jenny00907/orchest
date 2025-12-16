"""외부 API 툴 구현 모듈"""
from typing import Dict, Any


class CalendarTool:
    """캘린더 API 툴 시뮬레이션"""
    
    def __init__(self):
        self.call_count = 0
        self.simulate_auth_error = True  # 첫 번째 호출 시 권한 에러 시뮬레이션
    
    def check_availability(self, access_token: str, date: str, time: str) -> Dict[str, Any]:
        """
        특정 날짜와 시간에 캘린더가 비어있는지 확인
        
        Args:
            access_token: 사용자 Access Token
            date: 확인할 날짜 (예: "2024-01-15")
            time: 확인할 시간 (예: "15:00")
        
        Returns:
            Dict: 캘린더 상태 정보
        """
        self.call_count += 1
        
        # 첫 번째 호출 시 권한 에러 시뮬레이션
        if self.simulate_auth_error and self.call_count == 1:
            raise PermissionError("권한 에러: Access Token이 만료되었거나 유효하지 않습니다.")
        
        # 권한 에러 시뮬레이션 비활성화 (재시도 시 성공하도록)
        if self.call_count > 1:
            self.simulate_auth_error = False
        
        # 정상 응답 시뮬레이션
        return {
            "status": "success",
            "date": date,
            "time": time,
            "available": True,
            "message": f"{date} {time}에 캘린더가 비어있습니다."
        }


class WeatherTool:
    """날씨 API 툴 시뮬레이션"""
    
    def get_weather(self, access_token: str, location: str) -> Dict[str, Any]:
        """
        특정 지역의 날씨 정보 조회
        
        Args:
            access_token: 사용자 Access Token
            location: 지역명 (예: "뉴욕", "New York")
        
        Returns:
            Dict: 날씨 정보
        """
        # 날씨 데이터 시뮬레이션
        weather_data = {
            "뉴욕": {"temp": "15°C", "condition": "맑음", "humidity": "65%"},
            "서울": {"temp": "10°C", "condition": "흐림", "humidity": "70%"},
            "런던": {"temp": "8°C", "condition": "비", "humidity": "85%"}
        }
        
        # 기본값 설정
        default_weather = {"temp": "12°C", "condition": "맑음", "humidity": "60%"}
        
        location_key = location.lower()
        for key, value in weather_data.items():
            if key.lower() in location_key or location_key in key.lower():
                return {
                    "status": "success",
                    "location": location,
                    "temperature": value["temp"],
                    "condition": value["condition"],
                    "humidity": value["humidity"],
                    "message": f"{location}의 날씨: {value['temp']}, {value['condition']}, 습도 {value['humidity']}"
                }
        
        return {
            "status": "success",
            "location": location,
            "temperature": default_weather["temp"],
            "condition": default_weather["condition"],
            "humidity": default_weather["humidity"],
            "message": f"{location}의 날씨: {default_weather['temp']}, {default_weather['condition']}, 습도 {default_weather['humidity']}"
        }


# 전역 툴 인스턴스
calendar_tool = CalendarTool()
weather_tool = WeatherTool()

