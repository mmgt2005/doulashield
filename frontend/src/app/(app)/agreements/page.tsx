'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import axios from 'axios'
import { getAccessToken } from '@/lib/auth'
import { useAuthStore } from '@/store/auth-store'
import { Patient } from '@/types/domain'

export default function AgreementsPage() {
  const { isAuthenticated } = useAuthStore()
  const [patients, setPatients] = useState<Patient[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!isAuthenticated) return
    axios.get<Patient[]>(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/patients`, {
      headers: { Authorization: `Bearer ${getAccessToken()}` },
    })
      .then(r => setPatients(r.data))
      .catch(() => setError('Could not load clients.'))
      .finally(() => setLoading(false))
  }, [isAuthenticated])

  if (loading) return <div className="p-6 text-sm text-gray-500">Loading…</div>
  if (error) return <div className="p-6 text-sm text-red-600">{error}</div>

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold text-gray-900">Service Agreements</h1>
        <Link
          href="/settings/service-agreement"
          className="text-sm text-blue-600 hover:underline"
        >
          Agreement profile settings →
        </Link>
      </div>

      <p className="text-sm text-gray-500">
        Select a client to view or manage their service agreement.
      </p>

      {patients.length === 0 ? (
        <div className="bg-gray-50 rounded-lg border border-gray-200 p-8 text-center">
          <p className="text-sm text-gray-500">No clients yet.</p>
          <Link href="/clients" className="mt-2 inline-block text-sm text-blue-600 hover:underline">
            Go to clients →
          </Link>
        </div>
      ) : (
        <div className="bg-white border border-gray-200 rounded-lg divide-y divide-gray-100">
          {patients.map(p => (
            <div key={p.id} className="flex items-center justify-between px-4 py-3 hover:bg-gray-50">
              <div>
                <p className="text-sm font-medium text-gray-900">{p.name}</p>
                <p className="text-xs text-gray-500 mt-0.5">
                  {p.mco ? p.mco : 'No MCO'} · {p.eligibility_status ?? 'Not checked'}
                </p>
              </div>
              <Link
                href={`/clients/${p.id}/agreement`}
                className="text-sm text-blue-600 hover:underline"
              >
                View agreement →
              </Link>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
