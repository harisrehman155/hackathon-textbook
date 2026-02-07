import React from 'react';
import Content from '@theme-original/Navbar/Content';
import type ContentType from '@theme/Navbar/Content';
import type { WrapperProps } from '@docusaurus/types';
import { useAuth } from '../../../components/AuthProvider';

type Props = WrapperProps<typeof ContentType>;

function AuthButton(): React.ReactElement {
  const { user, setShowAuthModal, signOut } = useAuth();

  if (user) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginLeft: 16 }}>
        <span style={{ fontSize: 14 }}>Hi, {user.name || user.email}</span>
        <button
          onClick={signOut}
          style={{
            padding: '6px 12px',
            borderRadius: 6,
            border: '1px solid var(--ifm-color-emphasis-300)',
            background: 'transparent',
            color: 'var(--ifm-font-color-base)',
            cursor: 'pointer',
            fontSize: 13,
          }}
        >
          Sign Out
        </button>
      </div>
    );
  }

  return (
    <button
      onClick={() => setShowAuthModal(true)}
      style={{
        marginLeft: 16,
        padding: '6px 16px',
        borderRadius: 6,
        border: 'none',
        background: 'var(--ifm-color-primary)',
        color: 'white',
        cursor: 'pointer',
        fontSize: 14,
        fontWeight: 500,
      }}
    >
      Sign In
    </button>
  );
}

export default function ContentWrapper(props: Props): React.ReactElement {
  return (
    <div style={{ display: 'flex', alignItems: 'center', width: '100%' }}>
      <div style={{ flex: 1 }}>
        <Content {...props} />
      </div>
      <AuthButton />
    </div>
  );
}
