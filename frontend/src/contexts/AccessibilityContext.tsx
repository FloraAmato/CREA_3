import React, { createContext, useState, useContext, useEffect } from 'react';
import { userAPI } from '../services/api';

interface AccessibilitySettings {
  high_contrast_mode: boolean;
  text_size: 'small' | 'medium' | 'large' | 'extra-large';
  dyslexia_friendly_mode: boolean;
  screen_reader_mode: boolean;
}

interface AccessibilityContextType {
  settings: AccessibilitySettings;
  updateSettings: (newSettings: Partial<AccessibilitySettings>) => void;
  loadSettings: () => Promise<void>;
}

const defaultSettings: AccessibilitySettings = {
  high_contrast_mode: false,
  text_size: 'medium',
  dyslexia_friendly_mode: false,
  screen_reader_mode: false,
};

const AccessibilityContext = createContext<AccessibilityContextType | undefined>(undefined);

export function AccessibilityProvider({ children }: { children: React.ReactNode }) {
  const [settings, setSettings] = useState<AccessibilitySettings>(defaultSettings);

  useEffect(() => {
    // Apply settings to document body
    applySettings(settings);
  }, [settings]);

  const applySettings = (newSettings: AccessibilitySettings) => {
    const body = document.body;

    // High contrast mode
    if (newSettings.high_contrast_mode) {
      body.classList.add('high-contrast');
    } else {
      body.classList.remove('high-contrast');
    }

    // Text size
    body.classList.remove('text-small', 'text-medium', 'text-large', 'text-extra-large');
    body.classList.add(`text-${newSettings.text_size}`);

    // Dyslexia friendly mode
    if (newSettings.dyslexia_friendly_mode) {
      body.classList.add('dyslexia-friendly');
    } else {
      body.classList.remove('dyslexia-friendly');
    }

    // Store in localStorage
    localStorage.setItem('accessibility_settings', JSON.stringify(newSettings));
  };

  const updateSettings = async (newSettings: Partial<AccessibilitySettings>) => {
    const updatedSettings = { ...settings, ...newSettings };
    setSettings(updatedSettings);

    // Save to backend if user is logged in
    try {
      const token = localStorage.getItem('access_token');
      if (token) {
        await userAPI.updateAccessibilitySettings(updatedSettings);
      }
    } catch (error) {
      console.error('Failed to save accessibility settings:', error);
    }
  };

  const loadSettings = async () => {
    try {
      const token = localStorage.getItem('access_token');
      if (token) {
        const response = await userAPI.getAccessibilitySettings();
        setSettings(response.data);
      } else {
        // Load from localStorage
        const stored = localStorage.getItem('accessibility_settings');
        if (stored) {
          setSettings(JSON.parse(stored));
        }
      }
    } catch (error) {
      console.error('Failed to load accessibility settings:', error);
    }
  };

  useEffect(() => {
    loadSettings();
  }, []);

  return (
    <AccessibilityContext.Provider value={{ settings, updateSettings, loadSettings }}>
      {children}
    </AccessibilityContext.Provider>
  );
}

export function useAccessibility() {
  const context = useContext(AccessibilityContext);
  if (context === undefined) {
    throw new Error('useAccessibility must be used within an AccessibilityProvider');
  }
  return context;
}
