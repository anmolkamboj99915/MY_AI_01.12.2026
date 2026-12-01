import React from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import '../styles/Navbar.css';

const Navbar = () => {
  const { isAuthenticated, logout } = useAuth();

  return (
    <nav className="navbar">
      <div className="navbar-container">
        <Link to="/" className="navbar-brand">
          BlogSite
        </Link>
        <div className="navbar-links">
          {isAuthenticated ? (
            <>
              <Link to="/posts" className="navbar-link">
                Posts
              </Link>
              <Link to="/create-post" className="navbar-link">
                Create Post
              </Link>
              <button onClick={logout} className="navbar-link logout-button">
                Logout
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="navbar-link">
                Login
              </Link>
              <Link to="/register" className="navbar-link">
                Register
              </Link>
            </>
          )}
        </div>
      </div>
    </nav>
  );
};

export default Navbar;