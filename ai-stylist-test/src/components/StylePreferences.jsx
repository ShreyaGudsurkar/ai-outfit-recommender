import React from 'react';
import './StylesPreferences.css';

const StylePreferences = ({ style, onStyleChange }) => {
    return (
        <div className='style-preference-container'>
            <h3>Enter Your Style Preference [casual | formal | athletic]</h3>
            <input
               className="style-preference-input"
                type="text"
                value={style}
                onChange={(event) => onStyleChange(event.target.value)}
                placeholder="Style preference"
            />
        </div>
    );
};

export default StylePreferences;
