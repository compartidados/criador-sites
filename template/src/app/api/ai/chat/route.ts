import { NextRequest, NextResponse } from 'next/server';
import { getServerSession } from 'next-auth';
import authOptions from '@/lib/auth';
import { chat, type ChatMessage } from '@/lib/ai';

// ── POST: Chat com IA (Azure OpenAI) ────────────────────

export async function POST(request: NextRequest) {
  try {
    const session = await getServerSession(authOptions);

    if (!session?.user) {
      return NextResponse.json(
        { error: 'Você precisa estar logado.' },
        { status: 401 }
      );
    }

    const { messages, systemPrompt } = await request.json();

    if (!messages || !Array.isArray(messages) || messages.length === 0) {
      return NextResponse.json(
        { error: 'Mensagens são obrigatórias.' },
        { status: 400 }
      );
    }

    // Validar formato das mensagens
    const validMessages: ChatMessage[] = messages.map((msg: any) => ({
      role: msg.role === 'user' ? 'user' : 'assistant',
      content: String(msg.content).slice(0, 5000), // Limitar tamanho
    }));

    const result = await chat(validMessages, {
      systemPrompt:
        systemPrompt ||
        'Você é um assistente útil da Excelverton. Responda em português brasileiro de forma clara e profissional.',
      maxTokens: 1000,
      temperature: 0.7,
    });

    return NextResponse.json({
      message: result.message,
      usage: result.usage,
    });
  } catch (error) {
    console.error('AI Chat error:', error);
    return NextResponse.json(
      { error: 'Erro ao processar mensagem.' },
      { status: 500 }
    );
  }
}
