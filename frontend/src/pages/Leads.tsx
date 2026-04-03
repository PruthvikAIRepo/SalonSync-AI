import { useState } from 'react'
import { Search, Filter, Send, UserCheck, MessageCircle, TrendingUp } from 'lucide-react'

interface Lead {
  id: string
  name: string
  status: 'new' | 'engaged' | 'qualified' | 'offer_sent' | 'converted' | 'lost'
  score: number
  campaign: string
  lastAction: string
  lastInteraction: string
  email: string | null
  phone: string | null
}

const leads: Lead[] = [
  { id: '1', name: 'Priya Sharma', status: 'qualified', score: 18, campaign: 'Summer Highlights', lastAction: 'Asked about pricing via DM', lastInteraction: '5 min ago', email: 'priya@email.com', phone: null },
  { id: '2', name: 'Anita Kumar', status: 'converted', score: 25, campaign: 'Bridal Package', lastAction: 'Booked bridal consultation', lastInteraction: '1 hour ago', email: 'anita@email.com', phone: '+91 98765 43210' },
  { id: '3', name: 'Rahul Patel', status: 'engaged', score: 8, campaign: 'Hair Care Tips', lastAction: 'Commented on reel', lastInteraction: '12 min ago', email: null, phone: null },
  { id: '4', name: 'Neha Gupta', status: 'offer_sent', score: 15, campaign: 'Summer Highlights', lastAction: 'Received 20% OFF offer', lastInteraction: '30 min ago', email: null, phone: null },
  { id: '5', name: 'Vikram Singh', status: 'new', score: 3, campaign: 'Weekend Sale', lastAction: 'Liked promotion post', lastInteraction: '2 hours ago', email: null, phone: null },
  { id: '6', name: 'Kavita Reddy', status: 'qualified', score: 20, campaign: 'Bridal Package', lastAction: 'Messaged asking about packages', lastInteraction: '45 min ago', email: null, phone: null },
  { id: '7', name: 'Amit Joshi', status: 'engaged', score: 10, campaign: 'Hair Care Tips', lastAction: 'Shared post to story', lastInteraction: '3 hours ago', email: null, phone: null },
]

const statusColors: Record<string, { bg: string; text: string }> = {
  new: { bg: 'bg-gray-100', text: 'text-gray-700' },
  engaged: { bg: 'bg-blue-100', text: 'text-blue-700' },
  qualified: { bg: 'bg-yellow-100', text: 'text-yellow-700' },
  offer_sent: { bg: 'bg-purple-100', text: 'text-purple-700' },
  converted: { bg: 'bg-green-100', text: 'text-green-700' },
  lost: { bg: 'bg-red-100', text: 'text-red-700' },
}

export default function Leads() {
  const [filterStatus, setFilterStatus] = useState<string>('all')

  const filtered = filterStatus === 'all' ? leads : leads.filter(l => l.status === filterStatus)

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Lead Management</h1>
          <p className="text-gray-500 mt-1">Track and convert leads from your campaign interactions.</p>
        </div>
      </div>

      {/* Funnel Summary */}
      <div className="grid grid-cols-5 gap-4 mb-8">
        {[
          { label: 'New', count: 1, color: 'border-gray-300' },
          { label: 'Engaged', count: 2, color: 'border-blue-400' },
          { label: 'Qualified', count: 2, color: 'border-yellow-400' },
          { label: 'Offer Sent', count: 1, color: 'border-purple-400' },
          { label: 'Converted', count: 1, color: 'border-green-400' },
        ].map((stage) => (
          <div key={stage.label} className={`bg-white rounded-xl border-2 ${stage.color} p-4 text-center`}>
            <p className="text-2xl font-bold text-gray-900">{stage.count}</p>
            <p className="text-sm text-gray-500">{stage.label}</p>
          </div>
        ))}
      </div>

      {/* Filters */}
      <div className="flex items-center gap-4 mb-6">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            placeholder="Search leads..."
            className="w-full pl-10 pr-4 py-2.5 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-brand-500 focus:border-transparent"
          />
        </div>
        <div className="flex gap-2">
          {['all', 'new', 'engaged', 'qualified', 'offer_sent', 'converted'].map((status) => (
            <button
              key={status}
              onClick={() => setFilterStatus(status)}
              className={`px-3 py-2 text-xs font-medium rounded-lg capitalize transition-colors ${
                filterStatus === status
                  ? 'bg-brand-500 text-white'
                  : 'bg-white border border-gray-200 text-gray-600 hover:bg-gray-50'
              }`}
            >
              {status === 'all' ? 'All' : status.replace('_', ' ')}
            </button>
          ))}
        </div>
      </div>

      {/* Leads Table */}
      <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-50 border-b border-gray-200">
            <tr>
              <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">Lead</th>
              <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">Campaign</th>
              <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">Score</th>
              <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">Status</th>
              <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">Last Action</th>
              <th className="text-right px-6 py-3 text-xs font-medium text-gray-500 uppercase">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {filtered.map((lead) => {
              const statusStyle = statusColors[lead.status]
              return (
                <tr key={lead.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4">
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 rounded-full bg-brand-100 flex items-center justify-center text-brand-700 font-medium text-sm">
                        {lead.name.charAt(0)}
                      </div>
                      <div>
                        <p className="text-sm font-medium text-gray-900">{lead.name}</p>
                        <p className="text-xs text-gray-500">{lead.lastInteraction}</p>
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-600">{lead.campaign}</td>
                  <td className="px-6 py-4">
                    <div className="flex items-center gap-1">
                      <TrendingUp className="w-3.5 h-3.5 text-brand-500" />
                      <span className="text-sm font-semibold text-gray-900">{lead.score}</span>
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    <span className={`text-xs px-2.5 py-1 rounded-full font-medium ${statusStyle.bg} ${statusStyle.text}`}>
                      {lead.status.replace('_', ' ')}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-600 max-w-[200px] truncate">{lead.lastAction}</td>
                  <td className="px-6 py-4">
                    <div className="flex items-center justify-end gap-2">
                      <button className="p-1.5 hover:bg-gray-100 rounded-lg" title="Send Message">
                        <MessageCircle className="w-4 h-4 text-gray-500" />
                      </button>
                      <button className="p-1.5 hover:bg-gray-100 rounded-lg" title="Send Offer">
                        <Send className="w-4 h-4 text-gray-500" />
                      </button>
                      <button className="p-1.5 hover:bg-gray-100 rounded-lg" title="Convert">
                        <UserCheck className="w-4 h-4 text-gray-500" />
                      </button>
                    </div>
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
