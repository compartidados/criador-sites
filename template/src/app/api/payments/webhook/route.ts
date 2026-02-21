import { NextRequest, NextResponse } from 'next/server';
import { getPayment } from '@/lib/mercadopago';
import { prisma } from '@/lib/db';

// ── POST: Webhook do Mercado Pago ───────────────────────

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();

    // Verificar tipo de notificação
    if (body.type === 'payment') {
      const paymentId = body.data?.id;

      if (!paymentId) {
        return NextResponse.json({ received: true }, { status: 200 });
      }

      // Consultar pagamento no Mercado Pago
      const mpPayment = await getPayment(paymentId.toString());

      // Extrair dados
      const externalReference = mpPayment.external_reference || '';
      const userId = externalReference.split('_')[1] || null;

      if (userId) {
        // Salvar/atualizar pagamento no banco
        await prisma.payment.upsert({
          where: { mercadoPagoId: paymentId.toString() },
          update: {
            status: mpPayment.status || 'unknown',
            paymentMethod: mpPayment.payment_method_id || null,
            installments: mpPayment.installments || 1,
          },
          create: {
            userId,
            mercadoPagoId: paymentId.toString(),
            status: mpPayment.status || 'pending',
            amount: mpPayment.transaction_amount || 0,
            currency: mpPayment.currency_id || 'BRL',
            description: mpPayment.description || null,
            paymentMethod: mpPayment.payment_method_id || null,
            installments: mpPayment.installments || 1,
            externalReference,
          },
        });
      }

      console.log(`[Webhook] Payment ${paymentId}: ${mpPayment.status}`);
    }

    return NextResponse.json({ received: true }, { status: 200 });
  } catch (error) {
    console.error('Webhook error:', error);
    // Sempre retorna 200 para o Mercado Pago não reenviar
    return NextResponse.json({ received: true }, { status: 200 });
  }
}
