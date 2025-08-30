import React, { useState } from 'react';
import { signUpWithEmail, loginWithEmail, loginWithOAuth } from './supabaseClient';

export default function AuthForm() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [mode, setMode] = useState('login');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [jurisdiction, setJurisdiction] = useState('SG');
  const [success, setSuccess] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setSuccess('');
    try {
      if (mode === 'signup') {
        const user = await signUpWithEmail(email, password, jurisdiction);
        if (!user) setError('Signup failed');
        else setSuccess('Signup successful! Please check your email for confirmation.');
      } else {
        const session = await loginWithEmail(email, password);
        if (!session) setError('Login failed');
        else setSuccess('Login successful!');
      }
    } catch (err) {
      setError('Something went wrong');
    }
    setLoading(false);
  };

  const handleOAuth = async (provider) => {
    setLoading(true);
    setError('');
    setSuccess('');
    try {
      await loginWithOAuth(provider);
      // Supabase will redirect to provider login
    } catch (err) {
      setError('OAuth login failed');
    }
    setLoading(false);
  };

  return (
    <div className="max-w-md mx-auto mt-10 p-6 border rounded shadow">
      <h2 className="text-xl font-bold mb-4">{mode === 'signup' ? 'Sign Up' : 'Login'}</h2>
      <form onSubmit={handleSubmit} className="space-y-4">
        <input
          type="email"
          placeholder="Email"
          className="w-full p-2 border rounded"
          value={email}
          onChange={e => setEmail(e.target.value)}
          required
        />
        <input
          type="password"
          placeholder="Password"
          className="w-full p-2 border rounded"
          value={password}
          onChange={e => setPassword(e.target.value)}
          required
        />
        {mode === 'signup' && (
          <select
            className="w-full p-2 border rounded"
            value={jurisdiction}
            onChange={e => setJurisdiction(e.target.value)}
          >
            <option value="SG">Singapore</option>
            <option value="US">United States</option>
            <option value="UK">United Kingdom</option>
            <option value="FR">France</option>
            {/* Add more jurisdictions as needed */}
          </select>
        )}
        <button
          type="submit"
          className="w-full bg-blue-600 text-white py-2 rounded"
          disabled={loading}
        >
          {loading ? 'Processing...' : mode === 'signup' ? 'Sign Up' : 'Login'}
        </button>
      </form>
      <div className="flex justify-between mt-4">
        <button
          className="text-sm text-blue-500 underline"
          onClick={() => setMode(mode === 'signup' ? 'login' : 'signup')}
        >
          {mode === 'signup' ? 'Already have an account? Login' : "Don't have an account? Sign Up"}
        </button>
      </div>
      <div className="mt-6">
        <button
          className="w-full bg-red-500 text-white py-2 rounded mb-2"
          onClick={() => handleOAuth('google')}
          disabled={loading}
        >
          Continue with Google
        </button>
        <button
          className="w-full bg-gray-800 text-white py-2 rounded"
          onClick={() => handleOAuth('github')}
          disabled={loading}
        >
          Continue with GitHub
        </button>
      </div>
      {error && <div className="mt-4 text-red-600">{error}</div>}
      {success && <div className="mt-4 text-green-600">{success}</div>}
    </div>
  );
}