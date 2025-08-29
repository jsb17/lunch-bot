# 음식점 추천 챗봇 MVP

## 설치 및 실행

### 백엔드 (FastAPI)
```bash
cd backend
pip install -r requirements.txt
python main.py
```

### 프론트엔드 (React)
```bash
cd frontend
npm install
npm start
```

## 환경 설정

1. `backend/.env` 파일에서 API 키 설정:
   - GOOGLE_PLACES_API_KEY: Google Places API 키
   - OPENAI_API_KEY: OpenAI API 키 (선택사항)

2. 브라우저에서 `http://localhost:3000` 접속

## 주요 기능

- GPS 기반 현재 위치 감지
- 사용자 취향 수집 (기분, 인원수, 음식 선호도)
- Google Places API를 통한 주변 음식점 검색
- AI 기반 맞춤 음식점 추천
- 최종 음식점 선택