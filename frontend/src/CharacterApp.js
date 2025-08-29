import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './CharacterApp.css';

function CharacterApp() {
  const [currentStep, setCurrentStep] = useState(0);
  const [userLocation, setUserLocation] = useState(null);
  const [locationLoading, setLocationLoading] = useState(false);
  const [restaurants, setRestaurants] = useState([]);
  const [selectedRestaurant, setSelectedRestaurant] = useState(null);
  const [isSelecting, setIsSelecting] = useState(false);
  const [aiRecommendation, setAiRecommendation] = useState(null);
  const [preferences, setPreferences] = useState({
    mood: '',
    people_count: 1,
    avoid_food: '',
    distance: '',
    budget: '',
    atmosphere: '',
    spice_level: ''
  });
  const [currentQuestion, setCurrentQuestion] = useState("안녕하세요! 맛있는 음식점을 추천해드릴게요. 아래 버튼을 눌러 위치 정보를 알려주세요.");

  const questions = [
    "안녕하세요! 맛있는 음식점을 추천해드릴게요. 아래 버튼을 눌러 위치 정보를 알려주세요.",
    "오늘 기분은 어떠세요? (예: 기분 좋음, 피곤함, 스트레스 받음, 우울함)",
    "혼자 드시나요, 아니면 몇 분이서 드시나요?",
    "예산은 어느 정도로 생각하고 계세요? (예: 1만원 이하, 1-2만원, 2-3만원, 3만원 이상)",
    "어떤 분위기를 선호하세요? (예: 조용한 곳, 시끄러운 곳, 데이트하기 좋은 곳, 가족단위)",
    "매운 정도는 어느 정도까지 괜찮으세요? (예: 전혀 안 매운 것, 약간 매운 것, 보통 매운 것, 아주 매운 것)",
    "피하고 싶은 음식이 있나요? (예: 매운 음식, 기름진 음식, 해산물 등, 없으면 '없음')",
    "얼마나 멀리까지 가실 수 있나요? (예: 도보 5분, 도보 10분, 차로 10분, 상관없음)"
  ];

  const getCurrentLocation = async () => {
    setLocationLoading(true);
    
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        async (position) => {
          const location = {
            lat: position.coords.latitude,
            lng: position.coords.longitude
          };
          
          try {
            await axios.post('http://localhost:8000/api/location', location);
            setUserLocation(location);
            setCurrentQuestion("위치 정보를 받았습니다! 이제 몇 가지 질문을 드릴게요.");
            setTimeout(() => {
              setCurrentQuestion(questions[1]);
              setCurrentStep(1);
            }, 1500);
          } catch (error) {
            setCurrentQuestion("위치 정보 전송에 실패했습니다. 다시 시도해주세요.");
          }
          setLocationLoading(false);
        },
        () => {
          setCurrentQuestion("위치 정보를 가져올 수 없어요. 서울 강남구로 설정할게요.");
          const defaultLocation = { lat: 37.5665, lng: 126.9780 };
          setUserLocation(defaultLocation);
          
          axios.post('http://localhost:8000/api/location', defaultLocation).catch(() => {});
          
          setTimeout(() => {
            setCurrentQuestion(questions[1]);
            setCurrentStep(1);
          }, 1500);
          setLocationLoading(false);
        }
      );
    } else {
      setCurrentQuestion("브라우저가 위치 서비스를 지원하지 않습니다.");
      setLocationLoading(false);
    }
  };

  const handleUserInput = async (input) => {
    if (currentStep === 1) {
      setPreferences(prev => ({ ...prev, mood: input }));
      setCurrentQuestion(questions[2]);
      setCurrentStep(2);
    } else if (currentStep === 2) {
      const count = parseInt(input) || 1;
      setPreferences(prev => ({ ...prev, people_count: count }));
      setCurrentQuestion(questions[3]);
      setCurrentStep(3);
    } else if (currentStep === 3) {
      setPreferences(prev => ({ ...prev, budget: input }));
      setCurrentQuestion(questions[4]);
      setCurrentStep(4);
    } else if (currentStep === 4) {
      setPreferences(prev => ({ ...prev, atmosphere: input }));
      setCurrentQuestion(questions[5]);
      setCurrentStep(5);
    } else if (currentStep === 5) {
      setPreferences(prev => ({ ...prev, spice_level: input }));
      setCurrentQuestion(questions[6]);
      setCurrentStep(6);
    } else if (currentStep === 6) {
      setPreferences(prev => ({ ...prev, avoid_food: input }));
      setCurrentQuestion(questions[7]);
      setCurrentStep(7);
    } else if (currentStep === 7) {
      const finalPrefs = { ...preferences, distance: input };
      setPreferences(finalPrefs);
      
      setCurrentQuestion("음식점을 찾고 있어요... 잠시만 기다려주세요!");
      
      try {
        const response = await axios.post('http://localhost:8000/api/chat', {
          message: "음식점 추천 요청",
          preferences: {
            ...finalPrefs,
            lat: userLocation.lat,
            lng: userLocation.lng
          }
        });
        
        setTimeout(() => {
          setCurrentQuestion("추천 음식점을 찾았어요! 위 후보 중 하나를 바로 골라드릴까요?");
          if (response.data.restaurants) {
            setRestaurants(response.data.restaurants);
          }
          if (response.data.ai_recommendation) {
            setAiRecommendation(response.data.ai_recommendation);
          }
          setCurrentStep(8);
        }, 2000);
      } catch (error) {
        setCurrentQuestion("죄송해요, 오류가 발생했습니다. 다시 시도해주세요.");
      }
    } else if (currentStep === 8) {
      if (input.includes("예") || input.includes("네") || input.includes("좋아") || input.includes("골라")) {
        setCurrentQuestion("선택 중입니다... 잠시만 기다려주세요!");
        setIsSelecting(true);
        
        // AI 추천 기반 선택
        let selectedIndex = 0;
        if (aiRecommendation) {
          selectedIndex = restaurants.findIndex(r => r.name === aiRecommendation.name);
          if (selectedIndex === -1) selectedIndex = 0;
        }
        
        // 선택된 카드로 스크롤
        setTimeout(() => {
          const selectedCard = document.querySelector(`.restaurant-card:nth-child(${selectedIndex + 1})`);
          if (selectedCard) {
            selectedCard.scrollIntoView({ behavior: 'smooth', block: 'center' });
          }
        }, 500);
        
        // 애니메이션 후 최종 선택
        setTimeout(() => {
          setSelectedRestaurant(selectedIndex);
          setIsSelecting(false);
          
          const selectedName = restaurants[selectedIndex].name;
          const reason = aiRecommendation?.selection_reason || "종합적인 평가를 통한 추천";
          
          setCurrentQuestion(`🎉 ${selectedName}을(를) 추천드려요!\n\n📝 추천 이유: ${reason}\n\n맛있게 드세요!`);
          setCurrentStep(9);
        }, 2000);
      } else {
        setCurrentQuestion("알겠습니다! 위 음식점들 중에서 마음에 드는 곳을 선택해주세요. 맛있게 드세요!");
        setCurrentStep(9);
      }
    }
  };

  return (
    <div className="character-app">
      <div className="character-container">
        <div className="character">
          🐰
        </div>
        <div className="speech-bubble">
          {currentQuestion}
        </div>
      </div>

      {restaurants.length > 0 && (
        <RestaurantCards 
          restaurants={restaurants} 
          selectedRestaurant={selectedRestaurant}
          isSelecting={isSelecting}
          aiRecommendation={aiRecommendation}
        />
      )}

      {currentStep === 0 && !userLocation ? (
        <LocationButton onClick={getCurrentLocation} loading={locationLoading} />
      ) : currentStep === 8 ? (
        <YesNoButtons onYes={() => handleUserInput("예")} onNo={() => handleUserInput("아니오")} />
      ) : (
        <ChatInput onSend={handleUserInput} disabled={currentStep === 9} />
      )}
    </div>
  );
}

