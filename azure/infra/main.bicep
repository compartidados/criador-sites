// ============================================================
// Azure Infrastructure as Code - Excelverton Site Creator
// ============================================================
// Deploy: az deployment group create -g excelverton-rg -f main.bicep
// ============================================================

@description('Localização dos recursos')
param location string = 'eastus2'

@description('Nome do projeto')
param projectName string = 'excelverton'

@description('Senha do admin PostgreSQL')
@secure()
param postgresAdminPassword string

@description('SKU do PostgreSQL (B_Standard_B1ms para custo baixo)')
param postgresSku string = 'Standard_B1ms'

@description('Tier do PostgreSQL')
param postgresTier string = 'Burstable'

// ── PostgreSQL Flexible Server ──────────────────────────

resource postgresServer 'Microsoft.DBforPostgreSQL/flexibleServers@2023-03-01-preview' = {
  name: '${projectName}-db'
  location: location
  sku: {
    name: postgresSku
    tier: postgresTier
  }
  properties: {
    version: '16'
    administratorLogin: '${projectName}admin'
    administratorLoginPassword: postgresAdminPassword
    storage: {
      storageSizeGB: 32
      autoGrow: 'Enabled'
    }
    backup: {
      backupRetentionDays: 7
      geoRedundantBackup: 'Disabled'
    }
    highAvailability: {
      mode: 'Disabled'
    }
    // PgBouncer para connection pooling (scraping com muitas conexões)
    // Ativado via parâmetros do servidor
  }
}

// Firewall: permitir Azure services
resource postgresFirewall 'Microsoft.DBforPostgreSQL/flexibleServers/firewallRules@2023-03-01-preview' = {
  parent: postgresServer
  name: 'AllowAzureServices'
  properties: {
    startIpAddress: '0.0.0.0'
    endIpAddress: '0.0.0.0'
  }
}

// Database principal
resource postgresDb 'Microsoft.DBforPostgreSQL/flexibleServers/databases@2023-03-01-preview' = {
  parent: postgresServer
  name: '${projectName}'
  properties: {
    charset: 'UTF8'
    collation: 'en_US.utf8'
  }
}

// ── PgBouncer Config (connection pooling para scraping) ──

resource pgBouncerConfig 'Microsoft.DBforPostgreSQL/flexibleServers/configurations@2023-03-01-preview' = {
  parent: postgresServer
  name: 'pgbouncer.enabled'
  properties: {
    value: 'true'
    source: 'user-override'
  }
}

// ── Function App (Validação + AI Agent) ─────────────────

resource storageAccount 'Microsoft.Storage/storageAccounts@2023-01-01' = {
  name: '${projectName}funcstorage'
  location: location
  sku: {
    name: 'Standard_LRS'
  }
  kind: 'StorageV2'
}

resource appServicePlan 'Microsoft.Web/serverfarms@2023-01-01' = {
  name: '${projectName}-func-plan'
  location: location
  sku: {
    name: 'Y1'  // Consumption plan (custo mínimo)
    tier: 'Dynamic'
  }
  kind: 'linux'
  properties: {
    reserved: true
  }
}

resource functionApp 'Microsoft.Web/sites@2023-01-01' = {
  name: '${projectName}-functions'
  location: location
  kind: 'functionapp,linux'
  properties: {
    serverFarmId: appServicePlan.id
    siteConfig: {
      linuxFxVersion: 'PYTHON|3.11'
      appSettings: [
        {
          name: 'AzureWebJobsStorage'
          value: 'DefaultEndpointsProtocol=https;AccountName=${storageAccount.name};EndpointSuffix=${environment().suffixes.storage};AccountKey=${storageAccount.listKeys().keys[0].value}'
        }
        {
          name: 'FUNCTIONS_EXTENSION_VERSION'
          value: '~4'
        }
        {
          name: 'FUNCTIONS_WORKER_RUNTIME'
          value: 'python'
        }
        {
          name: 'AZURE_OPENAI_ENDPOINT'
          value: 'https://tathi-openai.openai.azure.com/'
        }
        {
          name: 'AZURE_OPENAI_DEPLOYMENT'
          value: 'gpt-4o-mini'
        }
        // AZURE_OPENAI_API_KEY deve ser configurado manualmente
      ]
    }
  }
}

// ── Outputs ────────────────────────────────────────────

output postgresHost string = '${postgresServer.name}.postgres.database.azure.com'
output postgresConnectionString string = 'postgresql://${projectName}admin@${postgresServer.name}.postgres.database.azure.com:5432/${projectName}?sslmode=require'
output functionAppUrl string = 'https://${functionApp.properties.defaultHostName}'
output functionAppName string = functionApp.name
output openaiEndpoint string = 'https://tathi-openai.openai.azure.com/'
