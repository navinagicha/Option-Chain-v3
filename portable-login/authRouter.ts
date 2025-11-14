import { Router, type Request, type Response } from 'express'
import { loginManager } from './loginManager.js'

const router = Router()

router.get('/totp', async (req: Request, res: Response): Promise<void> => {
  const secret = process.env.TOTP_SECRET || ''
  const totp = secret ? loginManager.generateTOTP(secret) : ''
  const remainingSeconds = 30 - (Math.floor(Date.now() / 1000) % 30)
  res.json({ success: true, totp, remaining_seconds: remainingSeconds })
})

router.post('/login', async (req: Request, res: Response): Promise<void> => {
  const { user_id, password, totp_code, vendor_code, api_secret } = req.body
  if (!user_id || !password || !totp_code) {
    res.status(400).json({ success: false, error: 'Missing required credentials' })
    return
  }
  const result = await loginManager.login({ user_id, password, totp_code, vendor_code, api_secret })
  if (result.success) {
    res.json({ success: true, message: 'Login successful', session: result.session, user: { user_id: result.user_id, email: result.email, name: result.uname } })
    return
  }
  res.status(401).json({ success: false, error: result.error, details: result.raw_response })
})

router.get('/status', async (req: Request, res: Response): Promise<void> => {
  const status = loginManager.getStatus()
  res.json(status)
})

router.post('/logout', async (req: Request, res: Response): Promise<void> => {
  loginManager.logout()
  res.json({ success: true, message: 'Logout successful' })
})

export default router
