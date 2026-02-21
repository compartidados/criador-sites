'use client';

import { useState } from 'react';
import { trackEvent } from '@/components/analytics/GoogleAnalytics';

interface CheckoutButtonProps {
  productName: string;
  amount: number;
  description?: string;
  isSubscription?: boolean;
  frequency?: 'monthly' | 'yearly';
  className?: string;
  children?: React.ReactNode;
}

export function CheckoutButton({
  productName,
  amount,
  description,
  isSubscription = false,
  frequency = 'monthly',
  className = '',
  children,
}: CheckoutButtonProps) {
  const [loading, setLoading] = useState(false);

  const handleCheckout = async () => {
    setLoading(true);

    try {
      trackEvent('checkout_initiated', 'payment', productName, amount);

      const res = await fetch('/api/payments/checkout', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          productName,
          amount,
          description: description || productName,
          isSubscription,
          frequency,
        }),
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error || 'Erro ao criar checkout');
      }

      // Redireciona para o Mercado Pago
      if (data.init_point) {
        trackEvent('checkout_redirect', 'payment', productName);
        window.location.href = data.init_point;
      }
    } catch (error) {
      trackEvent('checkout_error', 'payment', productName);
      console.error('Checkout error:', error);
      alert('Erro ao processar pagamento. Tente novamente.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <button
      onClick={handleCheckout}
      disabled={loading}
      className={`bg-blue-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-blue-700 transition-colors disabled:opacity-50 ${className}`}
    >
      {loading
        ? 'Processando...'
        : children || `${isSubscription ? 'Assinar' : 'Comprar'} - R$ ${amount.toFixed(2)}`}
    </button>
  );
}
