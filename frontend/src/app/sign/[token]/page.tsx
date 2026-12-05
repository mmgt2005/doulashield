'use client'

import { useEffect, useState } from 'react'
import { useParams } from 'next/navigation'
import axios from 'axios'

interface AgreementSummary {
  services: string[]
  postpartum_visits: number | null
  prenatal_visits: number | null
  visit_length: string | null
  contact_hours: string | null
  client_cost: string | null
}

interface SigningPageData {
  agreement_id: string
  token_type: 'link' | 'session'
  otp_required: boolean
  agreement_summary: AgreementSummary
  rendered_html: string
  doula_name: string
  agreement_status: string
}

type PageStep = 'loading' | 'otp' | 'review' | 'signed' | 'error'

export default function PublicSigningPage() {
  const { token } = useParams<{ token: string }>()
  const [step, setStep] = useState<PageStep>('loading')
  const [data, setData] = useState<SigningPageData | null>(null)
  const [errorMsg, setErrorMsg] = useState<string>('')

  // OTP
  const [otpCode, setOtpCode] = useState('')
  const [otpError, setOtpError] = useState<string | null>(null)
  const [verifyingOtp, setVerifyingOtp] = useState(false)

  // Signing
  const [typedName, setTypedName] = useState('')
  const [agreed, setAgreed] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [signError, setSignError] = useState<string | null>(null)

  const base = process.env.NEXT_PUBLIC_API_URL

  useEffect(() => {
    axios.get<SigningPageData>(`${base}/api/v1/public/sign/${token}`)
      .then(res => {
        setData(res.data)
        if (res.data.agreement_status === 'fully_signed') {
          setStep('signed')
        } else {
          setStep(res.data.otp_required ? 'otp' : 'review')
        }
      })
      .catch(e => {
        const status = (e as { response?: { status?: number } })?.response?.status
        if (status === 410) {
          setErrorMsg('This signing link has expired.')
        } else if (status === 409) {
          setErrorMsg('This agreement has already been signed.')
        } else {
          setErrorMsg('This link is not valid or has already been used.')
        }
        setStep('error')
      })
  }, [token, base])

  const handleVerifyOtp = async () => {
    if (!otpCode.trim()) return
    setVerifyingOtp(true)
    setOtpError(null)
    try {
      await axios.post(`${base}/api/v1/public/sign/${token}/verify-otp`, { code: otpCode })
      setStep('review')
    } catch {
      setOtpError('Incorrect code. Please try again.')
    } finally {
      setVerifyingOtp(false)
    }
  }

  const handleSign = async () => {
    if (!typedName.trim() || !agreed) return
    setSubmitting(true)
    setSignError(null)
    try {
      await axios.post(`${base}/api/v1/public/sign/${token}/sign`, { typed_name: typedName, agreed: true })
      setStep('signed')
    } catch {
      setSignError('Failed to submit your signature. Please try again.')
    } finally {
      setSubmitting(false)
    }
  }

  if (step === 'loading') {
    return (
      <div className="min-h-screen flex items-center justify-center bg-white px-4">
        <p className="text-gray-500 text-sm">Loading agreement…</p>
      </div>
    )
  }

  if (step === 'error') {
    return (
      <div className="min-h-screen flex items-center justify-center bg-white px-4">
        <div className="max-w-sm w-full text-center space-y-4">
          <div className="text-4xl">⚠️</div>
          <h1 className="text-lg font-semibold text-gray-900">Link not available</h1>
          <p className="text-sm text-gray-600">{errorMsg}</p>
          <p className="text-sm text-gray-500">If you need a new link, please contact your doula.</p>
        </div>
      </div>
    )
  }

  if (step === 'signed') {
    const isViewMode = data?.agreement_status === 'fully_signed'
    return (
      <div className="min-h-screen bg-white">
        <div className="max-w-2xl mx-auto px-4 py-8 space-y-6">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-green-100 flex items-center justify-center text-green-700 text-lg flex-shrink-0">✓</div>
            <div>
              <h1 className="text-lg font-semibold text-gray-900">Agreement fully signed</h1>
              <p className="text-sm text-gray-500">
                {isViewMode ? 'This agreement has been signed by both parties.' : 'You\'ll receive a copy by email shortly.'}
              </p>
            </div>
          </div>
          {data?.rendered_html && (
            <div className="border border-gray-200 rounded-lg">
              <div className="px-4 py-3 border-b border-gray-100 text-sm font-medium text-gray-700">Signed agreement</div>
              <div
                className="p-5 prose prose-sm max-w-none text-sm text-gray-700 max-h-[500px] overflow-y-auto"
                dangerouslySetInnerHTML={{ __html: data.rendered_html }}
              />
            </div>
          )}
          {!isViewMode && <p className="text-sm text-gray-500 text-center">You can close this window.</p>}
        </div>
      </div>
    )
  }

  if (step === 'otp') {
    return (
      <div className="min-h-screen flex items-center justify-center bg-white px-4">
        <div className="max-w-sm w-full space-y-6">
          <div className="text-center">
            <h1 className="text-xl font-semibold text-gray-900">Verify your identity</h1>
            <p className="mt-2 text-sm text-gray-600">Enter the 6-digit code sent to your phone or email.</p>
          </div>
          <div className="space-y-4">
            <input
              type="text"
              inputMode="numeric"
              maxLength={6}
              value={otpCode}
              onChange={e => setOtpCode(e.target.value.replace(/\D/g, ''))}
              placeholder="000000"
              className="w-full text-center text-2xl tracking-widest rounded border border-gray-300 px-4 py-3 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            />
            {otpError && <p className="text-sm text-red-600 text-center">{otpError}</p>}
            <button
              onClick={handleVerifyOtp}
              disabled={otpCode.length < 6 || verifyingOtp}
              className="w-full px-4 py-3 rounded bg-blue-600 text-white font-medium hover:bg-blue-700 disabled:opacity-50"
            >
              {verifyingOtp ? 'Verifying…' : 'Continue'}
            </button>
          </div>
        </div>
      </div>
    )
  }

  // step === 'review'
  if (!data) return null
  const s = data.agreement_summary

  return (
    <div className="min-h-screen bg-white">
      <div className="max-w-2xl mx-auto px-4 py-8 space-y-8">
        {/* Header */}
        <div>
          <p className="text-sm text-gray-500">Doula service agreement with</p>
          <h1 className="text-xl font-semibold text-gray-900 mt-1">{data.doula_name}</h1>
        </div>

        {/* Summary card */}
        <div className="bg-blue-50 border border-blue-100 rounded-lg p-5 space-y-3">
          <h2 className="text-sm font-semibold text-blue-900 uppercase tracking-wide">In short</h2>
          {s.services?.length > 0 && (
            <div>
              <p className="text-xs text-blue-700 font-medium">Services</p>
              <p className="text-sm text-blue-900 mt-0.5">{s.services.map(svc => svc.replace(/_/g, ' ')).join(', ')}</p>
            </div>
          )}
          {(s.prenatal_visits != null || s.postpartum_visits != null) && (
            <div>
              <p className="text-xs text-blue-700 font-medium">Visits</p>
              <p className="text-sm text-blue-900 mt-0.5">
                {[s.prenatal_visits != null && `${s.prenatal_visits} prenatal`, s.postpartum_visits != null && `${s.postpartum_visits} postpartum`].filter(Boolean).join(' · ')}
                {s.visit_length && ` (${s.visit_length} each)`}
              </p>
            </div>
          )}
          {s.contact_hours && (
            <div>
              <p className="text-xs text-blue-700 font-medium">Contact hours</p>
              <p className="text-sm text-blue-900 mt-0.5">{s.contact_hours}</p>
            </div>
          )}
          {s.client_cost && (
            <div>
              <p className="text-xs text-blue-700 font-medium">Your cost</p>
              <p className="text-sm font-semibold text-blue-900 mt-0.5">{s.client_cost}</p>
            </div>
          )}
        </div>

        {/* Full agreement text */}
        <div>
          <h2 className="text-base font-semibold text-gray-900 mb-3">Full agreement</h2>
          <div
            className="border border-gray-200 rounded-lg p-5 overflow-y-auto max-h-[400px] prose prose-sm max-w-none text-sm text-gray-700"
            dangerouslySetInnerHTML={{ __html: data.rendered_html }}
          />
        </div>

        {/* Signature section */}
        <div className="space-y-4 border-t border-gray-200 pt-6">
          <div>
            <label className="block text-sm font-medium text-gray-700">
              Type your full legal name to sign <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              value={typedName}
              onChange={e => setTypedName(e.target.value)}
              placeholder="Your full name"
              className="mt-1 w-full rounded border border-gray-300 px-3 py-3 text-base focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            />
          </div>
          <label className="flex items-start gap-3 cursor-pointer">
            <input
              type="checkbox"
              checked={agreed}
              onChange={e => setAgreed(e.target.checked)}
              className="mt-1 rounded border-gray-300 text-blue-600 focus:ring-blue-500"
            />
            <span className="text-sm text-gray-700">
              I have read and understand this agreement and agree to its terms.
            </span>
          </label>
          {signError && <p className="text-sm text-red-600">{signError}</p>}
          <button
            onClick={handleSign}
            disabled={!typedName.trim() || !agreed || submitting}
            className="w-full px-4 py-3 rounded bg-blue-600 text-white font-medium text-base hover:bg-blue-700 disabled:opacity-50"
          >
            {submitting ? 'Signing…' : 'Sign agreement'}
          </button>
          <p className="text-xs text-gray-500 text-center">
            Your signature, name, timestamp and IP address will be recorded.
          </p>
        </div>
      </div>
    </div>
  )
}
