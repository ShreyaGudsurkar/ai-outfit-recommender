import React, { useState } from 'react';
import './App.css';
import UploadImage from './components/UploadImage.jsx';
import WeatherWidget from './components/WeatherWidget.jsx';
import StylePreferences from './components/StylePreferences.jsx';
import OutfitRecommendation from './components/OutfitRecommendation.jsx';
import axios from 'axios';

const App = () => {
    const [images, setImages] = useState([]); 
    const [style, setStyle] = useState(''); 
    const [weatherData, setWeatherData] = useState(null); 
    const [isDoneUploading, setIsDoneUploading] = useState(false);
    const [isWardrobeConfirmed, setIsWardrobeConfirmed] = useState(false);
    const [recommendation, setRecommendation] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    // Handle uploaded wardrobe images
    const handleImageUpload = (files) => {
        setImages(files);
    };

    // Handle user-selected style preference
    const handleStyleChange = (styleData) => {
        setStyle(styleData);
    };

    // Handle fetched weather data
    const handleWeatherChange = (weatherResponse) => {
        const processedWeather = {
            locationData: weatherResponse.name,
            temperature: weatherResponse.main.temp,
            temperature_feels_like: weatherResponse.main.feels_like,
            humidity: weatherResponse.main.humidity,
            description: weatherResponse.weather[0].description,
            wind_speed: weatherResponse.wind.speed,
            precipitation_chance: weatherResponse.rain ? weatherResponse.rain["1h"] || 0 : 0,
            weather_condition: getWeatherCondition(weatherResponse.main.temp),
        };

        setWeatherData(processedWeather);
    };

    // Categorize weather condition based on temperature
    const getWeatherCondition = (temp) => {
        if (temp <= 5) return "cold";
        if (temp > 5 && temp <= 18) return "cool";
        if (temp > 18 && temp <= 30) return "warm";
        return "hot";
    };

    // Confirm that the user is done uploading their wardrobe
    const handleDoneUploading = () => {
        setIsDoneUploading(true);
    };

    // Confirm if the user is ready to move on after wardrobe update
    const handleConfirmWardrobe = () => {
        setIsWardrobeConfirmed(true);
    };

    // Fetch Outfit Recommendation from Backend
    const getOutfitRecommendation = async () => {
        if (!weatherData || !style) {
            setError("Ensure your wardrobe is uploaded, style preference is set, and weather data is available.");
            console.error(" Missing data:", { weatherData, style, images });
            return;
        }

        setLoading(true);
        setError(null);

        const requestData = {
            wardrobe_ids: images.map(img => img.id || "default-wardrobe-id"), // Replace with actual wardrobe item IDs
            weather_data: weatherData,
            style_preference: style,
        };

        console.log("[DEBUG] Sending request to /outfit/recommend:", requestData);

        try {
            const response = await axios.post("http://127.0.0.1:8000/outfit/recommend", requestData, {
                headers: { "Content-Type": "application/json" }
            });

            console.log("✅ [SUCCESS] Received response:", response.data);

            if (!response.data.success) {
                throw new Error("Failed to fetch outfit recommendation.");
            }

            setRecommendation(response.data);
        } catch (error) {
            console.error("Failed to fetch outfit recommendation:", error);
            setError("Failed to fetch outfit recommendation. Try again later.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="container fade-in">
            <h1 className="app-title">AI Stylist</h1>

            {!isWardrobeConfirmed ? (
                <div className="glass-card fade-in">
                    <h2 className="section-title">Step 1: Your Wardrobe</h2>
                    <p>Begin by uploading pieces from your closet to receive tailored recommendations.</p>
                    
                    <UploadImage onImageUpload={handleImageUpload} />
                    
                    {images.length > 0 && (
                        <p style={{ marginTop: '15px', fontWeight: '500' }}>
                            You have uploaded {images.length} item{images.length > 1 ? 's' : ''}.
                        </p>
                    )}

                    <div style={{ marginTop: '25px', padding: '20px 0', borderTop: '1px solid var(--border-color)' }}>
                        {!isDoneUploading ? (
                            <button onClick={handleDoneUploading} className={images.length === 0 ? "secondary" : ""}>
                                I'm Done Updating My Wardrobe
                            </button>
                        ) : (
                            <div className="fade-in">
                                <p style={{ fontWeight: '500', marginBottom: '15px' }}>Are you sure you are ready to proceed?</p>
                                <div style={{ display: 'flex', gap: '15px' }}>
                                    <button onClick={handleConfirmWardrobe}>Yes, Proceed</button>
                                    <button className="secondary" onClick={() => setIsDoneUploading(false)}>No, Upload More</button>
                                </div>
                            </div>
                        )}
                    </div>
                </div>
            ) : (
                <div className="fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '40px' }}>
                    <div className="glass-card">
                        <h2 className="section-title">Step 2: Environment</h2>
                        <WeatherWidget onWeatherChange={handleWeatherChange} />
                    </div>

                    <div className="glass-card">
                        <h2 className="section-title">Step 3: Styling Preferences</h2>
                        <StylePreferences style={style} onStyleChange={handleStyleChange} />
                        {style && <p style={{ marginTop: '15px', fontWeight: '500' }}>Your selected style: <strong>{style}</strong></p>}
                    </div>

                    <div className="glass-card">
                        <h2 className="section-title">Step 4: Your Recommendation</h2>
                        <OutfitRecommendation
                            wardrobeItems={images}
                            recommendation={recommendation}
                            getOutfitRecommendation={getOutfitRecommendation}
                            loading={loading}
                            error={error}
                        />
                    </div>
                </div>
            )}
        </div>
    );
};

export default App;
