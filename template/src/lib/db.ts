import { PrismaClient } from '@prisma/client';

// ============================================================
// Conexão com Azure PostgreSQL Flexible Server
// ============================================================
// Usa connection pooling (PgBouncer) built-in do Azure para
// suportar alta concorrência de sites com scraping.
// ============================================================

const globalForPrisma = globalThis as unknown as {
  prisma: PrismaClient | undefined;
};

export const prisma =
  globalForPrisma.prisma ??
  new PrismaClient({
    log: process.env.NODE_ENV === 'development' ? ['query', 'error', 'warn'] : ['error'],
    datasources: {
      db: {
        url: process.env.DATABASE_URL,
      },
    },
  });

if (process.env.NODE_ENV !== 'production') globalForPrisma.prisma = prisma;

export default prisma;
