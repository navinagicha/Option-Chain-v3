import axios from 'axios'
import * as otplib from 'otplib'

interface LoginCredentials {
  user_id: string
  password: string
  totp_code: string
  vendor_code?: string
  api_secret?: string
}

interface LoginResponse {
  success: boolean
  session?: string
  user_id?: string
  email?: string
  uname?: string
  prarr?: any[]
  error?: string
  raw_response?: any
}

interface BrokerStatus {
  online: boolean
  status: string
  message: string
  account_details?: {
    user_id: string
    email?: string
    name?: string
    account_type: string
    broker: string
    last_login: string
    session_start: string
  }
}

class LoginManager {
  private session: string | null = null
  private userId: string | null = null
  private api = axios.create({
    baseURL: 'https://api.shoonya.com/NorenWClientTP/',
    timeout: 60000,
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
  })

  generateTOTP(secret: string): string {
    const totp = otplib.totp
    totp.options = { digits: 6, step: 30, algorithm: 'sha1' as any }
    return totp.generate(secret)
  }

  async login(credentials: LoginCredentials): Promise<LoginResponse> {
    try {
      const {
        user_id,
        password,
        totp_code,
        vendor_code = process.env.VENDOR_CODE || 'FA55570_U',
        api_secret = process.env.API_SECRET || '6e37a89e4263758e65262e5e77cb2a0a'
      } = credentials

      const payload = {
        uid: user_id,
        pwd: password,
        factor2: totp_code,
        apk: 'SHOONYA',
        imei: '123456789012345',
        source: 'API',
        vc: vendor_code,
        appkey: api_secret,
        ipaddr: '192.168.1.1',
        session: ''
      }

      const response = await this.api.post('QuickAuth', { jData: JSON.stringify(payload) })

      if (response.data && response.data.stat === 'Ok') {
        this.session = response.data.susertoken
        this.userId = user_id
        return {
          success: true,
          session: this.session,
          user_id: user_id,
          email: response.data.email || '',
          uname: response.data.uname || '',
          prarr: response.data.prarr || []
        }
      }

      return {
        success: false,
        error: response.data?.emsg || 'Login failed',
        raw_response: response.data
      }
    } catch (error: any) {
      return {
        success: false,
        error: error?.message || 'Login request failed',
        raw_response: error
      }
    }
  }

  async getUserDetails(): Promise<any> {
    if (!this.session) return { error: 'No active session' }
    try {
      const payload = { uid: this.userId, actid: this.userId, susertoken: this.session }
      const response = await this.api.post('UserDetails', { jData: JSON.stringify(payload) })
      return response.status === 200 ? response.data : { error: `HTTP ${response.status}` }
    } catch (error: any) {
      return { error: error?.message || 'User details request failed' }
    }
  }

  getStatus(): BrokerStatus {
    if (this.session && this.userId) {
      return {
        online: true,
        status: 'Connected',
        message: 'Logged in',
        account_details: {
          user_id: this.userId,
          account_type: 'Trading',
          broker: 'Shoonya',
          last_login: new Date().toISOString(),
          session_start: new Date().toISOString()
        }
      }
    }
    return { online: false, status: 'Disconnected', message: 'Not logged in' }
  }

  logout(): void {
    this.session = null
    this.userId = null
  }

  adoptSession(userId?: string, session?: string): void {
    if (userId && session) {
      this.userId = userId
      this.session = session
    }
  }

  getSession(): string | null {
    return this.session
  }

  getUserId(): string | null {
    return this.userId
  }
}

export const loginManager = new LoginManager()
export default LoginManager
