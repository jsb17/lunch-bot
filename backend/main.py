from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import os
from dotenv import load_dotenv
import json
import random
import logging
from datetime import datetime
import re

load_dotenv()

# 로깅 설정 - 터미널 출력 강제
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()  # 터미널 출력 강제
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(title="음식점 추천 챗봇 API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class UserPreferences(BaseModel):
    lat: float
    lng: float
    mood: str
    people_count: int
    avoid_food: str = ""
    distance: str = ""
    budget: str = ""
    atmosphere: str = ""
    spice_level: str = ""

class LocationRequest(BaseModel):
    lat: float
    lng: float

class ChatMessage(BaseModel):
    message: str
    preferences: UserPreferences = None

@app.post("/api/chat")
async def chat(data: ChatMessage):
    logger.info(f"[{datetime.now()}] 채팅 요청 받음: {data.message}")
    
    if not data.preferences:
        logger.info("초기 인사 메시지 전송")
        return {"response": "안녕하세요! 맛있는 음식점을 추천해드릴게요. 먼저 현재 위치를 알려주세요."}
    
    try:
        logger.info(f"사용자 취향: 기분={data.preferences.mood}, 인원={data.preferences.people_count}, 예산={data.preferences.budget}, 분위기={data.preferences.atmosphere}, 매운정도={data.preferences.spice_level}, 피할음식={data.preferences.avoid_food}, 거리={data.preferences.distance}")
        logger.info(f"위치: 위도={data.preferences.lat}, 경도={data.preferences.lng}")
        
        # Google Places API로 주변 음식점 검색
        radius = parse_distance_to_radius(data.preferences.distance)
        restaurants = get_nearby_restaurants(data.preferences.lat, data.preferences.lng, radius)
        logger.info(f"검색된 음식점 수: {len(restaurants)}")
        
        # 구조화된 음식점 데이터 생성 및 LLM 선택
        restaurant_data, selected_restaurant = generate_restaurant_data(restaurants, data.preferences)
        
        logger.info("음식점 추천 완료")
        
        response_text = "추천 음식점입니다! 아래에서 마음에 드는 곳을 선택해보세요."
        if selected_restaurant:
            reason = selected_restaurant.get('selection_reason', '')
            response_text += f"\n\n🎆 AI 추천: {selected_restaurant['name']}을(를) 추천드려요!\n📝 추천 이유: {reason}"
        
        return {
            "response": response_text,
            "restaurants": restaurant_data,
            "ai_recommendation": selected_restaurant
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/final-choice")
async def final_choice(data: ChatMessage):
    logger.info(f"최종 선택 요청: {data.message}")
    choices = ["첫 번째", "두 번째", "세 번째"]
    choice = random.choice(choices)
    logger.info(f"최종 추천: {choice} 음식점")
    return {"response": f"{choice} 음식점을 추천드려요! 맛있게 드세요 😊"}

def parse_distance_to_radius(distance_str: str) -> int:
    """거리 문자열을 미터 단위 radius로 변환"""
    if not distance_str:
        return 1000  # 기본값
    
    distance_lower = distance_str.lower()
    
    if "5분" in distance_lower and "도보" in distance_lower:
        return 400  # 도보 5분 = 약 400m
    elif "10분" in distance_lower and "도보" in distance_lower:
        return 800  # 도보 10분 = 약 800m
    elif "10분" in distance_lower and "차" in distance_lower:
        return 3000  # 차로 10분 = 약 3km
    elif "상관없" in distance_lower:
        return 5000  # 5km
    else:
        return 1000  # 기본값

def get_nearby_restaurants(lat: float, lng: float, radius: int = 1000):
    api_key = os.getenv("GOOGLE_PLACES_API_KEY")
    if not api_key:
        logger.info("Google Places API 키가 없어 더미 데이터 사용")
        # API 키가 없을 때 더미 데이터 반환
        return [
            {"name": "맛있는 한식당", "rating": 4.5, "vicinity": "서울시 강남구", "place_id": "ChIJdummy1"},
            {"name": "이탈리안 레스토랑", "rating": 4.3, "vicinity": "서울시 강남구", "place_id": "ChIJdummy2"},
            {"name": "일본 라멘집", "rating": 4.7, "vicinity": "서울시 강남구", "place_id": "ChIJdummy3"},
            {"name": "중국집", "rating": 4.2, "vicinity": "서울시 강남구", "place_id": "ChIJdummy4"},
            {"name": "카페 레스토랑", "rating": 4.4, "vicinity": "서울시 강남구", "place_id": "ChIJdummy5"}
        ]
    
    url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
    params = {
        "location": f"{lat},{lng}",
        "radius": radius,
        "type": "restaurant",
        "key": api_key
    }
    
    print(f"\n=== Google Places API 호출 ===")
    print(f"URL: {url}")
    print(f"파라미터: {params}")
    
    response = requests.get(url, params=params)
    data = response.json()
    
    print(f"\n=== API 응답 상태 ===")
    print(f"Status Code: {response.status_code}")
    print(f"응답 키들: {list(data.keys())}")
    
    if "error_message" in data:
        print(f"❌ API 오류: {data['error_message']}")
    
    results = data.get("results", [])
    print(f"\n=== {radius}m 내 음식점 정보 ({len(results)}개) ===")
    print('❤', results)
    
    for i, restaurant in enumerate(results[:20], 1):
        print(f"\n{i}. {restaurant.get('name', '이름 없음')}")
        print(f"   평점: {restaurant.get('rating', 'N/A')}/5")
        print(f"   주소: {restaurant.get('vicinity', 'N/A')}")
        print(f"   영업상태: {restaurant.get('business_status', 'N/A')}")
        print(f"   가격대: {restaurant.get('price_level', 'N/A')}")
        if 'types' in restaurant:
            print(f"   카테고리: {', '.join(restaurant['types'][:3])}")
    
    return results[:20]

def translate_restaurant_name_with_llm(name):
    """음식점 이름을 LLM으로 자연스럽게 한국어로 번역"""
    if not name or is_korean(name):
        return name
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return translate_to_korean(name)  # LLM 없으면 Google Translate 사용
    
    try:
        prompt = f"""
음식점 이름 "영어: {name}"을 한국어로 자연스럽게 번역해주세요.

번역 규칙:
1. 브랜드명이나 고유명사는 그대로 유지
2. 음식 종류는 한국어로 번역 (Restaurant -> 레스토랑, Cafe -> 카페)
3. 일반적인 단어는 한국어로 번역
4. 자연스럽고 읽기 쉬운 한국어로 번역

예시:
- "McDonald's" -> "맥도날드"
- "Starbucks Coffee" -> "스타벅스 카페"
- "Pizza Hut" -> "피자헇"
- "Korean BBQ Restaurant" -> "한국 바베큐 레스토랑"

한국어 번역만 답하세요:
"""
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": "gpt-4o-mini",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 50,
            "temperature": 0.1
        }
        
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers=headers,
            json=data
        )
        
        if response.status_code == 200:
            result = response.json()
            translated = result["choices"][0]["message"]["content"].strip()
            print(f"LLM 번역: {name} -> {translated}")
            return translated
            
    except Exception as e:
        logger.error(f"LLM 번역 오류: {e}")
    
    # LLM 실패 시 Google Translate 사용
    return translate_to_korean(name)

