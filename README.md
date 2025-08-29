# 🍽️ 음식점 추천 챗봇 MVP

사용자의 현재 위치와 취향을 분석하여 맞춤형 음식점을 추천하는 대화형 챗봇입니다.

## 📁 프로젝트 구조

```
AWS_엠.각.큐/
├── backend/                 # FastAPI 백엔드
│   ├── main.py             # 메인 API 서버
│   ├── requirements.txt    # Python 의존성
│   └── .env               # API 키 설정
├── frontend/               # React 프론트엔드
│   ├── src/
│   │   ├── CharacterApp.js # 메인 챗봇 컴포넌트
│   │   ├── CharacterApp.css# 스타일링
│   │   └── ...
│   └── package.json       # Node.js 의존성
├── terraform/             # AWS 인프라 코드
│   ├── main.tf           # EC2, VPC 설정
│   ├── variables.tf      # 변수 정의
│   └── ...
└── README.md
```

## 🚀 설치 및 실행

### 1. 백엔드 (FastAPI)
```bash
cd backend
pip install -r requirements.txt
python main.py
```

### 2. 프론트엔드 (React)
```bash
cd frontend
npm install
npm start
```

### 3. 브라우저 접속
`http://localhost:3000`

## ⚙️ 환경 설정

`backend/.env` 파일 생성:
```env
GOOGLE_PLACES_API_KEY=your_google_places_api_key
OPENAI_API_KEY=your_openai_api_key  # 선택사항
```

## 🎯 주요 기능

### 1. 위치 기반 검색
- GPS를 통한 현재 위치 자동 감지
- 사용자 설정 거리 내 음식점 검색

### 2. 개인화된 질문 시스템
1. **기분 상태**: "오늘 기분은 어떠세요?"
2. **인원수**: "혼자 드시나요, 아니면 몇 분이서 드시나요?"
3. **예산**: "예산은 어느 정도로 생각하고 계세요?"
4. **분위기**: "어떤 분위기를 선호하세요?"
5. **매운 정도**: "매운 정도는 어느 정도까지 괜찮으세요?"
6. **피할 음식**: "피하고 싶은 음식이 있나요?"
7. **이동 거리**: "얼마나 멀리까지 가실 수 있나요?"

### 3. 스마트 추천 시스템
- Google Places API를 통한 실시간 음식점 데이터
- 사용자 취향 기반 필터링
- AI 기반 최적 음식점 선택

### 4. 인터랙티브 UI
- 캐릭터 기반 대화형 인터페이스
- 음식점 카드 형태 결과 표시
- 랜덤 선택 애니메이션

## 🔄 애플리케이션 흐름

```mermaid
graph TD
    A[사용자 접속] --> B[위치 정보 요청]
    B --> C[7단계 질문 진행]
    C --> D[Google Places API 호출]
    D --> E[거리별 음식점 검색]
    E --> F[사용자 취향 필터링]
    F --> G[추천 결과 표시]
    G --> H[최종 선택/랜덤 추천]
```

## 🛠️ 기술 스택

### Frontend
- **React**: 사용자 인터페이스
- **Axios**: HTTP 클라이언트
- **CSS3**: 스타일링 및 애니메이션

### Backend
- **FastAPI**: REST API 서버
- **Pydantic**: 데이터 검증
- **Requests**: 외부 API 호출

### External APIs
- **Google Places API**: 음식점 데이터
- **OpenAI API**: AI 기반 추천 (선택사항)

### Infrastructure
- **Terraform**: AWS 인프라 관리
- **EC2**: 서버 호스팅
- **VPC**: 네트워크 설정

## 📊 거리별 검색 범위

| 사용자 입력 | 검색 반경 |
|------------|----------|
| 도보 5분 | 400m |
| 도보 10분 | 800m |
| 차로 10분 | 3km |
| 상관없음 | 5km |

## 🔧 개발 모드

### 백엔드 개발 서버
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 프론트엔드 개발 서버
```bash
cd frontend
npm start
```

## 🚀 배포

### AWS 인프라 배포
```bash
cd terraform
terraform init
terraform plan
terraform apply
```

## 📝 API 엔드포인트

- `POST /api/chat`: 챗봇 대화 및 음식점 추천
- `POST /api/location`: 사용자 위치 정보 저장
- `POST /api/final-choice`: 최종 음식점 선택

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch
3. Commit your Changes
4. Push to the Branch
5. Open a Pull Request