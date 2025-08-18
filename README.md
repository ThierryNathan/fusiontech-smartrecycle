# 🌱 FusionTech SmartRecycle

<div align="center">

![SmartRecycle Logo](Exemplos/Print%20Detectando%20Pasta.png)

**Sistema Inteligente de Classificação de Resíduos com Computer Vision**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com)
[![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-orange.svg)](https://github.com/ultralytics/ultralytics)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## 📋 Sobre o Projeto

O **FusionTech SmartRecycle** é um sistema completo de classificação automática de resíduos recicláveis utilizando **Computer Vision** e **Machine Learning**. Desenvolvido como parte do desafio acadêmico da FIAP, o projeto combina tecnologias modernas para criar uma solução prática e eficiente para a gestão de resíduos.

### 🎯 Funcionalidades Principais

- ✅ **Upload de Vídeos**: Interface web para upload de vídeos de resíduos
- ✅ **Extração de Frames**: Processamento automático de vídeos em frames
- ✅ **Auto-labeling Inteligente**: Detecção automática com YOLOv8 configurável
- ✅ **Editor de Labels Avançado**: Interface completa para edição manual
- ✅ **Preparação de Dataset**: Organização automática para treinamento
- ✅ **Treinamento de Modelos**: Pipeline completo de ML
- ✅ **Interface Webcam**: Detecção em tempo real

---

## 🎬 Demonstração

### Interface de Labeling Manual
![Exemplo de Labeling](Exemplos/Exemplo%20Manual%20Label.gif)

*Demonstração da interface de edição de labels com funcionalidades de criação, movimentação, rotação e redimensionamento de caixas de detecção.*

---

## 🚀 Tecnologias Utilizadas

<div align="center">

| Backend | Frontend | ML/CV | Database |
|---------|----------|-------|----------|
| ![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi) | ![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white) | ![YOLOv8](https://img.shields.io/badge/YOLOv8-8A2BE2?style=for-the-badge) | ![SQLite](https://img.shields.io/badge/SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white) |
| ![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white) | ![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black) | ![OpenCV](https://img.shields.io/badge/OpenCV-27338e?style=for-the-badge&logo=OpenCV&logoColor=white) | ![SQLModel](https://img.shields.io/badge/SQLModel-FF6B6B?style=for-the-badge) |

</div>

---

## ⚡ Instalação e Configuração

### 📋 Pré-requisitos

- **Python 3.8+**
- **pip** (gerenciador de pacotes Python)
- **Git**
- **FFmpeg** (para processamento de vídeo)

### 🔧 Instalação

1. **Clone o repositório**
   ```bash
   git clone https://github.com/seu-usuario/fusiontech-smartrecycle.git
   cd fusiontech-smartrecycle
   ```

2. **Configurar ambiente Python**
   ```bash
   cd backend
   python -m venv .venv
   
   # Windows
   .venv\Scripts\activate
   
   # Linux/Mac
   source .venv/bin/activate
   ```

3. **Instalar dependências**
   ```bash
   pip install -r requirements-backend.txt
   ```

4. **Inicializar aplicação**
   
   **Windows:**
   ```bash
   # PowerShell
   .\start_backend.ps1
   
   # CMD
   start_backend.bat
   ```
   
   **Linux/Mac:**
   ```bash
   cd backend
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

5. **Acessar aplicação**
   
   Abra seu navegador em: `http://localhost:8000`

---

## 📖 Guia de Uso

### 1️⃣ **Criação de Produtos**
- Acesse a interface principal
- Crie um novo produto para classificação
- Defina nome e descrição do tipo de resíduo

### 2️⃣ **Upload e Processamento**
- Faça upload do vídeo do resíduo
- Execute extração de frames (FPS configurável)
- Aguarde o processamento automático

### 3️⃣ **Auto-labeling Inteligente**

<div align="center">

| Configuração | Descrição | Recomendação |
|--------------|-----------|--------------|
| **Modelo** | YOLOv8n (rápido) → YOLOv8x (preciso) | YOLOv8m para balance |
| **Confidence** | 0.15 (máximo) → 0.7 (seletivo) | 0.35 para geral |
| **IoU Threshold** | Controla sobreposição | 0.5 padrão |
| **Tamanho Imagem** | 320px → 1280px | 640px padrão |

</div>

### 4️⃣ **Edição Manual de Labels**

**Funcionalidades do Editor:**
- ✨ **Criação**: Clique e arraste para criar caixas
- 🏷️ **Labels Automáticos**: Nome do produto aplicado automaticamente
- 📍 **Movimento**: Clique no centro e arraste
- 📏 **Redimensionamento**: Clique nas bordas e arraste
- 🔄 **Rotação**: Arraste o círculo ou use teclas R/Q/T
- ⌨️ **Navegação**: Setas do teclado para movimento preciso
- 💾 **Salvamento Automático**: Mudanças salvas automaticamente

**Atalhos de Teclado:**
- `R` - Rotacionar 15° horário
- `Q` - Rotacionar 15° anti-horário  
- `T` - Reset rotação para 0°
- `Delete` - Remover caixa selecionada
- `Setas` - Mover caixa (Shift = passos maiores)

### 5️⃣ **Preparação e Treinamento**
- Execute preparação do dataset (train/val/test split)
- Configure parâmetros de treinamento
- Inicie treinamento do modelo personalizado
- Monitore métricas em tempo real

### 6️⃣ **Detecção em Tempo Real**
- Acesse a interface de webcam
- Ative detecção em tempo real
- Visualize classificações instantâneas

---

## 📁 Estrutura do Projeto

```
fusiontech-smartrecycle/
├── 📂 backend/                    # Backend FastAPI
│   ├── 📂 app/                   # Código da aplicação
│   │   ├── 📄 main.py           # Servidor principal
│   │   ├── 📄 models.py         # Modelos de dados
│   │   ├── 📄 labeler.py        # Sistema de labeling
│   │   └── 📄 webcam.py         # Interface webcam
│   ├── 📂 static/               # Frontend (HTML/JS/CSS)
│   └── 📄 requirements-backend.txt
├── 📂 src/                       # Scripts de processamento
│   ├── 📄 extract_frames.py     # Extração de frames
│   ├── 📄 auto_label.py         # Auto-labeling YOLOv8
│   ├── 📄 prepare_dataset.py    # Preparação de dados
│   └── 📄 train.py              # Treinamento de modelos
├── 📂 Exemplos/                 # Demonstrações visuais
├── 📂 runs/                     # Resultados de treinamento
├── 📄 .gitignore               # Configuração Git
└── 📄 README.md                # Este arquivo
```

---

## 🔧 Configurações Avançadas

### Auto-labeling Performance

Para **máxima precisão**:
```python
modelo = "yolov8x.pt"
confidence = 0.35
iou_threshold = 0.5
image_size = 1280
```

Para **velocidade**:
```python
modelo = "yolov8n.pt"
confidence = 0.5
iou_threshold = 0.7
image_size = 320
```

### Personalização de Classes

Edite `src/auto_label.py` para adicionar suas próprias classes:
```python
CUSTOM_CLASSES = {
    0: "Garrafa PET",
    1: "Lata Alumínio", 
    2: "Papel",
    3: "Vidro"
}
```

---

## 🚀 Roadmap e Próximos Passos

### 🎯 **Visão Geral do Projeto Completo**

Este repositório representa a **Fase 1** de um sistema mais amplo de classificação automatizada de resíduos. A evolução completa inclui integração com hardware robótico para automação física.

### 📋 **Fases do Projeto**

#### ✅ **Fase 1: Sistema de Visão e IA (CONCLUÍDA)**
- **Status**: ✅ Implementado neste repositório
- **Componentes**:
  - Sistema de Computer Vision com YOLOv8
  - Interface web completa de treinamento
  - Pipeline de preparação de datasets
  - Editor avançado de labels com rotação/movimento
  - Detecção em tempo real via webcam

#### 🔄 **Fase 2: Integração Robótica (EM DESENVOLVIMENTO)**
- **Status**: 🔧 Hardware adquirido, projeto mecânico em desenvolvimento
- **Objetivo**: Automatização física da separação de resíduos

**Evolução do Hardware:**
```
Braço Robótico 6-DOF (complexo) → Pórtico Cartesiano 2-Eixos (simplificado)
```

**Componentes Físicos:**
- **CNC Shield V3** + **Drivers DRV8825** - Controle de motores
- **Motores Nema 17** (2x) - Movimento horizontal + inclinação
- **Fuso TR8** - Transmissão de movimento linear
- **Bomba de Vácuo + Ventosa** - Sistema de coleta por sucção
- **Fonte 12V 20A** - Alimentação do sistema
- **Microsoft Kinect** - Visão 3D posicionada verticalmente

### 🔧 **Arquitetura do Sistema Completo**

<div align="center">

```mermaid
graph TD
    A[Kinect - Visão 3D] --> B[Sistema Computer Vision]
    B --> C[YOLOv8 + Classificação]
    C --> D[Cálculo de Coordenadas]
    D --> E[Comando G-Code]
    E --> F[Arduino + GRBL]
    F --> G[Motores Nema 17]
    G --> H[Pórtico Cartesiano]
    H --> I[Coleta por Vácuo]
    I --> J[Triagem em Caixas]
    
    subgraph "Fase 1 - Software"
        B
        C
    end
    
    subgraph "Fase 2 - Hardware"
        A
        D
        E
        F
        G
        H
        I
        J
    end
```

</div>

### ⚙️ **Especificações Técnicas da Fase 2**

#### **Sistema Mecânico:**
- **Pórtico Cartesiano de 2 Eixos**:
  - **Eixo X**: Movimento horizontal (fuso TR8 + Nema 17)
  - **Eixo Z/θ**: Inclinação do braço (Nema 17)
  - **Alcance**: Extensão além da esteira para múltiplas caixas
  - **End-Effector**: Garra por vácuo com ventosa de silicone

#### **Sistema de Controle:**
- **Firmware**: GRBL (substitui ROS para simplicidade)
- **Comunicação**: G-Code via USB/Serial
- **Precisão**: Sub-milimétrica com motores de passo
- **Velocidade**: Configurável via parâmetros G-Code

#### **Fluxo de Operação Integrado:**
1. **Detecção**: Kinect identifica objeto na esteira (coordenada X)
2. **Processamento**: Sistema CV classifica tipo de resíduo
3. **Cálculo**: Conversão pixel → coordenada física (calibração)
4. **Movimento**: G-Code move pórtico para posição X
5. **Coleta**: Braço desce, vácuo ativa, objeto coletado
6. **Triagem**: Movimento para caixa específica do material
7. **Descarte**: Vácuo desativa, objeto depositado
8. **Reset**: Retorno à posição inicial

### 📐 **Configuração Física**

#### **Posicionamento Kinect:**
- **Posição**: Montagem fixa elevada, 90° perpendicular à esteira
- **Visão**: "Top-down" para minimizar distorção
- **Vantagens**: 
  - Simplifica conversão pixel→mm (linear)
  - Evita oclusão entre objetos
  - Reduz complexidade matemática

#### **Layout das Caixas de Triagem:**
```
[Kinect]
    ↓
[Esteira] → [Caixa 1] [Caixa 2] [Caixa 3] [Caixa 4]
              Metal     Plástico  Papel     Vidro
    ←──────── Pórtico Extenso ──────→
```

### 🔬 **Inovações Técnicas**

#### **Calibração Câmera-Robô:**
- **Método**: Calibração com objeto de referência
- **Processo**: 
  1. Objeto em posição física conhecida (X=0mm)
  2. Captura coordenada pixel correspondente
  3. Repetição em posição X=200mm
  4. Cálculo escala `mm_per_pixel`
- **Resultado**: Precisão sub-milimétrica na conversão

#### **Simplificação de Software:**
- **Antes**: ROS + MoveIt! (complexo para 2-DOF)
- **Depois**: GRBL + G-Code (direto e eficiente)
- **Benefício**: 90% redução na complexidade de código

### 📊 **Métricas Esperadas (Fase 2)**

| Métrica | Valor Esperado |
|---------|----------------|
| **Precisão de Posicionamento** | ±2mm |
| **Velocidade de Classificação** | 1 objeto/10-15s |
| **Taxa de Acerto** | >95% (com modelos treinados) |
| **Tipos de Material** | 4+ categorias simultâneas |
| **Peso Máximo Objeto** | 500g (capacidade vácuo) |

### 🛠️ **Próximos Milestones**

#### **Milestone 2.1: Mecânica** (4-6 semanas)
- [ ] Design CAD da estrutura do pórtico
- [ ] Montagem física dos eixos X e Z
- [ ] Integração sistema de vácuo
- [ ] Testes de movimento manual

#### **Milestone 2.2: Eletrônica** (2-3 semanas)
- [ ] Montagem CNC Shield + drivers
- [ ] Instalação firmware GRBL
- [ ] Configuração relé para bomba vácuo
- [ ] Testes de comunicação G-Code

#### **Milestone 2.3: Software de Integração** (3-4 semanas)
- [ ] Adaptação pipeline CV para coordenadas físicas
- [ ] Implementação calibração câmera-robô
- [ ] Sistema de comandos G-Code
- [ ] Interface de controle unificada

#### **Milestone 2.4: Sistema Completo** (2-3 semanas)
- [ ] Integração end-to-end
- [ ] Testes de performance e precisão
- [ ] Otimização de velocidade
- [ ] Documentação técnica completa

### 🎯 **Impacto e Aplicações**

#### **Aplicações Práticas:**
- **Centros de Reciclagem**: Automatização da triagem primária
- **Indústria**: Separação de componentes em linhas de produção
- **Educação**: Demonstração de integração IA + Robótica
- **Pesquisa**: Platform para algoritmos de visão computacional

#### **Benefícios Esperados:**
- **Eficiência**: Operação 24/7 sem fadiga
- **Precisão**: Redução de erro humano
- **Escalabilidade**: Replicação em múltiplas linhas
- **Sustentabilidade**: Melhoria nas taxas de reciclagem

### 📄 **Documentação Técnica**

Para detalhes completos da evolução do hardware e especificações técnicas, consulte:
- 🤖 **[Evolução do Hardware - Sistema Robótico](docs/HARDWARE_EVOLUTION.md)** - Especificações completas do pórtico cartesiano
- 📚 **[Documentação Técnica Completa](docs/)** - Índice de toda documentação do projeto

---

## 🤝 Contribuição

Contribuições são bem-vindas! Para contribuir:

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

---

## 📄 Licença

Este projeto está licenciado sob a Licença MIT - veja o arquivo [LICENSE](LICENSE) para detalhes.

---

## 👥 Equipe

<div align="center">

**FusionTech Team - FIAP Challenge 2025**

Desenvolvido com ❤️ para um futuro mais sustentável

</div>

---

## 📞 Suporte

Encontrou um bug ou tem uma sugestão? 

- 🐛 [Reporte um bug](../../issues)
- 💡 [Sugira uma feature](../../issues)
- 📧 Entre em contato com a equipe

---

<div align="center">

### ⭐ Se este projeto foi útil, considere dar uma estrela!

**Juntos por um planeta mais limpo e inteligente** 🌍♻️

</div>
