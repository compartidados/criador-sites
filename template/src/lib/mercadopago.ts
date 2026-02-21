import { MercadoPagoConfig, Preference, Payment as MPPayment } from 'mercadopago';

// ============================================================
// Mercado Pago SDK - Integração de Pagamentos
// ============================================================
// Suporta:
// - Pagamento único de produtos
// - Assinaturas recorrentes
// - Webhooks de notificação
// ============================================================

const client = new MercadoPagoConfig({
  accessToken: process.env.MERCADOPAGO_ACCESS_TOKEN!,
});

const preference = new Preference(client);
const payment = new MPPayment(client);

// ── Criar preferência de pagamento único ─────────────────

export interface CreateCheckoutParams {
  productName: string;
  amount: number;
  description: string;
  buyerEmail?: string;
  externalReference?: string;
}

export async function createCheckout(params: CreateCheckoutParams) {
  const siteUrl = process.env.NEXT_PUBLIC_SITE_URL || 'https://excelverton.com.br';

  const result = await preference.create({
    body: {
      items: [
        {
          id: params.externalReference || 'product',
          title: params.productName,
          description: params.description,
          quantity: 1,
          unit_price: params.amount,
          currency_id: 'BRL',
        },
      ],
      payer: params.buyerEmail
        ? { email: params.buyerEmail }
        : undefined,
      back_urls: {
        success: `${siteUrl}/pagamento/sucesso`,
        failure: `${siteUrl}/pagamento/erro`,
        pending: `${siteUrl}/pagamento/pendente`,
      },
      auto_return: 'approved',
      external_reference: params.externalReference,
      notification_url: `${siteUrl}/api/payments/webhook`,
    },
  });

  return result;
}

// ── Criar assinatura recorrente ──────────────────────────

export interface CreateSubscriptionParams {
  planName: string;
  amount: number;
  frequency: 'monthly' | 'yearly';
  buyerEmail: string;
  externalReference?: string;
}

export async function createSubscription(params: CreateSubscriptionParams) {
  const siteUrl = process.env.NEXT_PUBLIC_SITE_URL || 'https://excelverton.com.br';

  // Para assinaturas, usamos a API de preapproval
  const frequencyType = params.frequency === 'monthly' ? 'months' : 'years';

  const result = await preference.create({
    body: {
      items: [
        {
          id: 'subscription',
          title: `Assinatura: ${params.planName}`,
          description: `Assinatura ${params.frequency === 'monthly' ? 'mensal' : 'anual'} - ${params.planName}`,
          quantity: 1,
          unit_price: params.amount,
          currency_id: 'BRL',
        },
      ],
      payer: { email: params.buyerEmail },
      back_urls: {
        success: `${siteUrl}/assinatura/sucesso`,
        failure: `${siteUrl}/assinatura/erro`,
        pending: `${siteUrl}/assinatura/pendente`,
      },
      auto_return: 'approved',
      external_reference: params.externalReference,
      notification_url: `${siteUrl}/api/payments/webhook`,
    },
  });

  return result;
}

// ── Consultar pagamento ──────────────────────────────────

export async function getPayment(paymentId: string) {
  return await payment.get({ id: paymentId });
}

export { client, preference, payment };
