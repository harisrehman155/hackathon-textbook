import React, { useState } from 'react';
import { useAuth } from '../AuthProvider';

const API_URL = process.env.NODE_ENV === 'development'
  ? 'http://localhost:8000'
  : 'https://hackathon-textbook-api.vercel.app';

interface Props {
  chapterContent: string;
}

export default function PersonalizeButton({ chapterContent }: Props): React.ReactElement | null {
  const { user, setShowAuthModal } = useAuth();
  const [personalizedContent, setPersonalizedContent] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handlePersonalize = async () => {
    if (!user) {
      setShowAuthModal(true);
      return;
    }

    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/api/v1/personalize`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          chapter_content: chapterContent,
          software_background: user.software_background,
          hardware_background: user.hardware_background,
        }),
      });
      if (!res.ok) throw new Error('Personalization failed');
      const data = await res.json();
      setPersonalizedContent(data.personalized_content);
    } catch {
      alert('Failed to personalize content. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <button
        className={`chapter-action-btn ${loading ? 'loading' : ''}`}
        onClick={handlePersonalize}
        disabled={loading}
      >
        {loading ? 'Personalizing...' : 'Personalize for Me'}
      </button>

      {personalizedContent && (
        <div className="personalized-content">
          <div dangerouslySetInnerHTML={{ __html: personalizedContent }} />
        </div>
      )}
    </>
  );
}
