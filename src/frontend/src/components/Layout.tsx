import { Link, useLocation } from 'react-router-dom';
import { LayoutDashboard, Target, FileText, GraduationCap, Users, LogOut } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import './Layout.css';

const navItems = [
  { path: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { path: '/campaigns', icon: Target, label: 'Campaigns' },
  { path: '/templates', icon: FileText, label: 'Templates' },
  { path: '/training', icon: GraduationCap, label: 'Training' },
  { path: '/users', icon: Users, label: 'Users' },
];

export default function Layout({ children }: { children: React.ReactNode }) {
  const location = useLocation();
  const { user, logout } = useAuth();

  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="logo">
          <Target className="logo-icon" />
          <span>PhishSim</span>
        </div>
        
        <nav className="nav">
          {navItems.map((item) => (
            <Link
              key={item.path}
              to={item.path}
              className={`nav-item ${location.pathname === item.path ? 'active' : ''}`}
            >
              <item.icon size={20} />
              <span>{item.label}</span>
            </Link>
          ))}
        </nav>

        <div className="sidebar-footer">
          <div className="user-info">
            <span className="user-name">{user?.name}</span>
            <span className="user-role">{user?.role}</span>
          </div>
          <button onClick={logout} className="logout-btn">
            <LogOut size={18} />
          </button>
        </div>
      </aside>

      <main className="main-content">
        <header className="header">
          <h1 className="page-title">
            {navItems.find(i => i.path === location.pathname)?.label || 'Dashboard'}
          </h1>
        </header>
        <div className="content">{children}</div>
      </main>
    </div>
  );
}
