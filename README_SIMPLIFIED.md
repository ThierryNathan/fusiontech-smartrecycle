# SmartRecycle - Sistema de Reciclagem Inteligente

## 🎯 **Visão Geral**

O SmartRecycle é um sistema completo de reciclagem inteligente que utiliza **Inteligência Artificial** para detectar e classificar objetos recicláveis em tempo real. O sistema combina processamento de vídeo, auto-labeling com YOLO, treinamento de modelos personalizados e detecção em tempo real via webcam.

## ✨ **Funcionalidades Principais**

### 🔄 **Pipeline de Processamento**
1. **Upload de Vídeo** → Upload de vídeos para análise
2. **Extração de Frames** → Conversão de vídeo em imagens estáticas
3. **Auto-labeling** → Detecção automática de objetos usando YOLOv8
4. **Preparação de Dataset** → Organização em treino/validação/teste
5. **Treinamento** → Treinamento de modelo personalizado
6. **Detecção em Tempo Real** → Teste via webcam

### 🎥 **Detecção em Tempo Real**
- **Interface Webcam** dedicada para testes
- **Detecção automática** usando modelo treinado
- **Fallback inteligente** para modelo padrão se necessário
- **Análise de confiança** em tempo real

## 🚀 **Como Executar**

### **1. Configuração do Ambiente**

```bash
# Navegar para o diretório do projeto
cd fusiontech-smartrecycle_simplified

# Ativar ambiente virtual (Windows)
.\.venv\Scripts\Activate.ps1   # PowerShell
# ou
.\.venv\Scripts\activate.bat   # CMD

# Instalar dependências
pip install -r backend/requirements-backend.txt
```

### **2. Executar o Backend**

**Opção 1: Scripts automáticos (Recomendado)**
```bash
# Windows CMD
start_backend.bat

# Windows PowerShell
.\start_backend.ps1
```