function RestaurantCards({ restaurants, selectedRestaurant, isSelecting, aiRecommendation }) {
  return (
    <div className="restaurant-cards-container">
      <div className="restaurant-cards">
        {restaurants.map((restaurant, index) => {
          const isSelected = selectedRestaurant === index;
          const isHidden = selectedRestaurant !== null && selectedRestaurant !== index;
          
          return (
            <div 
              key={index} 
              className={`restaurant-card ${
                isSelecting ? 'selecting' : ''
              } ${
                isSelected ? 'selected' : ''
              } ${
                isHidden ? 'hidden' : ''
              }`}
            >
              <h3>{restaurant.name}</h3>
              <div className="rating">⭐ {restaurant.rating}/5</div>
              <div className="vicinity">{restaurant.vicinity}</div>
              <a 
                href={restaurant.google_maps_url} 
                target="_blank" 
                rel="noopener noreferrer"
                className="maps-link"
              >
                🗺️ 구글 맵에서 보기
              </a>
              {isSelected && (
                <div className="selection-indicator">🎉</div>
              )}

            </div>
          );
        })}
      </div>
    </div>
  );
}

function LocationButton({ onClick, loading }) {
  return (
    <div className="location-button-container">
      <button 
        className="location-button" 
        onClick={onClick} 
        disabled={loading}
      >
        {loading ? "위치 정보 가져오는 중..." : "📍 내 위치 알려주기"}
      </button>
    </div>
  );
}

function YesNoButtons({ onYes, onNo }) {
  return (
    <div className="yes-no-buttons">
      <button className="yes-button" onClick={onYes}>
        😊 예, 골라주세요!
      </button>
      <button className="no-button" onClick={onNo}>
        🤔 아니오, 제가 골라볼게요
      </button>
    </div>
  );
}

function ChatInput({ onSend, disabled }) {
  const [input, setInput] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (input.trim() && !disabled) {
      onSend(input.trim());
      setInput('');
    }
  };

  return (
    <form className="chat-input" onSubmit={handleSubmit}>
      <input
        type="text"
        value={input}
        onChange={(e) => setInput(e.target.value)}
        placeholder="메시지를 입력하세요..."
        disabled={disabled}
      />
      <button type="submit" disabled={disabled || !input.trim()}>
        전송
      </button>
    </form>
  );
}

export default CharacterApp;