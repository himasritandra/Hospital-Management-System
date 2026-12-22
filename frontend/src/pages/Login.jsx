import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../AuthContext';

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ username: '', password: '' });
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

 const handleSubmit = async (e) => {
  e.preventDefault();
  setError('');
  setSubmitting(true);

  try {
    const username = form.username.trim();

    await login(username, form.password);

    alert('Login successful!');
    navigate('/dashboard', { replace: true });

  } catch (err) {
    console.log('Login status:', err.response?.status);
    console.log('Login response:', err.response?.data);

    setError(
      err.response?.data?.error ||
      'Invalid username or password. Please try again.'
    );
  } finally {
    setSubmitting(false);
  }

  };

  return (
    <div className="page">
      <div className="card">
        <h1>Hospital Management System</h1>
        <h2>Login</h2>
        {error && <p className="error">{error}</p>}
        <form onSubmit={handleSubmit}>
          <label>Username</label>
          <input
            name="username"
            value={form.username}
            onChange={handleChange}
            required
          />
          <label>Password</label>
          <input
            type="password"
            name="password"
            value={form.password}
            onChange={handleChange}
            required
          />
          <button type="submit" disabled={submitting}>
            {submitting ? 'Logging in...' : 'Login'}
          </button>
        </form>
        <p className="link">
          New patient? <Link to="/register">Create an account</Link>
        </p>
      </div>
    </div>
  );
}