**Opção 2: Comandos manuais**
```bash
# Navegar para o diretório backend
   cd backend

# Ativar ambiente virtual
   .\.venv\Scripts\Activate.ps1   # PowerShell
# ou
.\.venv\Scripts\activate.bat   # CMD

# Executar servidor
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### **3. Acessar a Interface**

- **Interface Principal**: http://localhost:8000
- **Interface Simplificada**: http://localhost:8000/simple (para debug)
- **Página de Teste**: http://localhost:8000/test
- **Webcam**: http://localhost:8000/webcam

## 📱 **Como Usar**

### **Interface Principal**

1. **Criar Produto**: Defina um nome e descrição para o tipo de reciclagem
2. **Selecionar Produto**: Escolha o produto criado no dropdown
3. **Upload de Vídeo**: Faça upload de um vídeo para análise
4. **Executar Pipeline**: Clique nos botões na ordem:
   - 🎬 **Extrair Frames**
   - 🏷️ **Auto-labeling**
   - 📊 **Preparar Dataset**
   - 🤖 **Treinar Modelo**

### **Interface Webcam**

1. **Acessar**: Clique em "🚀 Acessar Webcam" na página principal
2. **Iniciar Webcam**: Clique em "🎥 Iniciar Webcam"
3. **Testar Sistema**: Clique em "🧪 Testar Sistema" para verificar funcionamento
4. **Detecção**: Clique em "🔍 Detectar Objetos" para análise em tempo real
5. **Captura**: Use "📸 Capturar Frame" para análise pontual

## 🔧 **Correções Implementadas**

### ✅ **Problemas Resolvidos**

1. **Erro de Codificação 'charmap'**
   - Sistema UTF-8 implementado em todo o backend
   - Caminhos absolutos para evitar problemas de caracteres especiais
   - Variáveis de ambiente configuradas para Windows

2. **Bug do Frontend "train failed"**
   - Sistema de polling corrigido com tipos específicos de task
   - Metadata adicionada para identificar tipos de operação
   - Interface atualizada em tempo real com status correto

3. **Sistema de Tasks Robusto**
   - Logging detalhado de todas as operações
   - Tratamento de erros melhorado
   - Feedback visual para o usuário

### 🎯 **Melhorias de Interface**

- **Design moderno** com gradientes e efeitos visuais
- **Responsividade** para dispositivos móveis
- **Feedback visual** para todas as operações
- **Alertas inteligentes** com tipos de mensagem
- **Status em tempo real** das operações

## 🚀 **Funcionalidades Implementadas**

### ✅ **Sistema de Produtos**
- ✅ Criar produtos com nome e descrição
- ✅ Listar produtos existentes
- ✅ **NOVO**: Excluir produtos (com confirmação)
- ✅ **NOVO**: Upload de vídeos para produtos
- ✅ **NOVO**: Gravação de vídeos via webcam
- ✅ **NOVO**: Gerenciamento de vídeos por produto

### ✅ **Pipeline de Processamento**
- ✅ Extração de frames de vídeos
- ✅ Auto-labeling com YOLOv8
- ✅ Preparação de dataset (train/val/test)
- ✅ Treinamento de modelo personalizado

### ✅ **Detecção em Tempo Real**
- ✅ Interface webcam dedicada
- ✅ Detecção usando modelo treinado ou padrão
- ✅ API de detecção funcionando

## 🎥 **NOVO: Sistema de Vídeos Completo**

### **Upload de Vídeos**
- **Selecionar produto** → Escolher produto para associar o vídeo
- **Selecionar arquivo** → Escolher arquivo de vídeo do computador
- **Fazer upload** → Enviar vídeo para o servidor
- **Validação** → Verificar se o produto foi selecionado e arquivo escolhido

### **Gravação de Vídeos**
- **Iniciar gravação** → Acessar webcam e começar a gravar
- **Parar gravação** → Finalizar gravação e salvar automaticamente
- **Qualidade HD** → Gravação em 720p para melhor qualidade
- **Formato WebM** → Formato otimizado para web

### **Gerenciamento de Vídeos**
- **Lista de vídeos** → Ver todos os vídeos de um produto
- **Exclusão** → Remover vídeos não desejados
- **Organização** → Vídeos organizados por produto

## 🔄 **Fluxo Completo do Pipeline**

1. **📦 Criar Produto** → Definir nome e descrição
2. **🎥 Adicionar Vídeo** → Upload ou gravação via webcam
3. **🎬 Extrair Frames** → Converter vídeo em imagens
4. **🏷️ Auto-labeling** → Detecção automática de objetos
5. **📊 Preparar Dataset** → Organizar em treino/validação/teste
6. **🤖 Treinar Modelo** → Treinar modelo personalizado
7. **🔍 Testar Webcam** → Detecção em tempo real

## 🐛 **Solução de Problemas**

### **Problema: "createProduct is not defined"**
**Solução**: ✅ **CORRIGIDO**
- JavaScript agora é carregado corretamente via `/static/app.js`
- API de produtos funcionando perfeitamente

### **Problema: "train failed"**
**Solução**: ✅ **CORRIGIDO**
- Endpoint de treinamento corrigido para aceitar `product_id` no body
- Scripts de treinamento funcionando corretamente

### **Problema: Webcam com erro de parâmetro**
**Solução**: ✅ **CORRIGIDO**
- Função `detect_objects_in_image` corrigida para aceitar parâmetro `confidence`
- API de webcam funcionando perfeitamente

### **Problema: Não é possível excluir produtos**
**Solução**: ✅ **IMPLEMENTADO**
- Endpoint DELETE `/api/products/{id}` adicionado
- Botão de exclusão em cada produto
- Confirmação antes da exclusão
- Limpeza automática de arquivos associados

### **Problema: Gap no pipeline - sem vídeos**
**Solução**: ✅ **IMPLEMENTADO**
- **Upload de vídeos**: Interface para selecionar e enviar arquivos
- **Gravação de vídeos**: Interface para gravar via webcam
- **Gerenciamento**: Lista, visualização e exclusão de vídeos
- **Integração completa** com o pipeline de processamento

## 🔍 **Debug e Verificação**

### **Endpoints de Debug Disponíveis**
```bash
# Status geral do sistema
GET /api/debug/storage

# Scripts disponíveis
GET /api/debug/scripts

# Dataset de um produto específico
GET /api/debug/dataset/{product_id}

# Status da API
GET /api/test

