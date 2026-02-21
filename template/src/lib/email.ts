import nodemailer from 'nodemailer';
import { prisma } from '@/lib/db';
import crypto from 'crypto';

// ============================================================
// Serviço de Email - Verificação Custom
// ============================================================
// Usa SMTP do HostGator para enviar emails de verificação.
// Gera código numérico de 6 dígitos + link com token.
// ============================================================

const transporter = nodemailer.createTransport({
  host: process.env.SMTP_HOST || 'mail.excelverton.com.br',
  port: parseInt(process.env.SMTP_PORT || '465'),
  secure: true,
  auth: {
    user: process.env.SMTP_USER,
    pass: process.env.SMTP_PASS,
  },
});

// ── Gerar código de verificação ──────────────────────────

function generateVerificationCode(): string {
  return Math.floor(100000 + Math.random() * 900000).toString();
}

function generateVerificationToken(): string {
  return crypto.randomBytes(32).toString('hex');
}

// ── Enviar email de verificação ──────────────────────────

export async function sendVerificationEmail(userId: string, email: string) {
  const code = generateVerificationCode();
  const token = generateVerificationToken();
  const expiresAt = new Date(Date.now() + 30 * 60 * 1000); // 30 minutos

  // Salvar no banco
  await prisma.emailVerification.create({
    data: {
      userId,
      email,
      code,
      token,
      expiresAt,
    },
  });

  const siteUrl = process.env.NEXT_PUBLIC_SITE_URL || 'https://excelverton.com.br';
  const siteName = process.env.NEXT_PUBLIC_SITE_NAME || 'Excelverton';
  const verificationLink = `${siteUrl}/api/auth/verify-email?token=${token}`;

  // Enviar email
  await transporter.sendMail({
    from: `"${siteName}" <${process.env.SMTP_USER}>`,
    to: email,
    subject: `Código de verificação: ${code} - ${siteName}`,
    html: `
      <!DOCTYPE html>
      <html>
      <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
      </head>
      <body style="font-family: 'Segoe UI', Arial, sans-serif; background-color: #f8fafc; margin: 0; padding: 20px;">
        <div style="max-width: 480px; margin: 0 auto; background: white; border-radius: 12px; padding: 40px; box-shadow: 0 4px 6px rgba(0,0,0,0.07);">
          <div style="text-align: center; margin-bottom: 30px;">
            <h1 style="color: #16a34a; font-size: 24px; margin: 0;">${siteName}</h1>
          </div>
          
          <h2 style="color: #1e293b; font-size: 20px; text-align: center; margin-bottom: 10px;">
            Verificação de Email
          </h2>
          
          <p style="color: #64748b; text-align: center; font-size: 14px; margin-bottom: 30px;">
            Use o código abaixo para verificar seu email:
          </p>
          
          <div style="background: #f1f5f9; border-radius: 8px; padding: 20px; text-align: center; margin-bottom: 30px;">
            <span style="font-size: 36px; font-weight: bold; letter-spacing: 8px; color: #1e293b; font-family: monospace;">
              ${code}
            </span>
          </div>
          
          <p style="color: #64748b; text-align: center; font-size: 14px; margin-bottom: 20px;">
            Ou clique no link abaixo:
          </p>
          
          <div style="text-align: center; margin-bottom: 30px;">
            <a href="${verificationLink}" 
               style="display: inline-block; background: #16a34a; color: white; padding: 12px 32px; border-radius: 8px; text-decoration: none; font-weight: 600;">
              Verificar Email
            </a>
          </div>
          
          <p style="color: #94a3b8; text-align: center; font-size: 12px;">
            Este código expira em 30 minutos.
            <br>Se você não solicitou esta verificação, ignore este email.
          </p>
        </div>
      </body>
      </html>
    `,
  });

  return { code, token };
}

// ── Verificar código ─────────────────────────────────────

export async function verifyEmailCode(email: string, code: string) {
  const verification = await prisma.emailVerification.findFirst({
    where: {
      email,
      code,
      used: false,
      expiresAt: { gt: new Date() },
    },
    orderBy: { createdAt: 'desc' },
  });

  if (!verification) {
    return { success: false, error: 'Código inválido ou expirado.' };
  }

  // Marcar como usado
  await prisma.emailVerification.update({
    where: { id: verification.id },
    data: { used: true },
  });

  // Marcar email como verificado
  await prisma.user.update({
    where: { id: verification.userId },
    data: { emailVerified: new Date() },
  });

  return { success: true };
}

// ── Verificar por token (link) ───────────────────────────

export async function verifyEmailToken(token: string) {
  const verification = await prisma.emailVerification.findFirst({
    where: {
      token,
      used: false,
      expiresAt: { gt: new Date() },
    },
  });

  if (!verification) {
    return { success: false, error: 'Link inválido ou expirado.' };
  }

  await prisma.emailVerification.update({
    where: { id: verification.id },
    data: { used: true },
  });

  await prisma.user.update({
    where: { id: verification.userId },
    data: { emailVerified: new Date() },
  });

  return { success: true };
}