def translate_to_korean(text):
    """텍스트를 한국어로 번역"""
    if not text or is_korean(text):
        return text
    
    try:
        # Google Translate API 사용
        api_key = os.getenv("GOOGLE_TRANSLATE_API_KEY")
        if not api_key:
            return text  # API 키가 없으면 원본 반환
        
        url = "https://translation.googleapis.com/language/translate/v2"
        params = {
            "key": api_key,
            "q": text,
            "target": "ko",
            "source": "en"
        }
        
        response = requests.post(url, data=params)
        if response.status_code == 200:
            result = response.json()
            translated = result["data"]["translations"][0]["translatedText"]
            print(f"번역: {text} -> {translated}")
            return translated
    except Exception as e:
        logger.error(f"번역 오류: {e}")
    
    return text

def is_korean(text):
    """텍스트가 한국어인지 확인"""
    korean_pattern = re.compile(r'[가-힣]')
    return bool(korean_pattern.search(text))

def select_best_restaurant_with_llm(restaurant_list, preferences):
    """LLM을 사용하여 사용자 취향에 맞는 최적의 음식점 선택"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        # API 키가 없으면 첫 번째 음식점 반환
        selected = restaurant_list[0] if restaurant_list else None
        return selected, "기본 추천입니다." if selected else None
    
    try:
        # 음식점 정보를 텍스트로 변환
        restaurants_text = "\n".join([
            f"{i+1}. {r['name']} (평점: {r['rating']}/5, 위치: {r['vicinity']})"
            for i, r in enumerate(restaurant_list)
        ])
        
        # 사용자 요구사항 분석
        user_wants_spicy = any(keyword in preferences.food_preference.lower() for keyword in ["매운", "매콤", "spicy", "고추", "매운맛"])
        user_wants_sweet = any(keyword in preferences.food_preference.lower() for keyword in ["달콤", "디저트", "sweet", "케이크", "아이스크림"])
        user_wants_light = any(keyword in preferences.food_preference.lower() for keyword in ["가벼운", "샐러드", "건강", "light", "다이어트"])
        
        # 예산 분석
        is_low_budget = any(keyword in preferences.budget.lower() for keyword in ["1만원 이하", "저렴", "저가", "싸은"])
        is_high_budget = any(keyword in preferences.budget.lower() for keyword in ["3만원 이상", "고급", "비싼"])
        
        # 분위기 분석
        wants_quiet = any(keyword in preferences.atmosphere.lower() for keyword in ["조용", "편안", "언지", "quiet"])
        wants_lively = any(keyword in preferences.atmosphere.lower() for keyword in ["시끌", "시끄", "활기", "신나", "lively"])
        wants_romantic = any(keyword in preferences.atmosphere.lower() for keyword in ["데이트", "로맨틱", "분위기", "romantic"])
        wants_family = any(keyword in preferences.atmosphere.lower() for keyword in ["가족", "아이", "가족단위", "family"])
        
        # 매운 정도 분석
        no_spicy = any(keyword in preferences.spice_level.lower() for keyword in ["전혀 안", "안 매운", "매운 것 싫어"])
        very_spicy = any(keyword in preferences.spice_level.lower() for keyword in ["아주 매운", "매우 매운", "극매"])
        
        prompt = f"""
