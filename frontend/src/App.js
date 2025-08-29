import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [messages, setMessages] = useState([]);
  const [currentStep, setCurrentStep] = useState(0);
  const [userLocation, setUserLocation] = useState(null);
  const [locationLoading, setLocationLoading] = useState(false);
  const [restaurants, setRestaurants] = useState([]);
  const [preferences, setPreferences] = useState({
    mood: '',
    people_count: 1,
    food_preference: '',
    budget: '',
    atmosphere: '',
    spice_level: ''
  });

  const steps = [
    "안녕하세요! 맛있는 음식점을 추천해드릴게요. 아래 버튼을 눌러 위치 정보를 알려주세요.",
    "오늘 기분은 어떠세요? (예: 기분 좋음, 피곤함, 스트레스 받음, 우울함)",
    "혼자 드시나요, 아니면 몇 분이서 드시나요?",
    "예산은 어느 정도로 생각하고 계세요? (예: 1만원 이하, 1-2만원, 2-3만원, 3만원 이상)",
    "어떤 분위기를 선호하세요? (예: 조용한 곳, 시끌러운 곳, 데이트하기 좋은 곳, 가족단위)",
    "매운 정도는 어느 정도까지 괜찮으세요? (예: 전혀 안 매운 것, 약간 매운 것, 보통 매운 것, 아주 매운 것)",
    "혹시 피하고 싶은 음식이나, 꼭 먹고 싶은 음식이 있나요? (예: 매운 음식, 일식, 중식, 양식, 가벼운 음식 등)"
  ];

  useEffect(() => {
    addMessage("bot", steps[0]);
  }, []);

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
            addMessage("bot", "위치 정보를 받았습니다! 이제 몇 가지 질문을 드릴게요.");
            setTimeout(() => {
              addMessage("bot", steps[1]);
              setCurrentStep(1);
            }, 1000);
          } catch (error) {
            addMessage("bot", "위치 정보 전송에 실패했습니다. 다시 시도해주세요.");
          }
          setLocationLoading(false);
        },
        () => {
          addMessage("bot", "위치 정보를 가져올 수 없어요. 서울 강남구로 설정할게요.");
          const defaultLocation = { lat: 37.5665, lng: 126.9780 };
          setUserLocation(defaultLocation);
          
          axios.post('http://localhost:8000/api/location', defaultLocation).catch(() => {});
          
          setTimeout(() => {
            addMessage("bot", steps[1]);
            setCurrentStep(1);
          }, 1000);
          setLocationLoading(false);
        }
      );
    } else {
      addMessage("bot", "브라우저가 위치 서비스를 지원하지 않습니다.");
      setLocationLoading(false);
    }
  };

  const addMessage = (sender, text) => {
    setMessages(prev => [...prev, { sender, text, timestamp: Date.now() }]);
  };

  const handleUserInput = async (input) => {
    addMessage("user", input);

    if (currentStep === 1) {
      setPreferences(prev => ({ ...prev, mood: input }));
      setTimeout(() => {
        addMessage("bot", steps[2]);
        setCurrentStep(2);
      }, 500);
    } else if (currentStep === 2) {
      const count = parseInt(input) || 1;
      setPreferences(prev => ({ ...prev, people_count: count }));
      setTimeout(() => {
        addMessage("bot", steps[3]);
        setCurrentStep(3);
      }, 500);
    } else if (currentStep === 3) {
      setPreferences(prev => ({ ...prev, budget: input }));
      setTimeout(() => {
        addMessage("bot", steps[4]);
        setCurrentStep(4);
      }, 500);
    } else if (currentStep === 4) {
      setPreferences(prev => ({ ...prev, atmosphere: input }));
      setTimeout(() => {
        addMessage("bot", steps[5]);
        setCurrentStep(5);
      }, 500);
    } else if (currentStep === 5) {
      setPreferences(prev => ({ ...prev, spice_level: input }));
      setTimeout(() => {
        addMessage("bot", steps[6]);
        setCurrentStep(6);
      }, 500);
    } else if (currentStep === 6) {
      const finalPrefs = { ...preferences, food_preference: input };
      setPreferences(finalPrefs);
      
      try {
        const response = await axios.post('http://localhost:8000/api/chat', {
          message: input,
          preferences: {
            ...finalPrefs,
            lat: userLocation.lat,
            lng: userLocation.lng
          }
        });
        
        setTimeout(() => {
          addMessage("bot", response.data.response);
          if (response.data.restaurants) {
            setRestaurants(response.data.restaurants);
          }
          setCurrentStep(7);
        }, 1000);
      } catch (error) {
        addMessage("bot", "죄송해요, 오류가 발생했습니다. 다시 시도해주세요.");
      }
    } else if (currentStep === 7) {
      if (input.includes("네") || input.includes("예") || input.includes("좋아")) {
        try {
          const response = await axios.post('http://localhost:8000/api/final-choice', {
            message: input
          });
          setTimeout(() => {
            addMessage("bot", response.data.response);
          }, 500);
        } catch (error) {
          addMessage("bot", "첫 번째 음식점을 추천드려요! 맛있게 드세요 😊");
        }
      } else {
        addMessage("bot", "다른 조건으로 다시 검색해드릴까요?");
      }
    }
  };

  return (
    <div className="App">
      <div className="chat-container">
        <div className="chat-header">
          <h2>🍽️ 음식점 추천 챗봇</h2>
        </div>
        
        <div className="messages">
          {messages.map((msg, index) => (
            <div key={index} className={`message ${msg.sender}`}>
              <div className="message-content">
                {msg.text.split('\n').map((line, i) => (
                  <div key={i}>{line}</div>
                ))}
              </div>
            </div>
          ))}
          {restaurants.length > 0 && (
            <RestaurantCards restaurants={restaurants} />
          )}
        </div>

        {currentStep === 0 && !userLocation ? (
          <LocationButton onClick={getCurrentLocation} loading={locationLoading} />
        ) : (
          <ChatInput onSend={handleUserInput} disabled={false} />
        )}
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

function RestaurantCards({ restaurants }) {
  return (
    <div className="restaurant-cards-container">
      <div className="restaurant-cards">
        {restaurants.map((restaurant, index) => (
          <div key={index} className="restaurant-card">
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
          </div>
        ))}
      </div>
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

export default App;