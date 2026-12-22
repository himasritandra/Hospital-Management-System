import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../AuthContext';

const BLOOD_GROUPS = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'];

const initialForm = {
  first_name: '',
  last_name: '',
  username: '',
  email: '',
  phone: '',
  date_of_birth: '',
  gender: '',
  blood_group: '',
  address: '',
  password: '',
  confirm: '',
};

const todayStr = new Date().toISOString().split('T')[0];

function validateField(name, value, form) {
  const v = value.trim();
  switch (name) {
    case 'first_name':
      if (!v) return 'First name is required.';
      if (!/^[A-Za-z][A-Za-z\s.'-]{1,}$/.test(v))
        return 'Use letters only (at least 2 characters).';
      return '';
    case 'last_name':
      if (!v) return 'Last name is required.';
      if (!/^[A-Za-z][A-Za-z\s.'-]*$/.test(v)) return 'Use letters only.';
      return '';
    case 'username':
      if (!v) return 'Username is required.';
      if (!/^[A-Za-z0-9_]{4,20}$/.test(v))
        return 'Use 4 to 20 letters, numbers or underscores.';
      return '';
    case 'email':
      if (!v) return 'Email is required.';
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) return 'Enter a valid email address.';
      return '';
    case 'phone':
      if (!v) return 'Phone number is required.';
      if (!/^[6-9]\d{9}$/.test(v))
        return 'Enter a valid 10-digit mobile number.';
      return '';
    case 'date_of_birth': {
      if (!value) return '';
      if (value > todayStr) return 'Date of birth cannot be in the future.';
      const year = Number(value.split('-')[0]);
      if (year < 1900) return 'Enter a valid date of birth.';
      return '';
    }
    case 'address':
      if (value.length > 250) return 'Address must be 250 characters or less.';
      return '';
    case 'password':
      if (!value) return 'Password is required.';
      if (value.length < 6) return 'Password must be at least 6 characters.';
      if (!/[A-Za-z]/.test(value) || !/\d/.test(value))
        return 'Include at least one letter and one number.';
      return '';
    case 'confirm':
      if (!value) return 'Please confirm your password.';
      if (value !== form.password) return 'Passwords do not match.';
      return '';
    default:
      return '';
  }
}

function validateAll(form) {
  const errors = {};
  Object.keys(form).forEach((name) => {
    const message = validateField(name, form[name], form);
    if (message) errors[name] = message;
  });
  return errors;
}

function Field({ label, name, required, error, full, children }) {
  return (
    <div className={`field ${full ? 'full' : ''}`}>
      <label htmlFor={name}>
        {label}
        {required && <span className="req"> *</span>}
      </label>
      {children}
      {error && <small className="field-error">{error}</small>}
    </div>
  );
}

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState(initialForm);
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [successMessage, setSuccessMessage] = useState('');

  const handleChange = (e) => {
    const { name, value } = e.target;
    const updated = { ...form, [name]: value };
    setForm(updated);

    const next = { ...errors };
    if (errors[name]) {
      next[name] = validateField(name, value, updated);
    }
    if (name === 'password' && errors.confirm) {
      next.confirm = validateField('confirm', updated.confirm, updated);
    }
    setErrors(next);
  };

  const handleBlur = (e) => {
    const { name, value } = e.target;
    setErrors({ ...errors, [name]: validateField(name, value, form) });
  };

 
const handleSubmit = async (e) => {
  e.preventDefault();
  setFormError('');
  setSuccessMessage('');

  const found = validateAll(form);
  setErrors(found);

  if (Object.keys(found).length > 0) {
    setFormError('Please fix the highlighted fields.');
    return;
  }

  setSubmitting(true);

  try {
    const { confirm, ...rest } = form;

    const payload = {
      ...rest,
      first_name: rest.first_name.trim(),
      last_name: rest.last_name.trim(),
      username: rest.username.trim(),
      email: rest.email.trim(),
      phone: rest.phone.trim(),
      address: rest.address.trim(),
      date_of_birth: rest.date_of_birth || null,
    };

    await register(payload);

    setForm(initialForm);
    setErrors({});
    setFormError('');
    setSuccessMessage('Account created successfully! Please log in.');

  } catch (err) {
    if (!err.response) {
      setFormError(
        'Cannot connect to the server. Make sure the backend is running.'
      );
    } else if (err.response.status === 400) {
      const data = err.response.data;
      const serverErrors = {};
      const generalErrors = [];

      Object.entries(data).forEach(([key, value]) => {
        const message = Array.isArray(value)
          ? value.join(' ')
          : typeof value === 'string'
            ? value
            : JSON.stringify(value);

        if (key in initialForm) {
          serverErrors[key] = message;
        } else {
          generalErrors.push(message);
        }
      });

      setErrors((prev) => ({ ...prev, ...serverErrors }));

      if (generalErrors.length > 0) {
        setFormError(generalErrors.join(' '));
      } else if (Object.keys(serverErrors).length > 0) {
        setFormError('');
      } else {
        setFormError('Registration failed. Please check your details.');
      }
    } else if (err.response.status === 403) {
      setFormError(
        'Request was blocked (403). Refresh the page and try again.'
      );
    } else {
      setFormError('Registration failed. Please try again.');
    }
  } finally {
    setSubmitting(false);
  }
};


  const cls = (name) => (errors[name] ? 'invalid' : '');

  return (
    <div className="page">
      <div className="card wide">
        <h1>Hospital Management System</h1>
        <h2>Patient Registration</h2>
        {successMessage && (
  <p className="success-message">{successMessage}</p>
)}

{formError && <p className="error">{formError}</p>}

        <form onSubmit={handleSubmit} noValidate>
          <div className="form-grid">
            <Field label="First name" name="first_name" required error={errors.first_name}>
              <input
                id="first_name"
                name="first_name"
                value={form.first_name}
                onChange={handleChange}
                onBlur={handleBlur}
                className={cls('first_name')}
              />
            </Field>

            <Field label="Last name" name="last_name" required error={errors.last_name}>
              <input
                id="last_name"
                name="last_name"
                value={form.last_name}
                onChange={handleChange}
                onBlur={handleBlur}
                className={cls('last_name')}
              />
            </Field>

            <Field label="Username" name="username" required error={errors.username}>
              <input
                id="username"
                name="username"
                value={form.username}
                onChange={handleChange}
                onBlur={handleBlur}
                autoComplete="off"
                className={cls('username')}
              />
            </Field>

            <Field label="Email" name="email" required error={errors.email}>
              <input
                id="email"
                type="email"
                name="email"
                value={form.email}
                onChange={handleChange}
                onBlur={handleBlur}
                className={cls('email')}
              />
            </Field>

            <Field label="Phone" name="phone" required error={errors.phone}>
              <input
                id="phone"
                name="phone"
                inputMode="numeric"
                maxLength={10}
                value={form.phone}
                onChange={handleChange}
                onBlur={handleBlur}
                className={cls('phone')}
              />
            </Field>

            <Field label="Date of Birth" name="date_of_birth" error={errors.date_of_birth}>
              <input
                id="date_of_birth"
                type="date"
                name="date_of_birth"
                max={todayStr}
                value={form.date_of_birth}
                onChange={handleChange}
                onBlur={handleBlur}
                className={cls('date_of_birth')}
              />
            </Field>

            <Field label="Gender" name="gender" error={errors.gender}>
              <select
                id="gender"
                name="gender"
                value={form.gender}
                onChange={handleChange}
                className={cls('gender')}
              >
                <option value="">Select gender</option>
                <option value="male">Male</option>
                <option value="female">Female</option>
                <option value="other">Other</option>
              </select>
            </Field>

            <Field label="Blood Group" name="blood_group" error={errors.blood_group}>
              <select
                id="blood_group"
                name="blood_group"
                value={form.blood_group}
                onChange={handleChange}
                className={cls('blood_group')}
              >
                <option value="">Select blood group</option>
                {BLOOD_GROUPS.map((g) => (
                  <option key={g} value={g}>
                    {g}
                  </option>
                ))}
              </select>
            </Field>

            <Field label="Address" name="address" full error={errors.address}>
              <textarea
                id="address"
                name="address"
                rows={3}
                value={form.address}
                onChange={handleChange}
                onBlur={handleBlur}
                className={cls('address')}
              />
            </Field>

            <Field label="Password" name="password" required error={errors.password}>
              <input
                id="password"
                type="password"
                name="password"
                value={form.password}
                onChange={handleChange}
                onBlur={handleBlur}
                autoComplete="new-password"
                className={cls('password')}
              />
            </Field>

            <Field label="Confirm password" name="confirm" required error={errors.confirm}>
              <input
                id="confirm"
                type="password"
                name="confirm"
                value={form.confirm}
                onChange={handleChange}
                onBlur={handleBlur}
                autoComplete="new-password"
                className={cls('confirm')}
              />
            </Field>
          </div>

          <button type="submit" disabled={submitting}>
            {submitting ? 'Creating account...' : 'Register'}
          </button>
        </form>

        <p className="link">
          Already registered? <Link to="/login">Login</Link>
        </p>
      </div>
    </div>
  );
}