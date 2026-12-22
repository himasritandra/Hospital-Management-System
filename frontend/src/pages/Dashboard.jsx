
import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../AuthContext';
import api from '../api';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer
} from 'recharts';

export default function Dashboard() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [activeSection, setActiveSection] = useState('Dashboard');
  const [doctors, setDoctors] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showProfileMenu, setShowProfileMenu] = useState(false);
  
  const chartData = departments.map((department) => ({
  department: department.name,
  doctors: doctors.filter(
    (doctor) => doctor.department === department.id
  ).length
}));

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [doctorRes, departmentRes] = await Promise.all([
          api.get('/doctors/'),
          api.get('/departments/')
        ]);

        setDoctors(doctorRes.data);
        setDepartments(departmentRes.data);
      } catch (err) {
        setError('Unable to load hospital information.');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const handleLogout = async () => {
    try {
      await logout();
      navigate('/login');
    } catch {
      setError('Logout failed. Please try again.');
    }
  };

  const menuItems = [
    'Dashboard',
    'Doctors',
    'Departments',
    'Appointments',
  ];

  const renderContent = () => {
    switch (activeSection) {
      case 'Dashboard':
        return (
          <>
            <h1>Welcome, {user.first_name || user.username}!</h1>
            <p>Welcome to your patient dashboard.</p>

            <div className="stats-container">
              <div className="stat-card">
                <h3>Total Doctors</h3>
                <h2>{doctors.length}</h2>
              </div>

              <div className="stat-card">
                <h3>Total Departments</h3>
                <h2>{departments.length}</h2>
              </div>
            </div>
            <div className="chart-card">
  <h2>Doctors by Department</h2>

  <ResponsiveContainer width="100%" height={300}>
    <BarChart data={chartData}>
      <CartesianGrid strokeDasharray="3 3" />
      <XAxis dataKey="department" />
      <YAxis allowDecimals={false} />
      <Tooltip />
      <Bar dataKey="doctors" fill="#0b5ed7" />
    </BarChart>
  </ResponsiveContainer>
</div>

          </>
        );

      case 'Doctors':
        return (
          <>
            <h1>Our Doctors</h1>

            <div className="doctor-list">
              {doctors.map((doctor) => (
                <div className="doctor-card" key={doctor.id}>
                  <h3>{doctor.name}</h3>
                  <p>Department: {doctor.department_name}</p>
                  <p>Experience: {doctor.experience} years</p>
                  <p>Consultation Fees: ₹{doctor.fees}</p>
                </div>
              ))}
            </div>

            {doctors.length === 0 && <p>No doctors available.</p>}
          </>
        );

      case 'Departments':
        return (
          <>
            <h1>Departments</h1>

            <div className="department-list">
              {departments.map((department) => (
                <div className="department-card" key={department.id}>
                  <h3>{department.name}</h3>
                </div>
              ))}
            </div>

            {departments.length === 0 && (
              <p>No departments available.</p>
            )}
          </>
        );

      case 'Appointments':
        return (
          <>
            <h1>My Appointments</h1>
            <p>Appointment history and booking will be connected here.</p>
          </>
        );

      case 'My Profile':
        return (
          <>
            <h1>My Profile</h1>

            <div className="profile-card">
              <p><strong>Name:</strong> {user.first_name} {user.last_name}</p>
              <p><strong>Username:</strong> {user.username}</p>
              <p><strong>Email:</strong> {user.email}</p>
              <p><strong>Role:</strong> {user.role}</p>
            </div>
          </>
        );

      default:
        return null;
    }
  };

  return (
    <div className="dashboard-layout">

      <aside className="sidebar">
  <h2>Hospital Care</h2>

  <p className="sidebar-label">PATIENT MENU</p>

  <nav>
    {menuItems.map((item) => (
      <button
        key={item}
        className={`menu-item ${activeSection === item ? 'active' : ''}`}
        onClick={() => setActiveSection(item)}
      >
        {item}
      </button>
    ))}
  </nav>

  
</aside>

      <main className="main-content">
        <header className="top-header">
  <h2>{activeSection}</h2>

  <div className="header-profile">
    <button
      className="header-profile-button"
      onClick={() => setShowProfileMenu(!showProfileMenu)}
    >
      <span className="header-avatar">
        {(user?.first_name || user?.username || 'U').charAt(0).toUpperCase()}
      </span>

      <span>{user?.first_name || user?.username}</span>

    </button>

   {showProfileMenu && (
  <div className="header-profile-popup">
    <button
      onClick={() => {
        setActiveSection('My Profile');
        setShowProfileMenu(false);
      }}
    >
      My Account
    </button>

    <button
      onClick={() => {
        setActiveSection('Change Password');
        setShowProfileMenu(false);
      }}
    >
      Change Password
    </button>

    <button className="popup-logout" onClick={handleLogout}>
      Logout
    </button>
  </div>
    )}
  </div>
</header>

        <section className="content-area">
          {loading ? (
            <p>Loading hospital information...</p>
          ) : (
            <>
              {error && <p className="error">{error}</p>}
              {renderContent()}
            </>
          )}
        </section>
      </main>

    </div>
  );
}
