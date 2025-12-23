import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const Navbar = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <nav className="bg-blue-600 text-white shadow-lg">
      <div className="container mx-auto px-4">
        <div className="flex justify-between items-center h-16">
          <Link to="/" className="text-xl font-bold">
            Event Enrollment
          </Link>
          
          <div className="flex items-center space-x-4">
            {user ? (
              <>
                <Link to="/" className="hover:text-blue-200">
                  Events
                </Link>
                <Link to="/my-enrollments" className="hover:text-blue-200">
                  My Enrollments
                </Link>
                {user.isAdmin && (
                  <>
                    <Link to="/admin/events" className="hover:text-blue-200">
                      Manage Events
                    </Link>
                    <Link to="/admin/approvals" className="hover:text-blue-200">
                      Approvals
                    </Link>
                  </>
                )}
                <span className="text-blue-200">
                  {user.email} {user.isAdmin && '(Admin)'}
                </span>
                <button
                  onClick={handleLogout}
                  className="bg-blue-700 hover:bg-blue-800 px-4 py-2 rounded"
                >
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link to="/login" className="hover:text-blue-200">
                  Login
                </Link>
                <Link to="/register" className="hover:text-blue-200">
                  Register
                </Link>
              </>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
