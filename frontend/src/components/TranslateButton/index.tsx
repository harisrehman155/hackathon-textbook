import React, { useState } from 'react';
import { useAuth } from '../AuthProvider';

const API_URL = process.env.NODE_ENV === 'development'
  ? 'http://localhost:8000'
  : 'https://hackathon-textbook-api.vercel.app';

interface Props {
  chapterContent: string;
}

export default function TranslateButton({ chapterContent }: Props): React.ReactElement | null {
  const { user, setShowAuthModal } = useAuth();
  const [translatedContent, setTranslatedContent] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleTranslate = async () => {
    if (!user) {
      setShowAuthModal(true);
      return;
    }

    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/api/v1/translate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          chapter_content: chapterContent,
        }),
      });
      if (!res.ok) throw new Error('Translation failed');
      const data = await res.json();
      setTranslatedContent(data.translated_content);
    } catch {
      alert('Failed to translate content. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <button
        className={`chapter-action-btn ${loading ? 'loading' : ''}`}
        onClick={handleTranslate}
        disabled={loading}
      >
        {loading ? 'Translating...' : 'Translate to Urdu'}
      </button>

      {translatedContent && (
        <div className="translated-content">
          <div dangerouslySetInnerHTML={{ __html: translatedContent }} />
        </div>
      )}
    </>
  );
}
