import React, { useState, useRef } from "react";
import "./UploadImage.css";

const UploadImage = ({ onImageUpload }) => {
    const [images, setImages] = useState([]); 
    const [imageFiles, setImageFiles] = useState([]); 
    const [message, setMessage] = useState("");
    const [analysisResults, setAnalysisResults] = useState({}); 
    const [loading, setLoading] = useState(false); 
    const [isDragging, setIsDragging] = useState(false);
    const fileInputRef = useRef(null);

    const handleDragOver = (e) => {
        e.preventDefault();
        setIsDragging(true);
    };

    const handleDragLeave = (e) => {
        e.preventDefault();
        setIsDragging(false);
    };

    const handleDrop = (e) => {
        e.preventDefault();
        setIsDragging(false);
        if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
            processFiles(Array.from(e.dataTransfer.files));
        }
    };

    const handleImageChange = (event) => {
        if (event.target.files && event.target.files.length > 0) {
            processFiles(Array.from(event.target.files));
        }
    };

    const processFiles = (files) => {
        images.forEach(url => URL.revokeObjectURL(url));
        const imageURLs = files.map(file => URL.createObjectURL(file));
        setImages(imageURLs); 
        setImageFiles(files); 
        setMessage(""); // clear prior errors
    };

    // Upload and analyze each image
    const handleUpload = async () => {
        if (imageFiles.length === 0) {
            setMessage("Please select images first.");
            return;
        }

        setLoading(true);
        setMessage("Curating and analyzing your pieces...");

        const results = {};

        for (const file of imageFiles) {
            const formData = new FormData();
            formData.append("file", file);
            formData.append("add_to_wardrobe", "true");

            try {
                const response = await fetch("http://127.0.0.1:8000/analyze", {
                    method: "POST",
                    body: formData,
                    headers: {
                        "Accept": "application/json",
                    },
                });

                if (!response.ok) {
                    const errorResult = await response.json();
                    setMessage(`Error analyzing ${file.name}: ${errorResult.detail || "Unknown error"}`);
                    continue;
                }

                const result = await response.json();

                if (!result.success) {
                    setMessage(`Analysis failed for ${file.name}: ${result.error || "Unknown error"}`);
                    continue;
                }

                results[file.name] = {
                    id: result.id,
                    image_path: result.image_path,
                    clothing_type: result.clothing_type || "Unknown",
                    dominant_color: result.top_attributes?.color || "",
                    pattern: result.top_attributes?.pattern || "",
                    material: result.top_attributes?.material || "",
                    style: result.top_attributes?.style || "",
                    confidence: (result.clothing_type_scores?.[result.clothing_type] * 100)?.toFixed(0) || "",
                };
            } catch (error) {
                setMessage(`Network error while uploading ${file.name}`);
            }
        }

        setAnalysisResults(results);
        setMessage("Closet successfully digitized!");
        setLoading(false);
        
        if (onImageUpload) {
            onImageUpload(Object.values(results));
        }

        // Clear local preview state once global state has taken over
        setTimeout(() => {
            setImages([]);
            setImageFiles([]);
            setAnalysisResults({});
        }, 1500); // Small delay to let user see "SUCCESS" message
    };

    const handleResetPreviews = () => {
        setImages([]);
        setImageFiles([]);
        setAnalysisResults({});
        setMessage("");
    };

    return (
        <div className="upload-container fade-in">
            {imageFiles.length === 0 ? (
                <div 
                    className={`drop-zone ${isDragging ? 'dragging' : ''}`}
                    onDragOver={handleDragOver}
                    onDragLeave={handleDragLeave}
                    onDrop={handleDrop}
                    onClick={() => fileInputRef.current.click()}
                >
                    <div className="drop-zone-text">Drop your pieces here, or click to browse</div>
                    <div className="drop-zone-subtext">Upload images of tops, bottoms, and outerwear</div>
                    <input 
                        type="file" 
                        multiple 
                        className="file-input"
                        ref={fileInputRef}
                        onChange={handleImageChange} 
                    />
                </div>
            ) : (
                <div className="upload-active-area">
                    {/* Local Preview Grid (Before Upload) */}
                    {images.length > 0 && !loading && (
                        <div className="masonry-grid">
                            {images.map((image, index) => (
                                <div key={index} className="masonry-item fade-in">
                                    <img src={image} alt={`Preview ${index + 1}`} />
                                    <div className="glass-tags-container">
                                        <span className="glass-tag">New Item</span>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                    
                    <div style={{ marginTop: '20px', display: 'flex', gap: '10px', justifyContent: 'center' }}>
                        {!message.includes("digitized") ? (
                            <button onClick={handleUpload} disabled={loading} style={{ flex: 1, padding: '15px' }}>
                                {loading ? "Analyzing Garments..." : "Analyze & Add to Wardrobe"}
                            </button>
                        ) : (
                            <button onClick={handleResetPreviews} style={{ flex: 1, padding: '15px', backgroundColor: 'var(--accent-color)' }}>
                                + Add More Pieces
                            </button>
                        )}
                        <button onClick={handleResetPreviews} disabled={loading} className="secondary-btn" style={{ flex: 0.3 }}>
                            Cancel
                        </button>
                    </div>
                </div>
            )}

            {message && <p className="status-message fade-in" style={{textAlign: 'center', marginTop: '15px'}}>{message}</p>}
        </div>
    );
};

export default UploadImage;