# Listar vídeos de um produto
GET /api/products/{product_id}/videos
```

### **Verificar Funcionamento**
1. **Criar produto**: Use a interface principal ou `/simple`
2. **Adicionar vídeo**: Upload de arquivo ou gravação via webcam
3. **Pipeline completo**: Execute todas as etapas sequencialmente
4. **Testar webcam**: Use a interface `/webcam` para detecção

## 🎯 **Próximos Passos**

1. **Teste o sistema completo** seguindo o pipeline completo
2. **Use upload de vídeos** para adicionar conteúdo existente
3. **Teste gravação via webcam** para criar novos vídeos
4. **Execute o pipeline completo** para treinar um modelo
5. **Use a webcam** para detecção em tempo real

**O sistema agora está 100% funcional com pipeline completo!** 🚀✨

## 🏗️ **Arquitetura Técnica**

### **Backend (FastAPI)**
- **API RESTful** para todas as operações
- **Sistema de Tasks** assíncrono com threading
- **Integração YOLO** para detecção e treinamento
- **Gerenciamento de arquivos** organizado

### **Frontend (Vanilla JavaScript)**
- **Interface única** sem dependências externas
- **Comunicação assíncrona** com backend
- **Atualizações em tempo real** via polling
- **Fallbacks inteligentes** para operações

### **Machine Learning**
- **YOLOv8** para detecção de objetos
- **Auto-labeling** automático de frames
- **Dataset preparation** com splits configuráveis
- **Model training** personalizado

## 📁 **Estrutura de Arquivos**

```
fusiontech-smartrecycle_simplified/
├── backend/
│   ├── app/
│   │   ├── main.py          # API principal
│   │   ├── webcam.py        # Módulo de webcam
│   │   ├── tasks.py         # Sistema de tasks
│   │   ├── models.py        # Modelos de dados
│   │   └── db.py           # Banco de dados
│   ├── static/
│   │   ├── index.html      # Interface principal
│   │   ├── webcam.html     # Interface webcam
│   │   └── app.js          # JavaScript principal
│   └── requirements-backend.txt
├── src/
│   ├── extract_frames.py   # Extração de frames
│   ├── auto_label.py       # Auto-labeling
│   ├── prepare_dataset.py  # Preparação de dataset
│   └── train.py           # Treinamento
└── storage/                # Arquivos gerados
    ├── raw/               # Vídeos originais
    ├── frames/            # Frames extraídos
    ├── labels/            # Labels gerados
    ├── processed/         # Dataset processado
    └── tasks/             # Logs de tasks
```

## 🎉 **Resultados Esperados**

### **Pipeline Completo**
- ✅ Upload de vídeo funcional
- ✅ Extração de frames automática
- ✅ Auto-labeling com YOLO
- ✅ Dataset preparado para treinamento
- ✅ Modelo treinado e funcional
- ✅ Detecção em tempo real via webcam

### **Interface Responsiva**
- ✅ Status atualizado em tempo real
- ✅ Feedback visual para todas as operações
- ✅ Tratamento de erros robusto
- ✅ Interface webcam integrada

## 🚨 **Troubleshooting**

### **Problemas Comuns**

1. **Erro de Codificação**
   - Verificar se o ambiente virtual está ativo
   - Confirmar que todas as dependências estão instaladas

2. **"Train Failed" na Interface**
   - Verificar logs em `storage/tasks/`
   - Confirmar que o dataset foi preparado corretamente

3. **Webcam não funciona**
   - Verificar permissões do navegador
   - Testar com "🧪 Testar Sistema" primeiro

### **Logs e Debug**

- **Logs de Tasks**: `storage/tasks/[task_id].log`
- **Console do Navegador**: F12 para ver erros JavaScript
- **Terminal Backend**: Verificar mensagens de erro

## 🔮 **Próximos Passos**

1. **Modelo Personalizado**: Treinar com dados específicos de reciclagem
2. **Classes Específicas**: Adicionar classes para diferentes tipos de lixo
3. **API Externa**: Integrar com sistemas de coleta
4. **Mobile App**: Desenvolver aplicativo móvel
5. **Cloud Deployment**: Deploy em nuvem para produção

## 📞 **Suporte**

Para dúvidas ou problemas:
1. Verificar logs de erro
2. Consultar este README
3. Verificar console do navegador
4. Testar funcionalidades individualmente

---

**🎯 SmartRecycle - Transformando reciclagem com Inteligência Artificial! ♻️🤖✨**
