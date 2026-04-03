import { Plus, Image, Film, BookOpen, Clock, CheckCircle, AlertCircle } from 'lucide-react'

interface ScheduledPost {
  id: string
  type: 'photo' | 'video' | 'story' | 'reel'
  caption: string
  scheduledAt: string
  status: 'scheduled' | 'published' | 'failed'
  campaign: string
  aiGenerated: boolean
}

const posts: ScheduledPost[] = [
  {
    id: '1', type: 'photo',
    caption: 'Transform your look this summer! Our master stylists are ready to create your perfect highlights...',
    scheduledAt: '2026-04-04 09:00 AM', status: 'scheduled',
    campaign: 'Summer Highlights Promo', aiGenerated: false,
  },
  {
    id: '2', type: 'story',
    caption: 'Behind the scenes at Style Studio - Watch our team create magic!',
    scheduledAt: '2026-04-04 02:00 PM', status: 'scheduled',
    campaign: 'Hair Care Tips Series', aiGenerated: true,
  },
  {
    id: '3', type: 'reel',
    caption: 'Before & After: Stunning bridal hair transformation',
    scheduledAt: '2026-04-03 11:00 AM', status: 'published',
    campaign: 'Bridal Package Launch', aiGenerated: false,
  },
  {
    id: '4', type: 'photo',
    caption: 'Weekend special! 30% off all coloring services this Saturday & Sunday',
    scheduledAt: '2026-04-05 10:00 AM', status: 'scheduled',
    campaign: 'Weekend Flash Sale', aiGenerated: true,
  },
  {
    id: '5', type: 'photo',
    caption: '5 hair care tips for the monsoon season - Keep your locks gorgeous!',
    scheduledAt: '2026-04-02 06:00 PM', status: 'published',
    campaign: 'Hair Care Tips Series', aiGenerated: true,
  },
]

const typeIcons: Record<string, typeof Image> = {
  photo: Image,
  video: Film,
  story: BookOpen,
  reel: Film,
}

const statusConfig: Record<string, { icon: typeof Clock; color: string; bg: string }> = {
  scheduled: { icon: Clock, color: 'text-blue-600', bg: 'bg-blue-50' },
  published: { icon: CheckCircle, color: 'text-green-600', bg: 'bg-green-50' },
  failed: { icon: AlertCircle, color: 'text-red-600', bg: 'bg-red-50' },
}

export default function ContentCalendar() {
  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Content Calendar</h1>
          <p className="text-gray-500 mt-1">Schedule and manage your Facebook posts, stories, and reels.</p>
        </div>
        <div className="flex gap-3">
          <button className="flex items-center gap-2 bg-white border border-gray-200 text-gray-700 px-4 py-2.5 rounded-lg hover:bg-gray-50 transition-colors font-medium text-sm">
            AI Generate Caption
          </button>
          <button className="flex items-center gap-2 bg-brand-500 text-white px-4 py-2.5 rounded-lg hover:bg-brand-600 transition-colors font-medium text-sm">
            <Plus className="w-4 h-4" />
            Schedule Post
          </button>
        </div>
      </div>

      {/* Timeline View */}
      <div className="space-y-4">
        {posts.map((post) => {
          const TypeIcon = typeIcons[post.type]
          const statusCfg = statusConfig[post.status]
          const StatusIcon = statusCfg.icon

          return (
            <div key={post.id} className="bg-white rounded-xl border border-gray-200 p-5 hover:shadow-sm transition-shadow">
              <div className="flex items-start gap-4">
                {/* Type indicator */}
                <div className="p-3 bg-gray-50 rounded-lg">
                  <TypeIcon className="w-6 h-6 text-gray-600" />
                </div>

                {/* Content */}
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-2">
                    <span className="text-xs font-medium uppercase text-gray-500 bg-gray-100 px-2 py-0.5 rounded">
                      {post.type}
                    </span>
                    <span className="text-xs text-gray-400">|</span>
                    <span className="text-xs text-gray-500">{post.campaign}</span>
                    {post.aiGenerated && (
                      <span className="text-xs bg-purple-50 text-purple-600 px-2 py-0.5 rounded font-medium">
                        AI Generated
                      </span>
                    )}
                  </div>
                  <p className="text-sm text-gray-900 mb-3">{post.caption}</p>
                  <div className="flex items-center gap-4">
                    <div className="flex items-center gap-1.5">
                      <Clock className="w-3.5 h-3.5 text-gray-400" />
                      <span className="text-xs text-gray-500">{post.scheduledAt}</span>
                    </div>
                    <div className={`flex items-center gap-1.5 ${statusCfg.color}`}>
                      <StatusIcon className="w-3.5 h-3.5" />
                      <span className="text-xs font-medium capitalize">{post.status}</span>
                    </div>
                  </div>
                </div>

                {/* Actions */}
                <div className="flex gap-2">
                  {post.status === 'scheduled' && (
                    <button className="text-xs bg-brand-50 text-brand-600 px-3 py-1.5 rounded-lg hover:bg-brand-100 font-medium">
                      Publish Now
                    </button>
                  )}
                </div>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
