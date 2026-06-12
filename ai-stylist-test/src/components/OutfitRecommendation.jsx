import React from "react";
import './OutfitRecommendation.css'
const OutfitRecommendation = ({ recommendation, getOutfitRecommendation, loading, error }) => {
    const rawText = recommendation?.recommendation ?? "";  

    const lines = rawText
      .split("\n")
      .map(l => l.trim())
      .filter(l => l.length > 0)
      .map(l => l.replace(/image_path:[^\s,]+/g, ""));
    
    const introIndex = lines.findIndex(l => /^\d+\./.test(l));
    const safeIntroIndex = introIndex === -1 ? lines.length : introIndex;
    
    const introLines = lines.slice(0, safeIntroIndex);
    const itemLines = lines.slice(safeIntroIndex).filter(l => /^\d+\./.test(l));
    const textLines = lines.slice(safeIntroIndex).filter(l => !/^\d+\./.test(l));
    

    return (
        <div className="recommendation-container">
            {/* Button to get outfit recommendation */}
            <button onClick={getOutfitRecommendation} disabled={loading}>
                {loading ? "Loading..." : "Get Outfit Recommendation"}
            </button>

            {/* Show loading state */}
            {loading && <p>Loading...</p>}

            {/* Show error message */}
            {error && <p style={{ color: "red" }}>{error}</p>}

            {/* Show recommendation text */}
            {recommendation && (
                <div className="recommendation_details">
                    <h3>Outfit Recommendation</h3>
        
                    {!rawText ? (
                     <p>No recommendation yet. Generate one to see results.</p>
                            ) : (
                                <div className="outfit-details">
                                {introLines.map((line, i) => (
                                    <p key={`intro-${i}`}>{line}</p>
                                ))}

                                {itemLines.length > 0 && (
                                    <ul className="outfit-items">
                                    {itemLines.map((line, i) => (
                                        <li key={`item-${i}`}>{line}</li>
                                    ))}
                                    </ul>
                                )}

                                {textLines.map((line, i) => (
                                    <p key={`text-${i}`}>{line}</p>
                                ))}
                                </div>
                            )}
             


                    {/* Display recommended images */}
                    {recommendation.recommended_images && recommendation.recommended_images.length > 0 ? (
                        <div>
                            <h3>Recommended Outfit Images</h3>
                            <div style={{ display: "flex", gap: "10px", flexWrap: "wrap" }}>
                                {recommendation.recommended_images.map((imageUrl, index) => (
                                    <img
                                        key={index}
                                        src={`http://127.0.0.1:8000/data/${imageUrl}`}
                                        alt={`Outfit ${index + 1}`}
                                        style={{
                                            width: "150px",
                                            height: "150px",
                                            objectFit: "cover",
                                            borderRadius: "8px",
                                            border: "1px solid #ccc",
                                            boxShadow: "2px 2px 5px rgba(0,0,0,0.2)",
                                        }}
                                    />
                                ))}
                            </div>
                        </div>
                    ) : (
                        <p>No images available for this recommendation.</p>
                    )}
                </div>
            )}
        </div>
    );
};

export default OutfitRecommendation;
