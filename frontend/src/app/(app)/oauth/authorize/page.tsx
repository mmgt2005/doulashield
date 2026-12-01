'use client'

import { useState, Suspense } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import axios from 'axios'
import { getAccessToken } from '@/lib/auth'
import { useAuthStore } from '@/store/auth-store'

const SCOPE_LABELS: Record<string, string> = {
  'referrals:write': 'Create and manage client referrals',
  'referrals:read': 'View referral status',
  'profile:read': 'Read your credentials and in-network plans',
}

function AuthorizeForm() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const { user } = useAuthStore()
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const clientId = searchParams.get('client_id') ?? ''
  const redirectUri = searchParams.get('redirect_uri') ?? ''
  const scopeParam = searchParams.get('scope') ?? ''
  const state = searchParams.get('state') ?? ''
  const codeChallenge = searchParams.get('code_challenge') ?? ''
  const codeChallengeMethod = searchParams.get('code_challenge_method') ?? 'S256'
  const responseType = searchParams.get('response_type') ?? 'code'

  const scopes = scopeParam ? scopeParam.split(' ').filter(Boolean) : []

  const handleApprove = async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await axios.post<{ redirect_to: string }>(
        `${process.env.NEXT_PUBLIC_API_URL}/api/v1/oauth/authorize-confirm`,
        {
          client_id: clientId,
          redirect_uri: redirectUri,
          scope: scopeParam,
          state,
          code_challenge: codeChallenge,
          code_challenge_method: codeChallengeMethod,
          response_type: responseType,
          approved: true,
        },
        { headers: { Authorization: `Bearer ${getAccessToken()}` } }
      )
      window.location.href = res.data.redirect_to
    } catch (e: unknown) {
      const msg = (e as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(msg ?? 'Authorization failed. Please try again.')
      setLoading(false)
    }
  }

  const handleDeny = () => {
    if (!redirectUri) return
    const url = new URL(redirectUri)
    url.searchParams.set('error', 'access_denied')
    if (state) url.searchParams.set('state', state)
    window.location.href = url.toString()
  }

  if (!clientId || !redirectUri) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
        <div className="max-w-sm w-full text-center space-y-3">
          <h1 className="text-lg font-semibold text-gray-900">Invalid request</h1>
          <p className="text-sm text-gray-600">This authorization request is missing required parameters.</p>
          <button onClick={() => router.push('/dashboard')} className="text-sm text-blue-600 hover:underline">
            Back to dashboard
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <div className="w-full max-w-sm space-y-6">
        {/* Header */}
        <div className="text-center">
          <img src="/logo.png" alt="DoulaShield" className="mx-auto w-36 h-auto" />
        </div>

        <div className="bg-white rounded-lg shadow p-6 space-y-5">
          {/* App info */}
          <div className="text-center space-y-1">
            <div className="w-14 h-14 rounded-full bg-purple-100 flex items-center justify-center mx-auto text-2xl">
              NH
            </div>
            <h1 className="text-base font-semibold text-gray-900 mt-2">NurturHer wants to access your DoulaShield account</h1>
            {user && (
              <p className="text-xs text-gray-500">Signed in as {user.first_name} {user.last_name}</p>
            )}
          </div>

          {/* Permissions list */}
          {scopes.length > 0 && (
            <div>
              <p className="text-xs font-medium text-gray-500 uppercase tracking-wide mb-2">This will allow NurturHer to:</p>
              <ul className="space-y-2">
                {scopes.map(scope => (
                  <li key={scope} className="flex items-start gap-2 text-sm text-gray-700">
                    <span className="mt-0.5 w-4 h-4 rounded-full bg-green-100 text-green-600 flex items-center justify-center flex-shrink-0 text-xs">✓</span>
                    <span>{SCOPE_LABELS[scope] ?? scope}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Error */}
          {error && <p className="text-sm text-red-600">{error}</p>}

          {/* Actions */}
          <div className="flex flex-col gap-3">
            <button
              onClick={handleApprove}
              disabled={loading}
              className="w-full px-4 py-2 rounded bg-blue-600 text-white text-sm font-medium hover:bg-blue-700 disabled:opacity-50"
            >
              {loading ? 'Authorizing…' : 'Authorize NurturHer'}
            </button>
            <button
              onClick={handleDeny}
              disabled={loading}
              className="w-full px-4 py-2 rounded border border-gray-300 text-gray-700 text-sm font-medium hover:bg-gray-50 disabled:opacity-50"
            >
              Deny
            </button>
          </div>

          <p className="text-xs text-gray-400 text-center">
            You can revoke this access at any time from Settings.
          </p>
        </div>
      </div>
    </div>
  )
}

export default function OAuthAuthorizePage() {
  return (
    <Suspense>
      <AuthorizeForm />
    </Suspense>
  )
}
