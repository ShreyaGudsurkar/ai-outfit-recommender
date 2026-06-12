import React from 'react';
import './StylesPreferences.css';

const StylePreferences = ({ style, onStyleChange }) => {
    return (
        <div className='style-preference-container'>
            <select
                className="style-preference-input"
                value={style}
                onChange={(event) => onStyleChange(event.target.value)}
            >
                <option value="" disabled>Select your desired vibe...</option>
                <option value="casual">Casual & Relaxed</option>
                <option value="formal">Formal & Elegant</option>
                <option value="business">Business Professional</option>
                <option value="bohemian">Bohemian Chic</option>
                <option value="minimalist">Minimalist</option>
                <option value="streetwear">Streetwear</option>
                <option value="vintage">Vintage Retro</option>
                <option value="athleisure">Athletic & Sporty</option>
            </select>
        </div>
    );
};

export default StylePreferences;
