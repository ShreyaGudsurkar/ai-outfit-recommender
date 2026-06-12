import React from "react";
import './OutfitRecommendation.css';

const OutfitRecommendation = ({ recommendation, getOutfitRecommendation, loading, error }) => {
    // Check if the recommendation object exists and contains our parsed JSON
    const recData = recommendation?.recommendation;
    const isJson = typeof recData === "object" && recData !== null;
    
    // Fallback text if the LLM failed to return structured JSON
    const rawText = !isJson ? (recommendation?.recommendation || "") : "";

    return (
        <div className="recommendation-container">
            <button onClick={getOutfitRecommendation} disabled={loading}>
                {loading ? "Generating Personalized Look..." : "Get Outfit Recommendation"}
            </button>

            {loading && <p className="status-message">Consulting the digital fashion engine...</p>}
            {error && <p style={{ color: "var(--danger)", marginTop: "15px" }}>{error}</p>}

            {/* Structured JSON Rendering */}
            {recommendation && isJson && !loading && (
                <div className="recommendation-details fade-in">
                    
                    {/* The AI's internal reasoning */}
                    {recData.chain_of_thought && (
                        <div className="logic-card">
                            <span className="logic-label">AI Stylist Logic ✨</span>
                            <p>{recData.chain_of_thought}</p>
                        </div>
                    )}

                    <h3 style={{marginTop: "25px", marginBottom: "15px"}}>Your Curated Look</h3>
                    <div className="outfit-grid">
                        {recData.outfit?.dress && (
                            <div className="outfit-item-card">
                                <strong>The Dress</strong>
                                <span>{recData.outfit.dress.description}</span>
                            </div>
                        )}
                        
                        {recData.outfit?.top && (
                            <div className="outfit-item-card">
                                <strong>The Top</strong>
                                <span>{recData.outfit.top.description}</span>
                            </div>
                        )}
                        
                        {recData.outfit?.bottom && (
                            <div className="outfit-item-card">
                                <strong>The Bottom</strong>
                                <span>{recData.outfit.bottom.description}</span>
                            </div>
                        )}

                        {recData.outfit?.outerwear && (
                            <div className="outfit-item-card outerwear">
                                <strong>Outerwear Layer</strong>
                                <span>{recData.outfit.outerwear.description}</span>
                            </div>
                        )}
                    </div>

                    {recData.why_it_works && (
                        <div className="glass-card logic-card" style={{ marginTop: "20px" }}>
                            <strong>Why This Works:</strong>
                            <p style={{marginTop: "5px"}}>{recData.why_it_works}</p>
                        </div>
                    )}
                    
                    {recData.weather_advisory && (
                        <div className="glass-card logic-card" style={{ marginTop: "10px", background: "rgba(212, 175, 55, 0.05)", border: "1px solid var(--accent-color)"}}>
                            <strong>Weather Advisory:</strong>
                            <p style={{marginTop: "5px"}}>{recData.weather_advisory}</p>
                        </div>
                    )}

                </div>
            )}

            {/* Fallback Rendering for Raw Text */}
            {recommendation && !isJson && !loading && (
                <div className="recommendation-details fade-in">
                    <h3>Outfit Recommendation</h3>
                    <p style={{whiteSpace: "pre-wrap"}}>{rawText}</p>
                </div>
            )}

            {/* Display recommended images */}
            {recommendation?.recommended_images && recommendation.recommended_images.length > 0 && (
                <div className="fade-in" style={{marginTop: "30px"}}>
                    <h3>Matched Wardrobe Pieces</h3>
                    <div style={{ display: "flex", gap: "15px", flexWrap: "wrap", marginTop: "15px" }}>
                        {recommendation.recommended_images.map((imageUrl, index) => (
                            <img
                                key={index}
                                src={`http://127.0.0.1:8000/data/${imageUrl}`}
                                alt={`Outfit Component ${index + 1}`}
                                style={{
                                    width: "160px",
                                    height: "220px",
                                    objectFit: "cover",
                                    borderRadius: "12px",
                                    boxShadow: "var(--shadow-subtle)",
                                }}
                            />
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
};

export default OutfitRecommendation;
