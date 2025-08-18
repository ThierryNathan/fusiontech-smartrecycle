# 🎥 Guia Completo do Módulo Webcam - SmartRecycle

## 📋 **Como Deve Funcionar**

### **Fluxo Ideal do Sistema**

1. **Pipeline Completo (Pré-requisito)**:
   ```
   Criar Produto → Upload Vídeo → Extrair Frames → Auto-labeling → Preparar Dataset → Treinar Modelo
   ```

2. **Uso da Webcam**:
   ```
   Acessar /webcam → Iniciar Webcam → Detectar Objetos → Ver Resultados em Tempo Real
   ```

## 🚀 **Passo a Passo para Testar Corretamente**

### **1. Verificar se o Pipeline foi Executado**

Primeiro, certifique-se de que você treinou um modelo:

```bash
# Iniciar servidor
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Acesse: http://localhost:8000

1. **Criar um produto** (ex: "Garrafas de Plástico")
2. **Fazer upload de um vídeo** ou gravar via webcam
3. **Executar todo o pipeline**:
   - Extrair Frames
   - Auto-labeling  
   - Preparar Dataset
   - Treinar Modelo

### **2. Verificar Status do Modelo**

```bash
curl http://localhost:8000/api/webcam/model-status
```

Deve retornar:
```json
{
  "model_available": true,
  "model_path": "caminho/para/best.pt",
  "status": "ready"
}
```

### **3. Testar a Interface Webcam**

1. **Acessar**: http://localhost:8000/webcam
2. **Permitir acesso à câmera** quando o navegador solicitar
3. **Clicar em "🧪 Testar Sistema"** primeiro
4. **Clicar em "🎥 Iniciar Webcam"**
5. **Clicar em "🔍 Detectar Objetos"** para análise contínua
6. **Ou usar "📸 Capturar Frame"** para análise única

## 🎯 **O Que Você Deve Ver**

### **Interface Webcam Funcionando**

1. **Vídeo da webcam** aparece na tela
2. **Botões ficam ativos** conforme você avança
3. **Status atualiza** em tempo real:
   - "Webcam iniciada com sucesso!"
   - "Detecção ativa - Analisando frames..."
   - "Detecção com modelo treinado - X objetos encontrados"

### **Detecções Esperadas**

Quando você mostrar objetos para a webcam:

```
🔍 Detecções em Tempo Real
├── garrafa_detectada (85.2%) - 14:23:45
├── pessoa_detectada (92.1%) - 14:23:47  
└── celular_detectado (78.3%) - 14:23:50
```

## 🐛 **Troubleshooting - Problemas Comuns**

### **1. "Nenhum objeto detectado"**

**Possíveis causas:**
- Modelo não foi treinado ainda (usar modelo padrão YOLO)
- Objetos não estão bem visíveis
- Iluminação ruim
- Confiança muito alta

**Soluções:**
- Certificar que completou o pipeline de treinamento
- Melhorar iluminação
- Aproximar objetos da câmera
- Usar objetos que o YOLO padrão reconhece (pessoas, carros, etc.)

### **2. "Erro ao acessar webcam"**

**Possíveis causas:**
- Permissão negada no navegador
- Webcam sendo usada por outro aplicativo
- Problema de drivers

**Soluções:**
- Permitir acesso à câmera no navegador
- Fechar outros apps que usam a webcam
- Atualizar drivers da webcam

### **3. "Erro na detecção"**

**Possíveis causas:**
- Dependências não instaladas
- Problema com modelo treinado
- Erro de encoding/path

**Soluções:**
```bash
# Instalar dependências
pip install ultralytics opencv-python pillow numpy

# Verificar debug
curl http://localhost:8000/api/webcam/debug
```

## 🧪 **Testes Manuais Recomendados**

### **Teste 1: Sistema Básico**
```bash
curl -X POST http://localhost:8000/api/webcam/test-detection
```
Deve retornar: `"success": true`

### **Teste 2: Modelo**
```bash
curl http://localhost:8000/api/webcam/model-status
```
Deve mostrar modelo disponível

### **Teste 3: Interface**
1. Acesse: http://localhost:8000/webcam
2. Abra o Console do navegador (F12)
3. Clique em "Testar Sistema"
4. Verifique se não há erros no console

## 📱 **Dicas para Melhor Detecção**

### **Objetos que o YOLO Padrão Reconhece**
- Pessoas
- Carros/veículos
- Animais (gatos, cachorros)
- Objetos comuns (celulares, livros, garrafas)
- Frutas (maçã, banana, laranja)

### **Condições Ideais**
- **Iluminação**: Boa luz natural ou artificial
- **Fundo**: Contraste com o objeto
- **Distância**: 50cm a 2m da câmera
- **Movimento**: Objetos estáticos ou movimento lento

### **Se Seu Modelo Foi Treinado**
- Use objetos similares aos do vídeo de treinamento
- Mesmas condições de iluminação
- Ângulos similares

## 🎮 **Exemplo de Teste Completo**

```bash
# 1. Iniciar servidor
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 2. Verificar status (em outro terminal)
curl http://localhost:8000/api/webcam/model-status

# 3. Testar detecção
curl -X POST http://localhost:8000/api/webcam/test-detection

# 4. Acessar interface
# Abrir http://localhost:8000/webcam no navegador

# 5. Testar com objeto real
# Mostrar celular, rosto, ou objeto comum para a webcam
```

## 📊 **Logs e Debug**

### **Console do Navegador (F12)**
Deve mostrar:
```
Enviando frame para análise... 50823 bytes
Resposta da API: 200 OK
Resultado da detecção: {success: true, detections: [...]}
```

### **Terminal do Servidor**
Deve mostrar:
```
Starting detection with confidence: 0.25
Ultralytics YOLO importado com sucesso
Imagem carregada: (480, 640)
Usando modelo treinado: caminho/best.pt
Executando deteccao...
Deteccao executada, 1 resultados
Encontradas 1 deteccoes
Deteccao 0: person (conf: 0.85)
```

## ✅ **Checklist de Funcionamento**

- [ ] Servidor rodando sem erros
- [ ] Modelo disponível (treinado ou padrão)
- [ ] Dependências instaladas
- [ ] Webcam funcionando no navegador
- [ ] Interface carrega sem erros
- [ ] Teste do sistema passa
- [ ] Detecção responde (mesmo que sem objetos)
- [ ] Console sem erros críticos

Se todos os itens estão ✅, o sistema está funcionando corretamente!