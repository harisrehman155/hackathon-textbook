import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';

const AUTH_URL = process.env.NODE_ENV === 'development'
  ? 'http://localhost:3001'
  : 'https://hackathon-textbook-auth.vercel.app';

interface User {
  id: string;
  email: string;
  name: string;
  software_background: string;
  hardware_background: string;
}

interface AuthContextType {
  user: User | null;
  loading: boolean;
  signIn: (email: string, password: string) => Promise<void>;
  signUp: (data: SignUpData) => Promise<void>;
  signOut: () => Promise<void>;
  showAuthModal: boolean;
  setShowAuthModal: (show: boolean) => void;
}

interface SignUpData {
  email: string;
  password: string;
  name: string;
  software_background: string;
  hardware_background: string;
}

const AuthContext = createContext<AuthContextType>({
  user: null,
  loading: true,
  signIn: async () => {},
  signUp: async () => {},
  signOut: async () => {},
  showAuthModal: false,
  setShowAuthModal: () => {},
});

export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }: { children: React.ReactNode }): React.ReactElement {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [showAuthModal, setShowAuthModal] = useState(false);

  const checkSession = useCallback(async () => {
    try {
      const token = localStorage.getItem('auth_token');
      if (!token) {
        setLoading(false);
        return;
      }
      const res = await fetch(`${AUTH_URL}/api/auth/session`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (res.ok) {
        const data = await res.json();
        if (data.user) setUser(data.user);
      } else {
        localStorage.removeItem('auth_token');
      }
    } catch {
      // Auth server not available
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    checkSession();
  }, [checkSession]);

  const signIn = async (email: string, password: string) => {
    const res = await fetch(`${AUTH_URL}/api/auth/signin`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });
    if (!res.ok) throw new Error('Sign in failed');
    const data = await res.json();
    localStorage.setItem('auth_token', data.token);
    setUser(data.user);
    setShowAuthModal(false);
  };

  const signUp = async (data: SignUpData) => {
    const res = await fetch(`${AUTH_URL}/api/auth/signup`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error('Sign up failed');
    const result = await res.json();
    localStorage.setItem('auth_token', result.token);
    setUser(result.user);
    setShowAuthModal(false);
  };

  const signOut = async () => {
    localStorage.removeItem('auth_token');
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, signIn, signUp, signOut, showAuthModal, setShowAuthModal }}>
      {children}
    </AuthContext.Provider>
  );
}

export function AuthModal(): React.ReactElement | null {
  const { showAuthModal, setShowAuthModal, signIn, signUp } = useAuth();
  const [isSignUp, setIsSignUp] = useState(false);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [softwareBg, setSoftwareBg] = useState('beginner');
  const [hardwareBg, setHardwareBg] = useState('beginner');
  const [error, setError] = useState('');

  if (!showAuthModal) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      if (isSignUp) {
        await signUp({
          email,
          password,
          name,
          software_background: softwareBg,
          hardware_background: hardwareBg,
        });
      } else {
        await signIn(email, password);
      }
    } catch {
      setError(isSignUp ? 'Sign up failed. Try again.' : 'Invalid email or password.');
    }
  };

  return (
    <div className="auth-modal-overlay" onClick={() => setShowAuthModal(false)}>
      <div className="auth-modal" onClick={e => e.stopPropagation()}>
        <h2>{isSignUp ? 'Create Account' : 'Sign In'}</h2>
        {error && <p style={{ color: 'red', fontSize: 14 }}>{error}</p>}
        <form onSubmit={handleSubmit}>
          {isSignUp && (
            <input
              type="text"
              placeholder="Full Name"
              value={name}
              onChange={e => setName(e.target.value)}
              required
            />
          )}
          <input
            type="email"
            placeholder="Email"
            value={email}
            onChange={e => setEmail(e.target.value)}
            required
          />
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={e => setPassword(e.target.value)}
            required
            minLength={6}
          />
          {isSignUp && (
            <>
              <label style={{ fontSize: 14, marginBottom: 4, display: 'block' }}>
                Software Background
              </label>
              <select value={softwareBg} onChange={e => setSoftwareBg(e.target.value)}>
                <option value="beginner">Beginner - Little to no programming experience</option>
                <option value="intermediate">Intermediate - Comfortable with Python/JS</option>
                <option value="advanced">Advanced - Professional software developer</option>
              </select>

              <label style={{ fontSize: 14, marginBottom: 4, display: 'block' }}>
                Hardware/Robotics Background
              </label>
              <select value={hardwareBg} onChange={e => setHardwareBg(e.target.value)}>
                <option value="beginner">Beginner - No robotics experience</option>
                <option value="intermediate">Intermediate - Some Arduino/RPi projects</option>
                <option value="advanced">Advanced - Professional robotics experience</option>
              </select>
            </>
          )}
          <button type="submit">
            {isSignUp ? 'Create Account' : 'Sign In'}
          </button>
        </form>
        <div className="auth-switch">
          {isSignUp ? (
            <span>Already have an account? <a onClick={() => setIsSignUp(false)}>Sign In</a></span>
          ) : (
            <span>Don't have an account? <a onClick={() => setIsSignUp(true)}>Sign Up</a></span>
          )}
        </div>
      </div>
    </div>
  );
}