당신은 음식점 추천 AI 전문가입니다. 사용자의 6가지 세부 요구사항을 모두 고려하여 가장 적합한 음식점 1개만 선택하세요.

=== 사용자 세부 정보 ===
1. 기분 상태: {preferences.mood}
2. 식사 인원: {preferences.people_count}명
3. 예산 범위: {preferences.budget}
4. 선호 분위기: {preferences.atmosphere}
5. 매운 정도 선호: {preferences.spice_level}
6. 음식 선호/기피: "{preferences.food_preference}"

=== 음식점 후보 ===
{restaurants_text}

=== AI 분석 결과 ===
- 매운 음식 선호: {"YES" if user_wants_spicy or very_spicy else "NO"}
- 달콤한 음식 선호: {"YES" if user_wants_sweet else "NO"}
- 가벼운 음식 선호: {"YES" if user_wants_light else "NO"}
- 저렴 예산: {"YES" if is_low_budget else "NO"}
- 고급 예산: {"YES" if is_high_budget else "NO"}
- 조용한 분위기 선호: {"YES" if wants_quiet else "NO"}
- 시끄러운 분위기 선호: {"YES" if wants_lively else "NO"}
- 로맨틱 분위기 선호: {"YES" if wants_romantic else "NO"}
- 가족 친화적 분위기 선호: {"YES" if wants_family else "NO"}
- 매운 것 기피: {"YES" if no_spicy else "NO"}
- 아주 매운 것 선호: {"YES" if very_spicy else "NO"}

=== 필수 선택 규칙 ===

🌶️ 매운 음식 규칙:
- 매운 음식 선호 YES 또는 아주 매운 것 선호 YES → 한식당, 중국집, 태국음식, 인도음식, 매운닭갈비 우선
- 매운 것 기피 YES → 일식, 양식, 카페, 빵집 우선, 한식/중식 배제

💰 예산 규칙:
- 저렴 예산 YES → 김밥집, 분식집, 일반 식당 우선
- 고급 예산 YES → 고급 레스토랑, 호텔 레스토랑 우선

🏠 분위기 규칙:
- 조용한 분위기 YES → 카페, 고급 레스토랑, 일식집 우선
- 시끄러운 분위기 YES → 술집, 대중음식점, 바베큐 우선
- 로맨틱 분위기 YES → 분위기 좋은 레스토랑, 와인바 우선
- 가족 친화적 YES → 패밀리 레스토랑, 대형 식당 우선

👥 인원수 규칙:
- 1명 → 혼밥 가능한 곳, 카운터 식당 우선
- 2명 → 소규모 레스토랑, 카페 우선
- 4명 이상 → 대형 테이블, 단체 식사 가능한 곳 우선

🥗 기타 음식 규칙:
- 가벼운 음식 선호 YES → 샐러드바, 포케볼, 일식 우선
- 달콤한 음식 선호 YES → 카페, 디저트 전문점 우선

모든 조건을 종합적으로 고려하여 가장 적합한 음식점을 선택하세요.

