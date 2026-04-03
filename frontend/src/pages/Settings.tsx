import { useState } from 'react'
import { Save, ExternalLink, Shield, Bot, Bell } from 'lucide-react'

export default function SettingsPage() {
  const [aiProvider, setAiProvider] = useState('claude')
  const [autoReply, setAutoReply] = useState(true)
  const [autoQualify, setAutoQualify] = useState(true)
  const [autoOffer, setAutoOffer] = useState(true)

  return (
    <div className="p-8 max-w-4xl">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
        <p className="text-gray-500 mt-1">Configure your Facebook integration, AI engine, and automation rules.</p>
      </div>

      {/* Facebook Connection */}
      <div className="bg-white rounded-xl border border-gray-200 p-6 mb-6">
        <div className="flex items-center gap-2 mb-4">
          <Shield className="w-5 h-5 text-blue-500" />
          <h2 className="text-lg font-semibold text-gray-900">Facebook Connection</h2>
        </div>
        <div className="space-y-4">
          <div className="flex items-center justify-between p-4 bg-green-50 rounded-lg border border-green-200">
            <div>
              <p className="text-sm font-medium text-green-800">Connected: Style Studio Salon</p>
              <p className="text-xs text-green-600">Page ID: 123456789 | Token: Active (never expires)</p>
            </div>
            <span className="text-xs bg-green-200 text-green-800 px-2 py-1 rounded-full font-medium">Connected</span>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Meta App ID</label>
              <input type="text" placeholder="Enter App ID" className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Meta App Secret</label>
              <input type="password" placeholder="Enter App Secret" className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm" />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Webhook Verify Token</label>
            <input type="text" placeholder="Custom verification token" className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm" />
          </div>

          <button className="flex items-center gap-2 text-sm text-blue-600 hover:text-blue-700">
            <ExternalLink className="w-4 h-4" />
            Open Meta Developer Console
          </button>
        </div>
      </div>

      {/* AI Configuration */}
      <div className="bg-white rounded-xl border border-gray-200 p-6 mb-6">
        <div className="flex items-center gap-2 mb-4">
          <Bot className="w-5 h-5 text-purple-500" />
          <h2 className="text-lg font-semibold text-gray-900">AI Engine</h2>
        </div>
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">AI Provider</label>
            <div className="flex gap-3">
              {['claude', 'openai'].map((provider) => (
                <button
                  key={provider}
                  onClick={() => setAiProvider(provider)}
                  className={`px-4 py-2.5 rounded-lg text-sm font-medium border transition-colors capitalize ${
                    aiProvider === provider
                      ? 'bg-brand-50 border-brand-300 text-brand-700'
                      : 'bg-white border-gray-200 text-gray-600 hover:bg-gray-50'
                  }`}
                >
                  {provider === 'claude' ? 'Claude (Anthropic)' : 'OpenAI (GPT)'}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">API Key</label>
            <input type="password" placeholder={`Enter ${aiProvider === 'claude' ? 'Anthropic' : 'OpenAI'} API key`} className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm" />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Brand Voice / AI Instructions</label>
            <textarea
              rows={4}
              placeholder="Describe how the AI should interact with your customers..."
              className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm"
              defaultValue="Friendly and professional. We specialize in hair coloring, bridal packages, and trending hairstyles. Always encourage customers to book a consultation."
            />
          </div>
        </div>
      </div>

      {/* Automation Rules */}
      <div className="bg-white rounded-xl border border-gray-200 p-6 mb-6">
        <div className="flex items-center gap-2 mb-4">
          <Bell className="w-5 h-5 text-orange-500" />
          <h2 className="text-lg font-semibold text-gray-900">Automation Rules</h2>
        </div>
        <div className="space-y-4">
          {[
            { label: 'Auto-reply to comments', desc: 'AI automatically replies to comments on campaign posts', value: autoReply, setter: setAutoReply },
            { label: 'Auto-qualify leads', desc: 'Automatically upgrade lead status when score threshold is reached', value: autoQualify, setter: setAutoQualify },
            { label: 'Auto-send offers', desc: 'Automatically send promotional offers to qualified leads', value: autoOffer, setter: setAutoOffer },
          ].map((rule) => (
            <div key={rule.label} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
              <div>
                <p className="text-sm font-medium text-gray-900">{rule.label}</p>
                <p className="text-xs text-gray-500">{rule.desc}</p>
              </div>
              <button
                onClick={() => rule.setter(!rule.value)}
                className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
                  rule.value ? 'bg-brand-500' : 'bg-gray-300'
                }`}
              >
                <span className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                  rule.value ? 'translate-x-6' : 'translate-x-1'
                }`} />
              </button>
            </div>
          ))}

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Lead Score Threshold</label>
            <input type="number" defaultValue={15} className="w-24 px-3 py-2 border border-gray-200 rounded-lg text-sm" />
            <p className="text-xs text-gray-500 mt-1">Leads with a score above this threshold are auto-qualified</p>
          </div>
        </div>
      </div>

      <button className="flex items-center gap-2 bg-brand-500 text-white px-6 py-2.5 rounded-lg hover:bg-brand-600 transition-colors font-medium text-sm">
        <Save className="w-4 h-4" />
        Save Settings
      </button>
    </div>
  )
}
