import React, { useState } from 'react';
import { useAccessibility } from '../contexts/AccessibilityContext';

function AccessibilityControls() {
  const [isOpen, setIsOpen] = useState(false);
  const { settings, updateSettings } = useAccessibility();

  return (
    <div className="accessibility-controls">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="accessibility-toggle"
        aria-label="Toggle accessibility controls"
        aria-expanded={isOpen}
      >
        ♿ Accessibility
      </button>

      {isOpen && (
        <div className="accessibility-panel" role="region" aria-label="Accessibility settings">
          <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <input
              type="checkbox"
              checked={settings.high_contrast_mode}
              onChange={(e) => updateSettings({ high_contrast_mode: e.target.checked })}
            />
            High Contrast
          </label>

          <label htmlFor="text-size-select">
            Text Size:
            <select
              id="text-size-select"
              value={settings.text_size}
              onChange={(e) => updateSettings({ text_size: e.target.value as any })}
              style={{ marginLeft: '0.5rem' }}
            >
              <option value="small">Small</option>
              <option value="medium">Medium</option>
              <option value="large">Large</option>
              <option value="extra-large">Extra Large</option>
            </select>
          </label>

          <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <input
              type="checkbox"
              checked={settings.dyslexia_friendly_mode}
              onChange={(e) => updateSettings({ dyslexia_friendly_mode: e.target.checked })}
            />
            Dyslexia Friendly
          </label>

          <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <input
              type="checkbox"
              checked={settings.screen_reader_mode}
              onChange={(e) => updateSettings({ screen_reader_mode: e.target.checked })}
            />
            Screen Reader
          </label>
        </div>
      )}
    </div>
  );
}

export default AccessibilityControls;
