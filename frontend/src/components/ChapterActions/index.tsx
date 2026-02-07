import React, { useState, useMemo } from 'react';
import { marked } from 'marked';
import { useAuth } from '../AuthProvider';

const API_URL = process.env.NODE_ENV === 'development'
  ? 'http://localhost:8000'
  : 'https://hackathon-textbook-api.vercel.app';

export default function ChapterActions(): React.ReactElement {
  const { user, setShowAuthModal } = useAuth();
  const [personalizedContent, setPersonalizedContent] = useState<string | null>(null);
  const [translatedContent, setTranslatedContent] = useState<string | null>(null);
  const [personalizeLoading, setPersonalizeLoading] = useState(false);
  const [translateLoading, setTranslateLoading] = useState(false);

  const getChapterContent = (): string => {
    const article = document.querySelector('article');
    return article?.textContent || '';
  };

  const handlePersonalize = async () => {
    if (!user) {
      setShowAuthModal(true);
      return;
    }
    setPersonalizeLoading(true);
    try {
      const content = getChapterContent();
      const res = await fetch(`${API_URL}/api/v1/personalize`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          chapter_content: content.substring(0, 4000),
          software_background: user.software_background || 'beginner',
          hardware_background: user.hardware_background || 'beginner',
        }),
      });
      if (!res.ok) throw new Error('Failed');
      const data = await res.json();
      setPersonalizedContent(data.personalized_content);
    } catch {
      alert('Failed to personalize. Ensure backend is running.');
    } finally {
      setPersonalizeLoading(false);
    }
  };

  const handleTranslate = async () => {
    if (!user) {
      setShowAuthModal(true);
      return;
    }
    setTranslateLoading(true);
    try {
      const content = getChapterContent();
      const res = await fetch(`${API_URL}/api/v1/translate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          chapter_content: content.substring(0, 4000),
        }),
      });
      if (!res.ok) throw new Error('Failed');
      const data = await res.json();
      setTranslatedContent(data.translated_content);
    } catch {
      alert('Failed to translate. Ensure backend is running.');
    } finally {
      setTranslateLoading(false);
    }
  };

  return (
    <>
      <div className="chapter-actions">
        <button
          className={`chapter-action-btn ${personalizeLoading ? 'loading' : ''}`}
          onClick={handlePersonalize}
          disabled={personalizeLoading}
        >
          {personalizeLoading ? 'Personalizing...' : 'Personalize for Me'}
        </button>
        <button
          className={`chapter-action-btn ${translateLoading ? 'loading' : ''}`}
          onClick={handleTranslate}
          disabled={translateLoading}
        >
          {translateLoading ? 'Translating...' : 'Translate to Urdu'}
        </button>
        {!user && (
          <span style={{ fontSize: 13, color: 'var(--ifm-color-emphasis-600)', alignSelf: 'center' }}>
            Sign in to personalize or translate
          </span>
        )}
      </div>

      {personalizedContent && (
        <div className="personalized-content">
          <button
            style={{ position: 'absolute', top: 8, right: 8, background: 'none', border: 'none', cursor: 'pointer', fontSize: 16 }}
            onClick={() => setPersonalizedContent(null)}
          >
            {'\u2715'}
          </button>
          <div dangerouslySetInnerHTML={{ __html: marked.parse(personalizedContent) as string }} />
        </div>
      )}

      {translatedContent && (
        <div className="translated-content">
          <button
            style={{ position: 'absolute', top: 8, left: 8, background: 'none', border: 'none', cursor: 'pointer', fontSize: 16 }}
            onClick={() => setTranslatedContent(null)}
          >
            {'\u2715'}
          </button>
          <div dangerouslySetInnerHTML={{ __html: marked.parse(translatedContent) as string }} />
        </div>
      )}
    </>
  );
}
