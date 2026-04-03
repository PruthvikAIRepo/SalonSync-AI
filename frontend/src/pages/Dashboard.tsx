import { BarChart3, Users, Megaphone, TrendingUp, MessageCircle, Target } from 'lucide-react'

const stats = [
  { name: 'Active Campaigns', value: '4', change: '+2 this week', icon: Megaphone, color: 'bg-blue-500' },
  { name: 'Total Leads', value: '127', change: '+23 this week', icon: Users, color: 'bg-green-500' },
  { name: 'Conversion Rate', value: '18.4%', change: '+3.2%', icon: Target, color: 'bg-brand-500' },
  { name: 'AI Responses', value: '342', change: 'This month', icon: MessageCircle, color: 'bg-purple-500' },
]

const recentLeads = [
  { name: 'Priya Sharma', action: 'Messaged about highlights', score: 18, status: 'qualified', time: '5m ago' },
  { name: 'Rahul Patel', action: 'Commented on reel', score: 8, status: 'engaged', time: '12m ago' },
  { name: 'Anita Kumar', action: 'Booked appointment', score: 25, status: 'converted', time: '1h ago' },
  { name: 'Vikram Singh', action: 'Liked promotion post', score: 3, status: 'new', time: '2h ago' },
  { name: 'Neha Gupta', action: 'Asked about pricing', score: 15, status: 'qualified', time: '3h ago' },
]

const statusColors: Record<string, string> = {
  new: 'bg-gray-100 text-gray-700',
  engaged: 'bg-blue-100 text-blue-700',
  qualified: 'bg-yellow-100 text-yellow-700',
  converted: 'bg-green-100 text-green-700',
}

export default function Dashboard() {
  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-500 mt-1">Welcome back! Here's what's happening with your campaigns.</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {stats.map((stat) => (
          <div key={stat.name} className="bg-white rounded-xl border border-gray-200 p-6">
            <div className="flex items-center justify-between mb-4">
              <div className={`${stat.color} p-2.5 rounded-lg`}>
                <stat.icon className="w-5 h-5 text-white" />
              </div>
              <TrendingUp className="w-4 h-4 text-green-500" />
            </div>
            <p className="text-2xl font-bold text-gray-900">{stat.value}</p>
            <p className="text-sm text-gray-500 mt-1">{stat.name}</p>
            <p className="text-xs text-green-600 mt-2">{stat.change}</p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Leads */}
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-lg font-semibold text-gray-900">Recent Leads</h2>
            <a href="/leads" className="text-sm text-brand-600 hover:text-brand-700">View all</a>
          </div>
          <div className="space-y-4">
            {recentLeads.map((lead, i) => (
              <div key={i} className="flex items-center justify-between py-3 border-b border-gray-100 last:border-0">
                <div className="flex items-center gap-3">
                  <div className="w-9 h-9 rounded-full bg-brand-100 flex items-center justify-center text-brand-700 font-medium text-sm">
                    {lead.name.charAt(0)}
                  </div>
                  <div>
                    <p className="text-sm font-medium text-gray-900">{lead.name}</p>
                    <p className="text-xs text-gray-500">{lead.action}</p>
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-sm font-medium text-gray-700">Score: {lead.score}</span>
                  <span className={`text-xs px-2 py-1 rounded-full font-medium ${statusColors[lead.status]}`}>
                    {lead.status}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Campaign Performance */}
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-lg font-semibold text-gray-900">Campaign Performance</h2>
            <a href="/analytics" className="text-sm text-brand-600 hover:text-brand-700">Details</a>
          </div>
          <div className="space-y-4">
            {[
              { name: 'Summer Highlights Promo', reach: '12.4K', leads: 45, conversions: 12, rate: '26.7%' },
              { name: 'Bridal Package Launch', reach: '8.2K', leads: 32, conversions: 8, rate: '25.0%' },
              { name: 'Weekend Discount Story', reach: '5.1K', leads: 28, conversions: 4, rate: '14.3%' },
              { name: 'Hair Care Tips Series', reach: '15.7K', leads: 22, conversions: 3, rate: '13.6%' },
            ].map((campaign, i) => (
              <div key={i} className="p-4 bg-gray-50 rounded-lg">
                <div className="flex items-center justify-between mb-2">
                  <p className="text-sm font-medium text-gray-900">{campaign.name}</p>
                  <span className="text-xs font-medium text-green-600">{campaign.rate} conv.</span>
                </div>
                <div className="flex items-center gap-4 text-xs text-gray-500">
                  <span>Reach: {campaign.reach}</span>
                  <span>Leads: {campaign.leads}</span>
                  <span>Conversions: {campaign.conversions}</span>
                </div>
                <div className="mt-2 w-full bg-gray-200 rounded-full h-1.5">
                  <div
                    className="bg-brand-500 h-1.5 rounded-full"
                    style={{ width: campaign.rate }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
