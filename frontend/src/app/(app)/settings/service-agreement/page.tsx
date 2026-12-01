'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { useForm } from 'react-hook-form'
import axios from 'axios'
import { getAccessToken } from '@/lib/auth'
import { useAuthStore } from '@/store/auth-store'

interface ServiceCode {
  code: string
  label: string
  medicaid_covered: boolean
  active: boolean
}

interface AgreementTemplate {
  id: string
  version: number
  legal_name: string
  business_name: string | null
  client_phone: string
  client_email: string
  services: string[]
  prenatal_visits: number | null
  postpartum_visits: number | null
  visit_length: string | null
  labor_support_included: boolean
  postpartum_period_weeks: number | null
  contact_hours: string | null
  response_time: string | null
  on_call_start_week: number | null
  on_call_end: string | null
  backup_doula_name: string | null
  backup_doula_phone: string | null
  accepts_private_pay: boolean
  private_pay_fee_cents: number | null
  deposit_cents: number | null
  payment_schedule: string | null
  refund_terms: string | null
  payment_methods: string[] | null
  insurance_carrier_policy: string | null
  base_text_version: string
  created_at: string
}

interface FormData {
  legal_name: string
  business_name: string
  client_phone: string
  client_email: string
  services: string[]
  prenatal_visits: string
  postpartum_visits: string
  visit_length: string
  labor_support_included: boolean
  postpartum_period_weeks: string
  contact_hours: string
  response_time: string
  on_call_start_week: string
  on_call_end: string
  backup_doula_name: string
  backup_doula_phone: string
  accepts_private_pay: boolean
  private_pay_fee: string
  deposit: string
  payment_schedule: string
  refund_terms: string
  payment_methods: string[]
  insurance_carrier_policy: string
}

const RESPONSE_TIME_OPTIONS = [
  { value: 'same_day', label: 'Same day' },
  { value: 'one_business_day', label: '1 business day' },
  { value: 'two_business_days', label: '2 business days' },
]

const PAYMENT_METHOD_OPTIONS = ['Cash', 'Check', 'Venmo', 'Zelle', 'Credit/Debit Card']

