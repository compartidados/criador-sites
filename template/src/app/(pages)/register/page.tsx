import { RegisterForm } from '@/components/auth/RegisterForm';
import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'Criar Conta',
  description: 'Crie sua conta gratuitamente e comece a usar nossos serviços.',
};

export default function RegisterPage() {
  return (
    <main className="min-h-screen bg-gradient-to-br from-green-50 to-white flex items-center justify-center px-4 py-12">
      <RegisterForm />
    </main>
  );
}
