import { useState } from 'react'
import { Plus, MoreVertical, Megaphone, Pause, Play, BarChart3 } from 'lucide-react'

interface Campaign {
  id: string
  name: string
  type: string
  status: 'active' | 'paused' | 'draft' | 'completed'
  reach: string
  leads: number
  conversions: number
  offer: string | null
  startDate: string
}

const mockCampaigns: Campaign[] = [
  {
    id: '1', name: 'Summer Highlights Promo', type: 'promotion',
    status: 'active', reach: '12.4K', leads: 45, conversions: 12,
    offer: '20% OFF Highlights', startDate: '2026-03-15',
  },
  {
    id: '2', name: 'Bridal Package Launch', type: 'lead_generation',
    status: 'active', reach: '8.2K', leads: 32, conversions: 8,
    offer: 'Free Consultation', startDate: '2026-03-20',
  },
  {
    id: '3', name: 'Hair Care Tips Series', type: 'engagement',
    status: 'active', reach: '15.7K', leads: 22, conversions: 3,
    offer: null, startDate: '2026-03-01',
  },
  {
    id: '4', name: 'Weekend Flash Sale', type: 'conversion',
    status: 'draft', reach: '0', leads: 0, conversions: 0,
    offer: '30% OFF All Services', startDate: '2026-04-05',
  },
]

const statusBadge: Record<string, string> = {
  active: 'bg-green-100 text-green-700',
  paused: 'bg-yellow-100 text-yellow-700',
  draft: 'bg-gray-100 text-gray-600',
  completed: 'bg-blue-100 text-blue-700',
}

export default function Campaigns() {
  const [campaigns] = useState<Campaign[]>(mockCampaigns)

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Campaigns</h1>
          <p className="text-gray-500 mt-1">Manage your digital marketing campaigns and promotional offers.</p>
        </div>
        <button className="flex items-center gap-2 bg-brand-500 text-white px-4 py-2.5 rounded-lg hover:bg-brand-600 transition-colors font-medium text-sm">
          <Plus className="w-4 h-4" />
          New Campaign
        </button>
      </div>

      {/* Campaign Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {campaigns.map((campaign) => (
          <div key={campaign.id} className="bg-white rounded-xl border border-gray-200 p-6 hover:shadow-md transition-shadow">
            <div className="flex items-start justify-between mb-4">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-brand-50 rounded-lg">
                  <Megaphone className="w-5 h-5 text-brand-600" />
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900">{campaign.name}</h3>
                  <p className="text-xs text-gray-500 capitalize">{campaign.type.replace('_', ' ')}</p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <span className={`text-xs px-2.5 py-1 rounded-full font-medium ${statusBadge[campaign.status]}`}>
                  {campaign.status}
                </span>
                <button className="p-1 hover:bg-gray-100 rounded">
                  <MoreVertical className="w-4 h-4 text-gray-400" />
                </button>
              </div>
            </div>

            {campaign.offer && (
              <div className="mb-4 p-3 bg-brand-50 rounded-lg border border-brand-100">
                <p className="text-sm font-medium text-brand-700">Offer: {campaign.offer}</p>
              </div>
            )}

            <div className="grid grid-cols-3 gap-4 mb-4">
              <div className="text-center p-3 bg-gray-50 rounded-lg">
                <p className="text-lg font-bold text-gray-900">{campaign.reach}</p>
                <p className="text-xs text-gray-500">Reach</p>
              </div>
              <div className="text-center p-3 bg-gray-50 rounded-lg">
                <p className="text-lg font-bold text-gray-900">{campaign.leads}</p>
                <p className="text-xs text-gray-500">Leads</p>
              </div>
              <div className="text-center p-3 bg-gray-50 rounded-lg">
                <p className="text-lg font-bold text-gray-900">{campaign.conversions}</p>
                <p className="text-xs text-gray-500">Conversions</p>
              </div>
            </div>

            <div className="flex items-center justify-between pt-4 border-t border-gray-100">
              <span className="text-xs text-gray-500">Started: {campaign.startDate}</span>
              <div className="flex gap-2">
                <button className="p-2 hover:bg-gray-100 rounded-lg" title="Analytics">
                  <BarChart3 className="w-4 h-4 text-gray-500" />
                </button>
                <button className="p-2 hover:bg-gray-100 rounded-lg" title={campaign.status === 'active' ? 'Pause' : 'Resume'}>
                  {campaign.status === 'active' ? (
                    <Pause className="w-4 h-4 text-gray-500" />
                  ) : (
                    <Play className="w-4 h-4 text-gray-500" />
                  )}
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
