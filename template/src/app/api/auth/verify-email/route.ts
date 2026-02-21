import { NextRequest, NextResponse } from 'next/server';
import { verifyEmailCode, verifyEmailToken } from '@/lib/email';

// ── POST: Verificar por código numérico ─────────────────

export async function POST(request: NextRequest) {
  try {
    const { email, code } = await request.json();

    if (!email || !code) {
      return NextResponse.json(
        { error: 'Email e código são obrigatórios.' },
        { status: 400 }
      );
    }

    const result = await verifyEmailCode(email, code);

    if (!result.success) {
      return NextResponse.json(
        { error: result.error },
        { status: 400 }
      );
    }

    return NextResponse.json(
      { message: 'Email verificado com sucesso!' },
      { status: 200 }
    );
  } catch (error) {
    console.error('Verify email error:', error);
    return NextResponse.json(
      { error: 'Erro interno do servidor.' },
      { status: 500 }
    );
  }
}

// ── GET: Verificar por link (token) ─────────────────────

export async function GET(request: NextRequest) {
  try {
    const token = request.nextUrl.searchParams.get('token');

    if (!token) {
      return NextResponse.redirect(new URL('/login?error=invalid_token', request.url));
    }

    const result = await verifyEmailToken(token);

    if (!result.success) {
      return NextResponse.redirect(new URL('/login?error=expired_token', request.url));
    }

    return NextResponse.redirect(new URL('/login?verified=true', request.url));
  } catch (error) {
    console.error('Verify token error:', error);
    return NextResponse.redirect(new URL('/login?error=server_error', request.url));
  }
}
