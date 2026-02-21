import { LoginForm } from '@/components/auth/LoginForm';
import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'Entrar',
  description: 'Faça login na sua conta para acessar todos os recursos.',
};

export default function LoginPage() {
  return (
    <main className="min-h-screen bg-gradient-to-br from-green-50 to-white flex items-center justify-center px-4 py-12">
      <LoginForm />
    </main>
  );
}