export default function ServiceAgreementSettingsPage() {
  const router = useRouter()
  const { isAuthenticated } = useAuthStore()
  const [serviceCodes, setServiceCodes] = useState<ServiceCode[]>([])
  const [existingTemplate, setExistingTemplate] = useState<AgreementTemplate | null>(null)
  const [loading, setLoading] = useState(true)
  const [saveError, setSaveError] = useState<string | null>(null)
  const [savedVersion, setSavedVersion] = useState<number | null>(null)

  const { register, handleSubmit, watch, setValue, formState: { isSubmitting } } = useForm<FormData>({
    defaultValues: {
      services: [],
      payment_methods: [],
      labor_support_included: false,
      accepts_private_pay: false,
    },
  })

  const selectedServices = watch('services') ?? []
  const laborSupport = watch('labor_support_included')
  const acceptsPrivatePay = watch('accepts_private_pay')
  const hasPrenatal = selectedServices.includes('prenatal_visits')
  const hasPostpartum = selectedServices.includes('postpartum_visits')
  const hasAnyVisits = hasPrenatal || hasPostpartum || laborSupport

  useEffect(() => {
    if (!isAuthenticated) return
    const headers = { Authorization: `Bearer ${getAccessToken()}` }
    const base = process.env.NEXT_PUBLIC_API_URL
    Promise.all([
      axios.get<ServiceCode[]>(`${base}/api/v1/codes/services`),
      axios.get<AgreementTemplate>(`${base}/api/v1/agreements/template`, { headers }).catch(() => ({ data: null })),
    ]).then(([codesRes, templateRes]) => {
      setServiceCodes(codesRes.data.filter(c => c.active))
      const tmpl = templateRes.data
      if (tmpl) {
        setExistingTemplate(tmpl)
        setValue('legal_name', tmpl.legal_name)
        setValue('business_name', tmpl.business_name ?? '')
        setValue('client_phone', tmpl.client_phone)
        setValue('client_email', tmpl.client_email)
        setValue('services', tmpl.services ?? [])
        setValue('prenatal_visits', tmpl.prenatal_visits?.toString() ?? '')
        setValue('postpartum_visits', tmpl.postpartum_visits?.toString() ?? '')
        setValue('visit_length', tmpl.visit_length ?? '')
        setValue('labor_support_included', tmpl.labor_support_included)
        setValue('postpartum_period_weeks', tmpl.postpartum_period_weeks?.toString() ?? '')
        setValue('contact_hours', tmpl.contact_hours ?? '')
        setValue('response_time', tmpl.response_time ?? '')
        setValue('on_call_start_week', tmpl.on_call_start_week?.toString() ?? '')
        setValue('on_call_end', tmpl.on_call_end ?? '')
        setValue('backup_doula_name', tmpl.backup_doula_name ?? '')
        setValue('backup_doula_phone', tmpl.backup_doula_phone ?? '')
        setValue('accepts_private_pay', tmpl.accepts_private_pay)
        setValue('private_pay_fee', tmpl.private_pay_fee_cents != null ? (tmpl.private_pay_fee_cents / 100).toString() : '')
        setValue('deposit', tmpl.deposit_cents != null ? (tmpl.deposit_cents / 100).toString() : '')
        setValue('payment_schedule', tmpl.payment_schedule ?? '')
        setValue('refund_terms', tmpl.refund_terms ?? '')
        setValue('payment_methods', tmpl.payment_methods ?? [])
        setValue('insurance_carrier_policy', tmpl.insurance_carrier_policy ?? '')
      }
    }).finally(() => setLoading(false))
  }, [isAuthenticated, setValue])

  const countMissingRequired = () => {
    const vals = watch()
    let missing = 0
    if (!vals.legal_name) missing++
    if (!vals.client_phone) missing++
    if (!vals.client_email) missing++
    if (!vals.services?.length) missing++
    if (!vals.contact_hours) missing++
    if (!vals.response_time) missing++
    if (!vals.backup_doula_name) missing++
    if (!vals.backup_doula_phone) missing++
    if (hasPrenatal && !vals.prenatal_visits) missing++
    if (hasPostpartum && !vals.postpartum_visits) missing++
    if (hasAnyVisits && !vals.visit_length) missing++
    if (hasPostpartum && !vals.postpartum_period_weeks) missing++
    if (laborSupport && !vals.on_call_start_week) missing++
    if (acceptsPrivatePay && !vals.private_pay_fee) missing++
    if (acceptsPrivatePay && !vals.payment_schedule) missing++
    if (acceptsPrivatePay && !vals.refund_terms) missing++
    return missing
  }

  const onSubmit = async (data: FormData) => {
    setSaveError(null)
    setSavedVersion(null)
    try {
      const payload = {
        legal_name: data.legal_name,
        business_name: data.business_name || null,
        client_phone: data.client_phone,
        client_email: data.client_email,
        services: data.services,
        prenatal_visits: hasPrenatal ? parseInt(data.prenatal_visits) || null : null,
        postpartum_visits: hasPostpartum ? parseInt(data.postpartum_visits) || null : null,
        visit_length: hasAnyVisits ? data.visit_length || null : null,
        labor_support_included: data.labor_support_included,
        postpartum_period_weeks: hasPostpartum ? parseInt(data.postpartum_period_weeks) || null : null,
        contact_hours: data.contact_hours,
        response_time: data.response_time,
        on_call_start_week: laborSupport ? parseInt(data.on_call_start_week) || null : null,
        on_call_end: laborSupport ? data.on_call_end || null : null,
        backup_doula_name: data.backup_doula_name,
        backup_doula_phone: data.backup_doula_phone,
        accepts_private_pay: data.accepts_private_pay,
        private_pay_fee_cents: acceptsPrivatePay && data.private_pay_fee ? Math.round(parseFloat(data.private_pay_fee) * 100) : null,
        deposit_cents: acceptsPrivatePay && data.deposit ? Math.round(parseFloat(data.deposit) * 100) : null,
        payment_schedule: acceptsPrivatePay ? data.payment_schedule || null : null,
        refund_terms: acceptsPrivatePay ? data.refund_terms || null : null,
        payment_methods: acceptsPrivatePay ? data.payment_methods : null,
        insurance_carrier_policy: data.insurance_carrier_policy || null,
      }
      const res = await axios.post<AgreementTemplate>(
        `${process.env.NEXT_PUBLIC_API_URL}/api/v1/agreements/template`,
        payload,
        { headers: { Authorization: `Bearer ${getAccessToken()}` } }
      )
      setExistingTemplate(res.data)
      setSavedVersion(res.data.version)
    } catch {
      setSaveError('Failed to save. Please try again.')
    }
  }

  const toggleService = (code: string) => {
    const current = selectedServices
    if (current.includes(code)) {
      setValue('services', current.filter(c => c !== code))
    } else {
      setValue('services', [...current, code])
    }
  }

  const togglePaymentMethod = (method: string) => {
    const current = (watch('payment_methods') ?? []) as string[]
    if (current.includes(method)) {
      setValue('payment_methods', current.filter(m => m !== method))
    } else {
      setValue('payment_methods', [...current, method])
    }
  }

  if (loading) return <div className="p-6 text-sm text-gray-500">Loading…</div>

  const missingCount = countMissingRequired()

  return (
    <div className="max-w-2xl mx-auto p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-semibold text-gray-900">Service Agreement Profile</h1>
          <p className="text-sm text-gray-500 mt-1">
            Fill in your agreement details once. DoulaShield uses this to generate agreements for each client.
          </p>
        </div>
        <button
          type="button"
          onClick={() => router.back()}
          className="text-sm text-gray-500 hover:text-gray-700"
        >
          ← Back
        </button>
      </div>

      {existingTemplate && (
        <div className="text-xs text-gray-500 bg-gray-50 border border-gray-200 rounded px-3 py-2">
          Version {existingTemplate.version} · Last saved {new Date(existingTemplate.created_at).toLocaleDateString()}
        </div>
      )}

      {missingCount > 0 && (
        <div className="bg-amber-50 border border-amber-200 rounded px-4 py-3 text-sm text-amber-800">
          <strong>{missingCount} required {missingCount === 1 ? 'field' : 'fields'} still needed</strong> before you can generate agreements
        </div>
      )}

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        {/* Business */}
        <section className="bg-white border border-gray-200 rounded-lg p-5 space-y-4">
          <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Business</h2>
          <div>
            <label className="block text-sm font-medium text-gray-700">Legal name <span className="text-red-500">*</span></label>
            <input {...register('legal_name')} type="text" className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Business name <span className="text-gray-400">(optional)</span></label>
            <input {...register('business_name')} type="text" placeholder="DBA name, if any" className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Client-facing phone <span className="text-red-500">*</span></label>
              <input {...register('client_phone')} type="tel" placeholder="+14125550100" className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Client-facing email <span className="text-red-500">*</span></label>
              <input {...register('client_email')} type="email" className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
            </div>
          </div>
        </section>

        {/* Services */}
        <section className="bg-white border border-gray-200 rounded-lg p-5 space-y-3">
          <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Services <span className="text-red-500">*</span></h2>
          <p className="text-xs text-gray-500">Only ticked services appear in a client's agreement.</p>
          <div className="space-y-2">
            {serviceCodes.map(sc => (
              <label key={sc.code} className="flex items-center gap-3 cursor-pointer">
                <input
                  type="checkbox"
                  checked={selectedServices.includes(sc.code)}
                  onChange={() => toggleService(sc.code)}
                  className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                />
                <span className="text-sm text-gray-700">{sc.label}</span>
                {sc.medicaid_covered && <span className="text-xs text-green-600 bg-green-50 px-1.5 py-0.5 rounded">Medicaid</span>}
              </label>
            ))}
          </div>
        </section>

        {/* Package */}
        <section className="bg-white border border-gray-200 rounded-lg p-5 space-y-4">
          <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Package</h2>
          <div className="grid grid-cols-2 gap-4">
            {hasPrenatal && (
              <div>
                <label className="block text-sm font-medium text-gray-700">Prenatal visits <span className="text-red-500">*</span></label>
                <input {...register('prenatal_visits')} type="number" min="1" max="20" className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>
            )}
            {hasPostpartum && (
              <div>
                <label className="block text-sm font-medium text-gray-700">Postpartum visits <span className="text-red-500">*</span></label>
                <input {...register('postpartum_visits')} type="number" min="1" max="20" className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>
            )}
          </div>
          {hasAnyVisits && (
            <div>
              <label className="block text-sm font-medium text-gray-700">Visit length <span className="text-red-500">*</span></label>
              <input {...register('visit_length')} type="text" placeholder="e.g. About 2 hours" className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
            </div>
          )}
          <label className="flex items-center gap-3 cursor-pointer">
            <input {...register('labor_support_included')} type="checkbox" className="rounded border-gray-300 text-blue-600 focus:ring-blue-500" />
            <span className="text-sm text-gray-700">Labor support included</span>
          </label>
          {hasPostpartum && (
            <div>
              <label className="block text-sm font-medium text-gray-700">Postpartum support period (weeks) <span className="text-red-500">*</span></label>
              <input {...register('postpartum_period_weeks')} type="number" min="1" max="52" className="mt-1 w-32 rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
            </div>
          )}
        </section>

        {/* Availability */}
        <section className="bg-white border border-gray-200 rounded-lg p-5 space-y-4">
          <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Availability</h2>
          <div>
            <label className="block text-sm font-medium text-gray-700">Contact hours <span className="text-red-500">*</span></label>
            <input {...register('contact_hours')} type="text" placeholder="e.g. Mon–Fri 9 am–6 pm" className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Response time <span className="text-red-500">*</span></label>
            <select {...register('response_time')} className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500">
              <option value="">Select…</option>
              {RESPONSE_TIME_OPTIONS.map(o => (
                <option key={o.value} value={o.value}>{o.label}</option>
              ))}
            </select>
          </div>
          {laborSupport && (
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">On-call start (week of pregnancy)</label>
                <input {...register('on_call_start_week')} type="number" min="34" max="40" className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">On-call end</label>
                <input {...register('on_call_end')} type="text" placeholder="e.g. until the baby is born" className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>
            </div>
          )}
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Backup doula name <span className="text-red-500">*</span></label>
              <input {...register('backup_doula_name')} type="text" className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Backup doula phone <span className="text-red-500">*</span></label>
              <input {...register('backup_doula_phone')} type="tel" className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
            </div>
          </div>
        </section>

        {/* Private Pay */}
        <section className="bg-white border border-gray-200 rounded-lg p-5 space-y-4">
          <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Private Pay</h2>
          <label className="flex items-center gap-3 cursor-pointer">
            <input {...register('accepts_private_pay')} type="checkbox" className="rounded border-gray-300 text-blue-600 focus:ring-blue-500" />
            <span className="text-sm text-gray-700">I accept private-pay clients</span>
          </label>
          {acceptsPrivatePay && (
            <div className="space-y-4 pl-6 border-l-2 border-gray-100">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700">Total fee ($) <span className="text-red-500">*</span></label>
                  <input {...register('private_pay_fee')} type="number" min="0" step="0.01" className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700">Deposit ($)</label>
                  <input {...register('deposit')} type="number" min="0" step="0.01" className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Payment schedule <span className="text-red-500">*</span></label>
                <input {...register('payment_schedule')} type="text" placeholder="e.g. 50% at signing, 50% at 36 weeks" className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Refund terms <span className="text-red-500">*</span></label>
                <input {...register('refund_terms')} type="text" placeholder="e.g. Deposit non-refundable after 36 weeks" className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Accepted payment methods</label>
                <div className="mt-2 flex flex-wrap gap-3">
                  {PAYMENT_METHOD_OPTIONS.map(m => (
                    <label key={m} className="flex items-center gap-2 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={(watch('payment_methods') ?? []).includes(m)}
                        onChange={() => togglePaymentMethod(m)}
                        className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                      />
                      <span className="text-sm text-gray-700">{m}</span>
                    </label>
                  ))}
                </div>
              </div>
            </div>
          )}
        </section>

        {/* Insurance */}
        <section className="bg-white border border-gray-200 rounded-lg p-5">
          <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide mb-4">Insurance</h2>
          <div>
            <label className="block text-sm font-medium text-gray-700">Carrier and policy number <span className="text-gray-400">(optional)</span></label>
            <input {...register('insurance_carrier_policy')} type="text" placeholder="e.g. NACPM – Policy #12345" className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500" />
          </div>
        </section>

        {saveError && <p className="text-sm text-red-600">{saveError}</p>}
        {savedVersion !== null && (
          <p className="text-sm text-green-700 bg-green-50 border border-green-200 rounded px-3 py-2">
            Agreement profile saved (version {savedVersion})
          </p>
        )}

        <div className="flex gap-3">
          <button
            type="submit"
            disabled={isSubmitting}
            className="px-5 py-2 rounded bg-blue-600 text-white text-sm font-medium hover:bg-blue-700 disabled:opacity-50"
          >
            {isSubmitting ? 'Saving…' : 'Save agreement profile'}
          </button>
        </div>
      </form>
    </div>
  )
}
