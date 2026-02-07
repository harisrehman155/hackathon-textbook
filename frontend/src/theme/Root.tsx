import React from 'react';
import { AuthProvider, AuthModal } from '../components/AuthProvider';
import ChatBot from '../components/ChatBot';

export default function Root({ children }: { children: React.ReactNode }): React.ReactElement {
  return (
    <AuthProvider>
      {children}
      <ChatBot />
      <AuthModal />
    </AuthProvider>
  );
}
