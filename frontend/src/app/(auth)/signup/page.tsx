'use client'

import { useEffect, useState, Suspense } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import { useForm } from 'react-hook-form'
import axios from 'axios'
import { useAuthStore } from '@/store/auth-store'
import { User } from '@/types/domain'

interface FormData {
  first_name: string
  last_name: string
  email: string
  phone: string
  password: string
  confirm_password: string
}

function SignupForm() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const { setUser } = useAuthStore()
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  const { register, handleSubmit, setValue, watch, formState: { errors } } = useForm<FormData>()
  const password = watch('password')

  useEffect(() => {
    const firstName = searchParams.get('first_name')
    const lastName = searchParams.get('last_name')
    const email = searchParams.get('email')
    const phone = searchParams.get('phone')
    if (firstName) setValue('first_name', firstName)
    if (lastName) setValue('last_name', lastName)
    if (email) setValue('email', email)
    if (phone) setValue('phone', phone)
  }, [searchParams, setValue])

  const onSubmit = async (data: FormData) => {
    if (data.password !== data.confirm_password) {
      setError('Passwords do not match.')
      return
    }
    setLoading(true)
    setError(null)
    try {
      const res = await axios.post(
        `${process.env.NEXT_PUBLIC_API_URL}/api/v1/auth/register`,
        {
          first_name: data.first_name,
          last_name: data.last_name,
          email: data.email,
          phone: data.phone || null,
          password: data.password,
        },
        { withCredentials: true }
      )
      const token = res.data.access_token
      const meRes = await axios.get<User>(
        `${process.env.NEXT_PUBLIC_API_URL}/api/v1/auth/me`,
        { headers: { Authorization: `Bearer ${token}` } }
      )
      setUser(meRes.data, token)

      // NurturHer hand-off: after signup redirect into OAuth authorize flow
      const ref = searchParams.get('ref')
      if (ref === 'nurturher') {
        const params = new URLSearchParams(searchParams.toString())
        // Remove non-OAuth params
        params.delete('first_name')
        params.delete('last_name')
        params.delete('email')
        params.delete('phone')
        params.delete('ref')
        router.push(`/oauth/authorize?${params.toString()}`)
      } else {
        router.push('/dashboard')
      }
    } catch (e: unknown) {
      const msg = (e as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(msg ?? 'Sign-up failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const isNurturHer = searchParams.get('ref') === 'nurturher'

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <div className="w-full max-w-sm space-y-6">
        <div className="text-center">
          <img src="/logo.png" alt="DoulaShield" className="mx-auto w-44 h-auto" />
          {isNurturHer ? (
            <p className="mt-3 text-sm text-gray-600">
              Create your DoulaShield account to connect with NurturHer
            </p>
          ) : (
            <p className="mt-3 text-sm text-gray-500">Create your account</p>
          )}
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 bg-white p-6 rounded-lg shadow">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label htmlFor="first_name" className="block text-sm font-medium text-gray-700">First name</label>
              <input
                {...register('first_name', { required: true })}
                id="first_name"
                type="text"
                autoComplete="given-name"
                className="mt-1 block w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
              />
            </div>
            <div>
              <label htmlFor="last_name" className="block text-sm font-medium text-gray-700">Last name</label>
              <input
                {...register('last_name', { required: true })}
                id="last_name"
                type="text"
                autoComplete="family-name"
                className="mt-1 block w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
              />
            </div>
          </div>

          <div>
            <label htmlFor="email" className="block text-sm font-medium text-gray-700">Email</label>
            <input
              {...register('email', { required: true })}
              id="email"
              type="email"
              autoComplete="email"
              className="mt-1 block w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            />
          </div>

          <div>
            <label htmlFor="phone" className="block text-sm font-medium text-gray-700">
              Phone <span className="text-gray-400 font-normal">(optional)</span>
            </label>
            <input
              {...register('phone')}
              id="phone"
              type="tel"
              autoComplete="tel"
              className="mt-1 block w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            />
          </div>

          <div>
            <label htmlFor="password" className="block text-sm font-medium text-gray-700">Password</label>
            <input
              {...register('password', { required: true, minLength: { value: 8, message: 'At least 8 characters' } })}
              id="password"
              type="password"
              autoComplete="new-password"
              className="mt-1 block w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            />
            {errors.password && <p className="mt-1 text-xs text-red-600">{errors.password.message}</p>}
          </div>

          <div>
            <label htmlFor="confirm_password" className="block text-sm font-medium text-gray-700">Confirm password</label>
            <input
              {...register('confirm_password', {
                required: true,
                validate: v => v === password || 'Passwords do not match',
              })}
              id="confirm_password"
              type="password"
              autoComplete="new-password"
              className="mt-1 block w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            />
            {errors.confirm_password && <p className="mt-1 text-xs text-red-600">{errors.confirm_password.message}</p>}
          </div>

          {error && <p className="text-sm text-red-600">{error}</p>}

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? 'Creating account…' : 'Create account'}
          </button>

          <p className="text-center text-xs text-gray-500">
            Already have an account?{' '}
            <a href="/login" className="text-blue-600 hover:underline">Sign in</a>
          </p>
        </form>
      </div>
    </div>
  )
}

export default function SignupPage() {
  return (
    <Suspense>
      <SignupForm />
    </Suspense>
  )
}
