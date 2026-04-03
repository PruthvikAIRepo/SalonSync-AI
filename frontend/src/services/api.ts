/**
 * API Client
 * Centralized HTTP client for communicating with the SalonSync backend.
 */

import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' },
})

// ── Campaigns ──────────────────────────────────────────

export const campaignApi = {
  list: (businessId: string) =>
    api.get('/campaigns', { params: { business_id: businessId } }),

  get: (id: string) =>
    api.get(`/campaigns/${id}`),

  create: (businessId: string, data: Record<string, unknown>) =>
    api.post('/campaigns', data, { params: { business_id: businessId } }),

  update: (id: string, data: Record<string, unknown>) =>
    api.patch(`/campaigns/${id}`, data),

  activate: (id: string) =>
    api.post(`/campaigns/${id}/activate`),

  pause: (id: string) =>
    api.post(`/campaigns/${id}/pause`),

  analytics: (id: string) =>
    api.get(`/campaigns/${id}/analytics`),
}

// ── Scheduled Posts ────────────────────────────────────

export const postApi = {
  list: (businessId: string, params?: Record<string, unknown>) =>
    api.get('/posts', { params: { business_id: businessId, ...params } }),

  create: (businessId: string, data: Record<string, unknown>) =>
    api.post('/posts', data, { params: { business_id: businessId } }),

  update: (id: string, data: Record<string, unknown>) =>
    api.patch(`/posts/${id}`, data),

  publishNow: (id: string) =>
    api.post(`/posts/${id}/publish-now`),

  delete: (id: string) =>
    api.delete(`/posts/${id}`),

  generateCaption: (topic: string, tone?: string) =>
    api.post('/posts/generate-caption', null, { params: { topic, tone } }),
}

// ── Leads ──────────────────────────────────────────────

export const leadApi = {
  list: (businessId: string, params?: Record<string, unknown>) =>
    api.get('/leads', { params: { business_id: businessId, ...params } }),

  get: (id: string) =>
    api.get(`/leads/${id}`),

  update: (id: string, data: Record<string, unknown>) =>
    api.patch(`/leads/${id}`, data),

  interactions: (id: string) =>
    api.get(`/leads/${id}/interactions`),

  conversations: (id: string) =>
    api.get(`/leads/${id}/conversations`),

  sendOffer: (id: string, campaignId: string) =>
    api.post(`/leads/${id}/send-offer`, null, { params: { campaign_id: campaignId } }),

  convert: (id: string, data: Record<string, unknown>) =>
    api.post(`/leads/${id}/convert`, data),

  dashboard: (businessId: string) =>
    api.get('/leads/dashboard', { params: { business_id: businessId } }),
}

// ── Analytics ──────────────────────────────────────────

export const analyticsApi = {
  overview: (businessId: string, days?: number) =>
    api.get('/analytics/overview', { params: { business_id: businessId, days } }),

  campaignPerformance: (campaignId: string, days?: number) =>
    api.get(`/analytics/campaigns/${campaignId}/performance`, { params: { days } }),

  timeline: (businessId: string, days?: number) =>
    api.get('/analytics/engagement-timeline', { params: { business_id: businessId, days } }),

  topContent: (businessId: string) =>
    api.get('/analytics/top-content', { params: { business_id: businessId } }),

  leadFunnel: (businessId: string, campaignId?: string) =>
    api.get('/analytics/lead-funnel', { params: { business_id: businessId, campaign_id: campaignId } }),

  aiPerformance: (businessId: string) =>
    api.get('/analytics/ai-performance', { params: { business_id: businessId } }),
}

// ── Auth ───────────────────────────────────────────────

export const authApi = {
  getLoginUrl: (redirectUri: string) =>
    api.get('/auth/facebook/login-url', { params: { redirect_uri: redirectUri } }),

  callback: (code: string, redirectUri: string) =>
    api.get('/auth/facebook/callback', { params: { code, redirect_uri: redirectUri } }),

  listPages: (token: string) =>
    api.get('/auth/facebook/pages', { params: { user_access_token: token } }),
}

export default api
