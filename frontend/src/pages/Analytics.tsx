import { TrendingUp, Users, Target, MessageCircle, ArrowUpRight, ArrowDownRight } from 'lucide-react'

const metrics = [
  { label: 'Total Reach', value: '41.4K', change: '+12.3%', up: true },
  { label: 'Engagements', value: '3,847', change: '+8.7%', up: true },
  { label: 'Leads Generated', value: '127', change: '+23.4%', up: true },
  { label: 'Conversion Rate', value: '18.4%', change: '+3.2%', up: true },
  { label: 'AI Response Rate', value: '94.2%', change: '+1.1%', up: true },
  { label: 'Avg Lead Score', value: '12.6', change: '-0.8', up: false },
]

const funnelData = [
  { stage: 'Total Interactions', count: 3847, width: '100%', color: 'bg-blue-500' },
  { stage: 'Leads Created', count: 127, width: '60%', color: 'bg-indigo-500' },
  { stage: 'Engaged', count: 89, width: '45%', color: 'bg-purple-500' },
  { stage: 'Qualified', count: 52, width: '30%', color: 'bg-brand-500' },
  { stage: 'Offer Sent', count: 38, width: '22%', color: 'bg-orange-500' },
  { stage: 'Converted', count: 23, width: '15%', color: 'bg-green-500' },
]

const aiStats = [
  { label: 'Comments Auto-Replied', value: 234 },
  { label: 'Messenger Conversations', value: 108 },
  { label: 'Leads Auto-Qualified', value: 52 },
  { label: 'Offers Auto-Sent', value: 38 },
  { label: 'Captions Generated', value: 15 },
]

export default function Analytics() {
  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Analytics</h1>
        <p className="text-gray-500 mt-1">Campaign performance, lead funnel, and AI engagement metrics.</p>
      </div>

      {/* Metrics Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 mb-8">
        {metrics.map((metric) => (
          <div key={metric.label} className="bg-white rounded-xl border border-gray-200 p-4">
            <p className="text-xs text-gray-500 mb-1">{metric.label}</p>
            <p className="text-xl font-bold text-gray-900">{metric.value}</p>
            <div className="flex items-center gap-1 mt-1">
              {metric.up ? (
                <ArrowUpRight className="w-3 h-3 text-green-500" />
              ) : (
                <ArrowDownRight className="w-3 h-3 text-red-500" />
              )}
              <span className={`text-xs font-medium ${metric.up ? 'text-green-600' : 'text-red-600'}`}>
                {metric.change}
              </span>
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Lead Conversion Funnel */}
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-6">Lead Conversion Funnel</h2>
          <div className="space-y-3">
            {funnelData.map((stage) => (
              <div key={stage.stage}>
                <div className="flex items-center justify-between mb-1">
                  <span className="text-sm text-gray-600">{stage.stage}</span>
                  <span className="text-sm font-semibold text-gray-900">{stage.count}</span>
                </div>
                <div className="w-full bg-gray-100 rounded-full h-8 flex items-center">
                  <div
                    className={`${stage.color} h-8 rounded-full flex items-center justify-center transition-all duration-500`}
                    style={{ width: stage.width }}
                  >
                    <span className="text-xs text-white font-medium">{stage.width}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* AI Engine Performance */}
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <div className="flex items-center gap-2 mb-6">
            <MessageCircle className="w-5 h-5 text-brand-500" />
            <h2 className="text-lg font-semibold text-gray-900">AI Engine Performance</h2>
          </div>

          <div className="mb-6 p-4 bg-brand-50 rounded-lg">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-brand-700 font-medium">AI Response Rate</p>
                <p className="text-3xl font-bold text-brand-900">94.2%</p>
              </div>
              <div className="w-16 h-16 rounded-full border-4 border-brand-500 flex items-center justify-center">
                <TrendingUp className="w-6 h-6 text-brand-600" />
              </div>
            </div>
          </div>

          <div className="space-y-4">
            {aiStats.map((stat) => (
              <div key={stat.label} className="flex items-center justify-between py-2 border-b border-gray-100 last:border-0">
                <span className="text-sm text-gray-600">{stat.label}</span>
                <span className="text-sm font-semibold text-gray-900">{stat.value}</span>
              </div>
            ))}
          </div>

          <div className="mt-6 p-4 bg-green-50 rounded-lg">
            <p className="text-sm text-green-700">
              <span className="font-semibold">23 leads</span> were automatically converted through AI-driven
              conversations this month, saving an estimated <span className="font-semibold">34 hours</span> of manual work.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
