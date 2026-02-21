import { AzureOpenAI } from 'openai';

// ============================================================
// Azure OpenAI - Integração com IA
// ============================================================
// Cada site pode integrar um assistente de IA customizado.
// Configurável via variáveis de ambiente.
// ============================================================

let client: AzureOpenAI | null = null;

function getClient(): AzureOpenAI {
  if (!client) {
    client = new AzureOpenAI({
      endpoint: process.env.AZURE_OPENAI_ENDPOINT!,
      apiKey: process.env.AZURE_OPENAI_API_KEY!,
      apiVersion: process.env.AZURE_OPENAI_API_VERSION || '2024-02-01',
    });
  }
  return client;
}

export interface ChatMessage {
  role: 'system' | 'user' | 'assistant';
  content: string;
}

export async function chat(
  messages: ChatMessage[],
  options?: {
    maxTokens?: number;
    temperature?: number;
    systemPrompt?: string;
  }
) {
  const aiClient = getClient();
  const deployment = process.env.AZURE_OPENAI_DEPLOYMENT || 'gpt-4o';

  const allMessages: ChatMessage[] = [];

  if (options?.systemPrompt) {
    allMessages.push({
      role: 'system',
      content: options.systemPrompt,
    });
  }

  allMessages.push(...messages);

  const response = await aiClient.chat.completions.create({
    model: deployment,
    messages: allMessages,
    max_tokens: options?.maxTokens || 1000,
    temperature: options?.temperature || 0.7,
  });

  return {
    message: response.choices[0]?.message?.content || '',
    usage: response.usage,
    model: response.model,
  };
}

export async function streamChat(
  messages: ChatMessage[],
  options?: {
    maxTokens?: number;
    temperature?: number;
    systemPrompt?: string;
  }
) {
  const aiClient = getClient();
  const deployment = process.env.AZURE_OPENAI_DEPLOYMENT || 'gpt-4o';

  const allMessages: ChatMessage[] = [];

  if (options?.systemPrompt) {
    allMessages.push({
      role: 'system',
      content: options.systemPrompt,
    });
  }

  allMessages.push(...messages);

  const stream = await aiClient.chat.completions.create({
    model: deployment,
    messages: allMessages,
    max_tokens: options?.maxTokens || 1000,
    temperature: options?.temperature || 0.7,
    stream: true,
  });

  return stream;
}