응답 형식: "번호|상세한 선택 이유 (모든 조건 언급)"
예시: "2|사용자가 매운 음식을 선호하고(spice_level: 보통 매운 것), 2만원 예산에 맞으며, 시끄러운 분위기를 선호하시는데, 이 한식당은 김치찌개와 매운 떡볶이를 전문으로 하여 모든 조건에 완벽히 부합합니다"
"""
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": "gpt-4o-mini",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 150,
            "temperature": 0.3
        }
        
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers=headers,
            json=data
        )
        
        if response.status_code == 200:
            result = response.json()
            choice_text = result["choices"][0]["message"]["content"].strip()
            
            # "번호|이유" 형식에서 분리
            if "|" in choice_text:
                parts = choice_text.split("|", 1)
                number_part = parts[0].strip()
                reason_part = parts[1].strip()
                
                # 숫자 추출
                numbers = re.findall(r'\d+', number_part)
                if numbers:
                    choice_idx = int(numbers[0]) - 1
                    if 0 <= choice_idx < len(restaurant_list):
                        return restaurant_list[choice_idx], reason_part
        
    except Exception as e:
        logger.error(f"LLM 선택 오류: {e}")
    
    # 오류 시 첫 번째 음식점 반환
    selected = restaurant_list[0] if restaurant_list else None
    return selected, "기본 추천입니다." if selected else None

def generate_selection_reason(preferences):
    """사용자 답변을 기반으로 선택 근거 생성"""
    reasons = []
    
    # 기분 상태 기반
    if "피곤" in preferences.mood or "스트레스" in preferences.mood:
        reasons.append("피곤하실 때 든든한 음식")
    elif "기분 좋" in preferences.mood:
        reasons.append("좋은 기분에 어울리는 맛있는 음식")
    
    # 인원수 기반
    if preferences.people_count == 1:
        reasons.append("혼밥하기 좋은 곳")
    elif preferences.people_count >= 4:
        reasons.append("단체 식사에 적합한 곳")
    
    # 예산 기반
    if "1만원 이하" in preferences.budget:
        reasons.append("합리적인 가격")
    elif "3만원 이상" in preferences.budget:
        reasons.append("고급스러운 분위기")
    
    # 분위기 기반
    if "조용" in preferences.atmosphere:
        reasons.append("조용하고 편안한 분위기")
    elif "데이트" in preferences.atmosphere:
        reasons.append("데이트하기 좋은 분위기")
    
    # 매운 정도 기반
    if "전혀 안" in preferences.spice_level:
        reasons.append("맵지 않은 음식")
    elif "아주 매운" in preferences.spice_level:
        reasons.append("매운맛을 좋아하시는 분께 적합")
    
    # 거리 기반
    if "도보 5분" in preferences.distance:
        reasons.append("가까운 거리")
    elif "차로" in preferences.distance:
        reasons.append("접근성이 좋은 위치")
    
    return ", ".join(reasons) if reasons else "종합적인 평가를 통한 추천"

def generate_restaurant_data(restaurants, preferences):
    # 구조화된 음식점 데이터 생성
    restaurant_list = []
    
    for restaurant in restaurants[:5]:
        name = restaurant.get("name", "알 수 없는 음식점")
        rating = restaurant.get("rating", 0)
        vicinity = restaurant.get("vicinity", "")
        place_id = restaurant.get("place_id", "")
        
        # 한국어로 번역
        translated_name = translate_restaurant_name_with_llm(name)
        translated_vicinity = translate_to_korean(vicinity)
        
        # 구글 맵 URL 생성
        google_maps_url = f"https://www.google.com/maps/place/?q=place_id:{place_id}" if place_id else "#"
        
        restaurant_list.append({
            "name": translated_name,
            "rating": rating,
            "vicinity": translated_vicinity,
            "google_maps_url": google_maps_url,
            "place_id": place_id
        })
    
    # 사용자 답변 기반 선택 근거 생성
    selection_reason = generate_selection_reason(preferences)
    
    # 첫 번째 음식점을 선택하고 근거 추가
    selected_restaurant = None
    if restaurant_list:
        selected_restaurant = restaurant_list[0].copy()
        selected_restaurant["selection_reason"] = selection_reason
    
    return restaurant_list, selected_restaurant

@app.get("/")
async def root():
    return {"message": "음식점 추천 챗봇 API가 정상 동작 중입니다!", "timestamp": datetime.now()}

@app.post("/api/location")
async def receive_location(location: LocationRequest):
    print(f"\n📍 위치 정보 수신: 위도={location.lat}, 경도={location.lng}")
    return {"message": "위치 정보를 받았습니다!", "lat": location.lat, "lng": location.lng}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now()}

if __name__ == "__main__":
    import uvicorn
    print("\n🚀 백엔드 서버 시작 중...")
    print("🔗 API 문서: http://localhost:8000/docs\n")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")