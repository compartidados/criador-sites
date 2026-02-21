import Link from 'next/link';

export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-br from-green-50 to-white">
      {/* Hero Section */}
      <header className="relative overflow-hidden">
        <nav className="container mx-auto px-6 py-4 flex justify-between items-center">
          <div className="text-2xl font-bold text-brand">
            {'{{SITE_NAME}}'}
          </div>
          <div className="flex gap-4 items-center">
            <Link
              href="/login"
              className="text-gray-600 hover:text-brand transition-colors"
            >
              Entrar
            </Link>
            <Link
              href="/register"
              className="bg-brand text-white px-6 py-2 rounded-lg hover:bg-brand-dark transition-colors"
            >
              Cadastrar
            </Link>
          </div>
        </nav>

        <div className="container mx-auto px-6 py-20 text-center">
          <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6">
            {'{{SITE_HEADLINE}}'}
          </h1>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto mb-10">
            {'{{SITE_DESCRIPTION}}'}
          </p>
          <div className="flex gap-4 justify-center">
            <Link
              href="/register"
              className="bg-brand text-white px-8 py-3 rounded-lg text-lg font-semibold hover:bg-brand-dark transition-colors shadow-lg"
            >
              Comece Agora
            </Link>
            <Link
              href="#sobre"
              className="border-2 border-brand text-brand px-8 py-3 rounded-lg text-lg font-semibold hover:bg-brand hover:text-white transition-colors"
            >
              Saiba Mais
            </Link>
          </div>
        </div>
      </header>

      {/* Features Section */}
      <section id="sobre" className="py-20 bg-white">
        <div className="container mx-auto px-6">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            Por que escolher a Excelverton?
          </h2>
          <div className="grid md:grid-cols-3 gap-8">
            <FeatureCard
              title="Consultoria Especializada"
              description="Soluções personalizadas para transformar seus dados em resultados."
              icon="📊"
            />
            <FeatureCard
              title="Tecnologia de Ponta"
              description="Utilizamos as melhores ferramentas e tecnologias do mercado."
              icon="🚀"
            />
            <FeatureCard
              title="Suporte Dedicado"
              description="Acompanhamento contínuo para garantir seu sucesso."
              icon="💬"
            />
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-brand">
        <div className="container mx-auto px-6 text-center">
          <h2 className="text-3xl font-bold text-white mb-6">
            Pronto para começar?
          </h2>
          <p className="text-green-100 text-lg mb-8 max-w-xl mx-auto">
            Cadastre-se gratuitamente e descubra como podemos ajudar.
          </p>
          <Link
            href="/register"
            className="bg-white text-brand px-8 py-3 rounded-lg text-lg font-semibold hover:bg-green-50 transition-colors inline-block"
          >
            Criar Conta Gratuita
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-gray-400 py-12">
        <div className="container mx-auto px-6">
          <div className="grid md:grid-cols-3 gap-8">
            <div>
              <h3 className="text-white font-bold text-lg mb-4">{'{{SITE_NAME}}'}</h3>
              <p className="text-sm">
                {'{{SITE_DESCRIPTION}}'}
              </p>
            </div>
            <div>
              <h3 className="text-white font-bold text-lg mb-4">Links</h3>
              <ul className="space-y-2 text-sm">
                <li>
                  <a href="https://excelverton.com.br" className="hover:text-white transition-colors">
                    Excelverton Principal
                  </a>
                </li>
                <li>
                  <Link href="/login" className="hover:text-white transition-colors">
                    Login
                  </Link>
                </li>
                <li>
                  <Link href="/register" className="hover:text-white transition-colors">
                    Cadastro
                  </Link>
                </li>
              </ul>
            </div>
            <div>
              <h3 className="text-white font-bold text-lg mb-4">Contato</h3>
              <ul className="space-y-2 text-sm">
                <li>contato@excelverton.com.br</li>
              </ul>
            </div>
          </div>
          <div className="border-t border-gray-800 mt-8 pt-8 text-center text-sm">
            <p>
              © {new Date().getFullYear()} Excelverton. Todos os direitos reservados.
            </p>
            <p className="mt-2">
              <a href="https://excelverton.com.br" className="hover:text-white transition-colors">
                excelverton.com.br
              </a>
            </p>
          </div>
        </div>
      </footer>
    </main>
  );
}

function FeatureCard({ title, description, icon }: { title: string; description: string; icon: string }) {
  return (
    <div className="p-6 rounded-xl border border-gray-100 hover:shadow-lg transition-shadow">
      <div className="text-4xl mb-4">{icon}</div>
      <h3 className="text-xl font-bold text-gray-900 mb-2">{title}</h3>
      <p className="text-gray-600">{description}</p>
    </div>
  );
}
