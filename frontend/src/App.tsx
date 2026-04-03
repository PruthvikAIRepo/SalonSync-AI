import { Routes, Route, NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  Megaphone,
  CalendarDays,
  Users,
  BarChart3,
  Settings,
  Sparkles,
} from 'lucide-react'
import Dashboard from './pages/Dashboard'
import Campaigns from './pages/Campaigns'
import ContentCalendar from './pages/ContentCalendar'
import Leads from './pages/Leads'
import Analytics from './pages/Analytics'
import SettingsPage from './pages/Settings'

const navigation = [
  { name: 'Dashboard', href: '/', icon: LayoutDashboard },
  { name: 'Campaigns', href: '/campaigns', icon: Megaphone },
  { name: 'Content Calendar', href: '/content', icon: CalendarDays },
  { name: 'Leads', href: '/leads', icon: Users },
  { name: 'Analytics', href: '/analytics', icon: BarChart3 },
  { name: 'Settings', href: '/settings', icon: Settings },
]

export default function App() {
  return (
    <div className="flex h-screen">
      {/* Sidebar */}
      <aside className="w-64 bg-white border-r border-gray-200 flex flex-col">
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center gap-2">
            <Sparkles className="w-8 h-8 text-brand-500" />
            <div>
              <h1 className="font-bold text-lg text-gray-900">SalonSync AI</h1>
              <p className="text-xs text-gray-500">Facebook Automation</p>
            </div>
          </div>
        </div>

        <nav className="flex-1 p-4 space-y-1">
          {navigation.map((item) => (
            <NavLink
              key={item.name}
              to={item.href}
              end={item.href === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-brand-50 text-brand-700'
                    : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
                }`
              }
            >
              <item.icon className="w-5 h-5" />
              {item.name}
            </NavLink>
          ))}
        </nav>

        <div className="p-4 border-t border-gray-200">
          <div className="flex items-center gap-3 px-3 py-2">
            <div className="w-8 h-8 rounded-full bg-brand-500 flex items-center justify-center text-white text-sm font-medium">
              S
            </div>
            <div>
              <p className="text-sm font-medium text-gray-900">Style Studio</p>
              <p className="text-xs text-gray-500">Hair Salon</p>
            </div>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-auto">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/campaigns" element={<Campaigns />} />
          <Route path="/content" element={<ContentCalendar />} />
          <Route path="/leads" element={<Leads />} />
          <Route path="/analytics" element={<Analytics />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Routes>
      </main>
    </div>
  )
}
