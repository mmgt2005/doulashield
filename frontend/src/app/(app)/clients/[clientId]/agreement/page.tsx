'use client'

import { useEffect, useState } from 'react'
import { useParams } from 'next/navigation'
import Link from 'next/link'
import axios from 'axios'
import { getAccessToken } from '@/lib/auth'

interface ReadinessMissing {
  field: string
  label: string
  where_to_fix: string
}

interface ReadinessCheck {
  ready: boolean
  missing: ReadinessMissing[]
}

interface AgreementEvent {
  id: string
  actor: string
  from_status: string | null
  to_status: string
  created_at: string
}

interface ClientAgreement {
  id: string
  status: string
  payment_type: string
  start_date: string | null
  pdf_url: string | null
  rendered_html: string | null
  created_at: string
  updated_at: string
}

const STATUS_STEPS = ['draft', 'doula_signed', 'sent', 'viewed', 'fully_signed']
const STATUS_LABELS: Record<string, string> = {
  draft: 'Draft',
  doula_signed: 'Doula signed',
  sent: 'Sent to client',
  viewed: 'Client viewed',
  fully_signed: 'Fully signed',
  voided: 'Voided',
  superseded: 'Superseded',
  ended: 'Ended',
}

export default function ClientAgreementPage() {
  const { clientId } = useParams<{ clientId: string }>()
  const [readiness, setReadiness] = useState<ReadinessCheck | null>(null)
  const [agreements, setAgreements] = useState<ClientAgreement[]>([])
  const [events, setEvents] = useState<AgreementEvent[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [generating, setGenerating] = useState(false)
  const [generateError, setGenerateError] = useState<string | null>(null)

  // Modal state
  const [showSignModal, setShowSignModal] = useState(false)
  const [signName, setSignName] = useState('')
  const [signAgreed, setSignAgreed] = useState(false)
  const [signing, setSigning] = useState(false)
  const [signError, setSignError] = useState<string | null>(null)

  const [showSendModal, setShowSendModal] = useState(false)
  const [sending, setSending] = useState(false)
  const [sendError, setSendError] = useState<string | null>(null)

  const [pdfBlobUrl, setPdfBlobUrl] = useState<string | null>(null)
  const [loadingPdf, setLoadingPdf] = useState(false)
  const [pdfError, setPdfError] = useState<string | null>(null)

  const headers = { Authorization: `Bearer ${getAccessToken()}` }
  const base = process.env.NEXT_PUBLIC_API_URL

  const loadData = async () => {
    setLoading(true)
    setError(null)
    try {
      const [readinessRes, agreementsRes] = await Promise.all([
        axios.get<ReadinessCheck>(`${base}/api/v1/agreements/readiness/${clientId}`, { headers }),
        axios.get<ClientAgreement[]>(`${base}/api/v1/agreements?patient_id=${clientId}`, { headers }),
      ])
      setReadiness(readinessRes.data)
      setAgreements(agreementsRes.data)
    } catch {
      setError('Could not load agreement data.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { loadData() }, [clientId]) // eslint-disable-line react-hooks/exhaustive-deps

  const activeAgreement = agreements.find(a =>
    !['voided', 'superseded', 'ended'].includes(a.status)
  ) ?? agreements[0] ?? null

  const handleGenerate = async () => {
    setGenerating(true)
    setGenerateError(null)
    try {
      await axios.post(`${base}/api/v1/agreements`, { patient_id: clientId }, { headers })
      await loadData()
    } catch (e: unknown) {
      const msg = (e as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setGenerateError(msg ?? 'Failed to generate agreement.')
    } finally {
      setGenerating(false)
    }
  }

  const handleSignAsDoula = async () => {
    if (!activeAgreement || !signAgreed || !signName.trim()) return
    setSigning(true)
    setSignError(null)
    try {
      await axios.post(`${base}/api/v1/agreements/${activeAgreement.id}/sign-doula`, { typed_name: signName }, { headers })
      setShowSignModal(false)
      setSignName('')
      setSignAgreed(false)
      await loadData()
    } catch {
      setSignError('Failed to sign. Please try again.')
    } finally {
      setSigning(false)
    }
  }

  const handleSend = async () => {
    if (!activeAgreement) return
    setSending(true)
    setSendError(null)
    try {
      await axios.post(`${base}/api/v1/agreements/${activeAgreement.id}/send-signing-link`, {}, { headers })
      setShowSendModal(false)
      await loadData()
    } catch {
      setSendError('Failed to send. Please try again.')
    } finally {
      setSending(false)
    }
  }

  const handleVoid = async () => {
    if (!activeAgreement || !confirm('Void this agreement?')) return
    try {
      await axios.post(`${base}/api/v1/agreements/${activeAgreement.id}/void`, {}, { headers })
      await loadData()
    } catch {
      alert('Failed to void.')
    }
  }

  const handleEnd = async () => {
    if (!activeAgreement || !confirm('End this agreement?')) return
    try {
      await axios.post(`${base}/api/v1/agreements/${activeAgreement.id}/end`, {}, { headers })
      await loadData()
    } catch {
      alert('Failed to end agreement.')
    }
  }

  const handleViewPdf = async () => {
    if (!activeAgreement) return
    if (pdfBlobUrl) {
      URL.revokeObjectURL(pdfBlobUrl)
      setPdfBlobUrl(null)
      return
    }
    setLoadingPdf(true)
    setPdfError(null)
    try {
      const res = await axios.get(`${base}/api/v1/agreements/${activeAgreement.id}/pdf`, {
        headers,
        responseType: 'blob',
      })
      const url = URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }))
      setPdfBlobUrl(url)
    } catch {
      setPdfError('Could not load PDF.')
    } finally {
      setLoadingPdf(false)
    }
  }

  const handleDownloadPdf = async () => {
    if (!activeAgreement) return
    try {
      const res = await axios.get(`${base}/api/v1/agreements/${activeAgreement.id}/pdf`, {
        headers,
        responseType: 'blob',
      })
      const blobUrl = URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }))
      const a = document.createElement('a')
      a.href = blobUrl
      a.download = `agreement-${activeAgreement.id}.pdf`
      a.click()
      URL.revokeObjectURL(blobUrl)
    } catch {
      alert('Could not download PDF.')
    }
  }

  if (loading) return <div className="p-6 text-sm text-gray-500">Loading…</div>
  if (error) return <div className="p-6 text-sm text-red-600">{error}</div>

  const isActive = activeAgreement && !['voided', 'superseded', 'ended'].includes(activeAgreement.status)

  return (
    <div className="p-6 space-y-6">
      <div>
        <div className="flex border-b border-gray-200 mb-4">
          <Link
            href={`/clients/${clientId}`}
            className="px-4 py-2 text-sm font-medium text-gray-500 hover:text-gray-700"
          >
            Overview
          </Link>
          <span className="px-4 py-2 text-sm font-medium text-blue-600 border-b-2 border-blue-600 -mb-px">
            Agreement
          </span>
        </div>
        <h2 className="text-lg font-semibold text-gray-900">Service Agreement</h2>
      </div>

      {/* Readiness check */}
      {readiness && !readiness.ready && !activeAgreement && (
        <div className="bg-amber-50 border border-amber-200 rounded-lg p-4 space-y-3">
          <p className="text-sm font-medium text-amber-800">Complete these before generating an agreement:</p>
          <ul className="space-y-1">
            {readiness.missing.map(m => (
              <li key={m.field} className="text-sm text-amber-700 flex items-center gap-2">
                <span className="w-1.5 h-1.5 rounded-full bg-amber-400 flex-shrink-0" />
                <Link href={m.where_to_fix} className="underline hover:text-amber-900">{m.label}</Link>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Generate button */}
      {readiness?.ready && !isActive && (
        <div>
          <button
            onClick={handleGenerate}
            disabled={generating}
            className="px-4 py-2 rounded bg-blue-600 text-white text-sm font-medium hover:bg-blue-700 disabled:opacity-50"
          >
            {generating ? 'Generating…' : 'Generate Agreement'}
          </button>
          {generateError && <p className="mt-2 text-sm text-red-600">{generateError}</p>}
        </div>
      )}

      {/* Active agreement */}
      {activeAgreement && (
        <div className="space-y-5">
          {/* Status timeline */}
          {!['voided', 'superseded', 'ended'].includes(activeAgreement.status) && (
            <div className="bg-white border border-gray-200 rounded-lg p-4">
              <div className="flex items-center gap-0">
                {STATUS_STEPS.map((step, i) => {
                  const stepIdx = STATUS_STEPS.indexOf(activeAgreement.status)
                  const done = i <= stepIdx
                  return (
                    <div key={step} className="flex items-center flex-1">
                      <div className={`w-6 h-6 rounded-full flex items-center justify-center text-xs font-medium flex-shrink-0 ${done ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-500'}`}>
                        {done ? '✓' : i + 1}
                      </div>
                      <div className="ml-1 mr-1 flex-1">
                        <p className={`text-xs ${done ? 'text-blue-700 font-medium' : 'text-gray-400'}`}>{STATUS_LABELS[step]}</p>
                      </div>
                      {i < STATUS_STEPS.length - 1 && (
                        <div className={`h-0.5 flex-1 ${done && i < stepIdx ? 'bg-blue-600' : 'bg-gray-200'}`} />
                      )}
                    </div>
                  )
                })}
              </div>
            </div>
          )}

          {/* Status badge for terminal states */}
          {['voided', 'superseded', 'ended'].includes(activeAgreement.status) && (
            <div className="inline-flex items-center px-3 py-1 rounded-full bg-gray-100 text-gray-700 text-sm font-medium">
              {STATUS_LABELS[activeAgreement.status]}
            </div>
          )}

          {/* Action buttons */}
          <div className="flex flex-wrap gap-3">
            {activeAgreement.status === 'draft' && (
              <>
                <button onClick={() => setShowSignModal(true)} className="px-4 py-2 rounded bg-blue-600 text-white text-sm font-medium hover:bg-blue-700">
                  Sign as Doula
                </button>
                <button onClick={handleVoid} className="px-4 py-2 rounded border border-gray-300 text-gray-700 text-sm font-medium hover:bg-gray-50">
                  Void
                </button>
              </>
            )}
            {activeAgreement.status === 'doula_signed' && (
              <button onClick={() => setShowSendModal(true)} className="px-4 py-2 rounded bg-blue-600 text-white text-sm font-medium hover:bg-blue-700">
                Send to Client
              </button>
            )}
            {['sent', 'viewed'].includes(activeAgreement.status) && (
              <>
                <button onClick={() => setShowSendModal(true)} className="px-4 py-2 rounded border border-gray-300 text-gray-700 text-sm font-medium hover:bg-gray-50">
                  Resend Link
                </button>
                <button onClick={handleVoid} className="px-4 py-2 rounded border border-gray-300 text-gray-700 text-sm font-medium hover:bg-gray-50">
                  Void
                </button>
              </>
            )}
            {activeAgreement.status === 'fully_signed' && (
              <>
                <button onClick={handleDownloadPdf} className="px-4 py-2 rounded bg-green-600 text-white text-sm font-medium hover:bg-green-700">
                  Download PDF
                </button>
                <button onClick={handleEnd} className="px-4 py-2 rounded border border-red-200 text-red-600 text-sm font-medium hover:bg-red-50">
                  End Agreement
                </button>
              </>
            )}
            {activeAgreement.rendered_html && (
              <button
                onClick={handleViewPdf}
                disabled={loadingPdf}
                className="px-4 py-2 rounded border border-gray-300 text-gray-700 text-sm font-medium hover:bg-gray-50 disabled:opacity-50"
              >
                {loadingPdf ? 'Loading…' : pdfBlobUrl ? 'Close PDF' : 'View PDF'}
              </button>
            )}
          </div>

          {/* Inline PDF viewer */}
          {pdfBlobUrl && (
            <div className="border border-gray-200 rounded-lg overflow-hidden">
              <div className="px-4 py-2 border-b border-gray-100 flex items-center justify-between bg-gray-50">
                <span className="text-sm font-medium text-gray-700">PDF Preview</span>
                <button
                  onClick={() => { URL.revokeObjectURL(pdfBlobUrl); setPdfBlobUrl(null) }}
                  className="text-xs text-gray-500 hover:text-gray-700"
                >
                  Close
                </button>
              </div>
              <iframe
                src={pdfBlobUrl}
                className="w-full"
                style={{ height: '600px' }}
                title="Agreement PDF"
              />
            </div>
          )}
          {pdfError && <p className="text-sm text-red-600">{pdfError}</p>}

          {/* Agreement */}
          {activeAgreement.rendered_html && (
            <div className="bg-white border border-gray-200 rounded-lg">
              <div className="px-4 py-3 border-b border-gray-100 text-sm font-medium text-gray-700">
                {activeAgreement.status === 'fully_signed' ? 'Signed agreement' : 'Agreement preview'}
              </div>
              <div
                className="p-4 prose prose-sm max-w-none max-h-96 overflow-y-auto text-sm text-gray-700"
                dangerouslySetInnerHTML={{ __html: activeAgreement.rendered_html }}
              />
            </div>
          )}

          {/* Event log */}
          {events.length > 0 && (
            <div className="bg-white border border-gray-200 rounded-lg p-4">
              <h3 className="text-sm font-medium text-gray-700 mb-3">Activity</h3>
              <ul className="space-y-2">
                {events.map(ev => (
                  <li key={ev.id} className="text-xs text-gray-500">
                    <span className="font-medium text-gray-700">{ev.actor}</span> → {STATUS_LABELS[ev.to_status] ?? ev.to_status}
                    <span className="ml-2">{new Date(ev.created_at).toLocaleString()}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* Sign as doula modal */}
      {showSignModal && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl p-6 w-full max-w-sm space-y-4">
            <h3 className="text-base font-semibold text-gray-900">Sign as Doula</h3>
            <div>
              <label className="block text-sm font-medium text-gray-700">Type your full legal name</label>
              <input
                type="text"
                value={signName}
                onChange={e => setSignName(e.target.value)}
                className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
              />
            </div>
            <label className="flex items-start gap-3 cursor-pointer">
              <input
                type="checkbox"
                checked={signAgreed}
                onChange={e => setSignAgreed(e.target.checked)}
                className="mt-0.5 rounded border-gray-300 text-blue-600 focus:ring-blue-500"
              />
              <span className="text-sm text-gray-700">I have reviewed this agreement and agree to its terms.</span>
            </label>
            {signError && <p className="text-sm text-red-600">{signError}</p>}
            <div className="flex gap-3">
              <button
                onClick={handleSignAsDoula}
                disabled={!signName.trim() || !signAgreed || signing}
                className="flex-1 px-4 py-2 rounded bg-blue-600 text-white text-sm font-medium hover:bg-blue-700 disabled:opacity-50"
              >
                {signing ? 'Signing…' : 'Sign'}
              </button>
              <button onClick={() => setShowSignModal(false)} className="px-4 py-2 rounded border border-gray-300 text-gray-700 text-sm font-medium">
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Send modal */}
      {showSendModal && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl p-6 w-full max-w-sm space-y-4">
            <h3 className="text-base font-semibold text-gray-900">Send signing link to client</h3>
            <p className="text-sm text-gray-600">The client will receive a secure link to review and sign the agreement.</p>
            {sendError && <p className="text-sm text-red-600">{sendError}</p>}
            <div className="flex gap-3">
              <button
                onClick={handleSend}
                disabled={sending}
                className="flex-1 px-4 py-2 rounded bg-blue-600 text-white text-sm font-medium hover:bg-blue-700 disabled:opacity-50"
              >
                {sending ? 'Sending…' : 'Send Link'}
              </button>
              <button onClick={() => setShowSendModal(false)} className="px-4 py-2 rounded border border-gray-300 text-gray-700 text-sm font-medium">
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
