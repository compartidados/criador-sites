// ============================================================
// Types compartilhados - Excelverton Site Template
// ============================================================

export interface SiteConfig {
  name: string;
  subdomain: string;
  domain: string;
  description: string;
  type: 'consultoria' | 'curso' | 'loja' | 'portfolio' | 'scraper' | 'custom';
  features: SiteFeature[];
  databaseSchema: string;
  gaProperty: string;
}

export type SiteFeature =
  | 'oauth-google'
  | 'email-verification'
  | 'mercadopago'
  | 'mercadopago-assinatura'
  | 'ai-chat'
  | 'ai-tutor'
  | 'scraping'
  | 'admin-panel';

export interface User {
  id: string;
  name: string | null;
  email: string;
  emailVerified: Date | null;
  image: string | null;
  role: string;
}

export interface PaymentCheckout {
  productName: string;
  amount: number;
  description?: string;
  isSubscription?: boolean;
  frequency?: 'monthly' | 'yearly';
}

export interface ChatRequest {
  messages: {
    role: 'user' | 'assistant';
    content: string;
  }[];
  systemPrompt?: string;
}

export interface ChatResponse {
  message: string;
  usage?: {
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
  };
}

export interface EmailVerificationRequest {
  email: string;
  code: string;
}

export interface ApiResponse<T = any> {
  data?: T;
  error?: string;
  message?: string;
}
