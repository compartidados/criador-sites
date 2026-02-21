import { NextRequest, NextResponse } from 'next/server';
import { getServerSession } from 'next-auth';
import authOptions from '@/lib/auth';
import { createCheckout, createSubscription } from '@/lib/mercadopago';

// ── POST: Criar checkout de pagamento ───────────────────

export async function POST(request: NextRequest) {
  try {
    const session = await getServerSession(authOptions);

    if (!session?.user?.email) {
      return NextResponse.json(
        { error: 'Você precisa estar logado para comprar.' },
        { status: 401 }
      );
    }

    const { productName, amount, description, isSubscription, frequency } =
      await request.json();

    // Validações
    if (!productName || !amount || amount <= 0) {
      return NextResponse.json(
        { error: 'Produto e valor são obrigatórios.' },
        { status: 400 }
      );
    }

    let result;

    if (isSubscription) {
      result = await createSubscription({
        planName: productName,
        amount,
        frequency: frequency || 'monthly',
        buyerEmail: session.user.email,
        externalReference: `sub_${(session.user as any).id}_${Date.now()}`,
      });
    } else {
      result = await createCheckout({
        productName,
        amount,
        description: description || productName,
        buyerEmail: session.user.email,
        externalReference: `pay_${(session.user as any).id}_${Date.now()}`,
      });
    }

    return NextResponse.json({
      init_point: result.init_point,
      id: result.id,
    });
  } catch (error) {
    console.error('Checkout error:', error);
    return NextResponse.json(
      { error: 'Erro ao criar pagamento.' },
      { status: 500 }
    );
  }
}
