// Variáveis globais
let currentProductId = null;

// Debug: verificar se o script foi carregado
console.log('🚀 SmartRecycle app.js carregado com sucesso!');

// Função para mostrar alertas
function showAlert(message, type = 'info') {
    console.log(`📢 Alert: ${message} (${type})`);
    const alertsDiv = document.getElementById('alerts');
    const alert = document.createElement('div');
    alert.className = `alert ${type}`;
    alert.textContent = message;
    
    alertsDiv.appendChild(alert);
    
    // Remover alerta após 5 segundos
    setTimeout(() => {
        alert.remove();
    }, 5000);
}

// Função para obter produto atual
function getCurrentProductId() {
    const select = document.getElementById('productSelect');
    return select.value || null;
}

// Função para habilitar/desabilitar botões
function setButtonsState(enabled) {
    const extractBtn = document.getElementById('extractBtn');
    const autolabelBtn = document.getElementById('autolabelBtn');
    const prepareBtn = document.getElementById('prepareBtn');
    const trainBtn = document.getElementById('trainBtn');
    
    if (extractBtn) extractBtn.disabled = !enabled;
    if (autolabelBtn) autolabelBtn.disabled = !enabled;
    if (prepareBtn) prepareBtn.disabled = !enabled;
    if (trainBtn) trainBtn.disabled = !enabled;
}

// Função para criar produto
async function createProduct() {
    console.log('🔄 Criando produto...');
    
    const name = document.getElementById('productName').value.trim();
    const description = document.getElementById('productDescription').value.trim();
    
    if (!name) {
        showAlert('❌ Nome do produto é obrigatório', 'error');
        return;
    }
    
    try {
        console.log('📤 Enviando dados:', { name, description });
        
        const response = await fetch('/api/products', {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ name, description })
        });
        
        console.log('📥 Resposta recebida:', response.status);
        
        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(`HTTP ${response.status}: ${errorText}`);
        }
        
        const product = await response.json();
        console.log('✅ Produto criado:', product);
        
        showAlert('✅ Produto criado com sucesso!', 'success');
        
        // Limpar campos
        document.getElementById('productName').value = '';
        document.getElementById('productDescription').value = '';
        
        // Atualizar lista de produtos
        await loadProducts();
        
    } catch (error) {
        console.error('❌ Erro ao criar produto:', error);
        showAlert(`❌ Erro ao criar produto: ${error.message}`, 'error');
    }
}

// Função para carregar produtos
async function loadProducts() {
    try {
        const response = await fetch('/api/products');
        if (!response.ok) throw new Error('Failed to fetch products');
        
        const products = await response.json();
        const select = document.getElementById('productSelect');
        const productsList = document.getElementById('productsList');
        const videoProductSelect = document.getElementById('videoProductSelect');
        
        // Limpar select principal
        if (select) {
            select.innerHTML = '<option value="">Selecione um produto</option>';
            products.forEach(product => {
                const option = document.createElement('option');
                option.value = product.id;
                option.textContent = product.name;
                select.appendChild(option);
            });
        }
        
        // Limpar select de vídeos
        if (videoProductSelect) {
            videoProductSelect.innerHTML = '<option value="">Escolha um produto...</option>';
            products.forEach(product => {
                const option = document.createElement('option');
                option.value = product.id;
                option.textContent = product.name;
                videoProductSelect.appendChild(option);
            });
        }
        
        // Atualizar lista de produtos
        if (productsList) {
            productsList.innerHTML = products.map(product => `
                <div class="product-item">
                    <div class="product-info">
                        <strong>${product.name}</strong>
                        <small>${product.description || 'Sem descrição'}</small>
                        <small>ID: ${product.id}</small>
                    </div>
                    <div class="product-actions">
                        <button onclick="deleteProduct(${product.id})" class="delete-btn" title="Excluir produto">
                            🗑️
                        </button>
                    </div>
                </div>
            `).join('');
        }
        
    } catch (error) {
        console.error('Error loading products:', error);
        showAlert('❌ Erro ao carregar produtos', 'error');
    }
}

// Função para excluir produto
async function deleteProduct(productId) {
    if (!confirm('Tem certeza que deseja excluir este produto? Esta ação não pode ser desfeita.')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/products/${productId}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(`HTTP ${response.status}: ${errorText}`);
        }
        
        showAlert('✅ Produto excluído com sucesso!', 'success');
        
        // Atualizar lista de produtos
        await loadProducts();
        
        // Limpar seleção se o produto excluído estava selecionado
        const select = document.getElementById('productSelect');
        if (select && select.value == productId) {
            select.value = '';
            // Limpar frames e status
            const framesGrid = document.getElementById('framesGrid');
            if (framesGrid) framesGrid.innerHTML = '';
            
            const lastTask = document.getElementById('lastTask');
            if (lastTask) lastTask.textContent = '';
        }
        
    } catch (error) {
        console.error('❌ Erro ao excluir produto:', error);
        showAlert(`❌ Erro ao excluir produto: ${error.message}`, 'error');
    }
}

// Função para carregar vídeos de um produto
async function loadVideos() {
    const productId = document.getElementById('videoProductSelect').value;
    if (!productId) {
        document.getElementById('videosList').innerHTML = '<p>Selecione um produto para ver os vídeos</p>';
        return;
    }
    
    try {
        const response = await fetch(`/api/products/${productId}/videos`);
        if (!response.ok) throw new Error('Failed to fetch videos');
        
        const videos = await response.json();
        const videosList = document.getElementById('videosList');
        
        if (videos.length === 0) {
            videosList.innerHTML = '<p>Nenhum vídeo encontrado para este produto</p>';
            return;
        }
        
        videosList.innerHTML = videos.map(video => `
            <div class="video-item">
                <div class="video-info">
                    <strong>${video.filename}</strong>
                    <small>ID: ${video.id}</small>
                    <small>Produto: ${video.product_id}</small>
                </div>
                <div class="video-actions">
                    <button onclick="deleteVideo(${video.id})" class="btn btn-danger" title="Excluir vídeo">
                        🗑️
                    </button>
                </div>
            </div>
        `).join('');
        
    } catch (error) {
        console.error('❌ Erro ao carregar vídeos:', error);
        showAlert(`❌ Erro ao carregar vídeos: ${error.message}`, 'error');
    }
}

// Função para fazer upload de vídeo
async function uploadVideo() {
    const productId = document.getElementById('videoProductSelect').value;
    const videoFile = document.getElementById('videoFile').files[0];
    
    if (!productId) {
        showAlert('❌ Selecione um produto primeiro', 'error');
        return;
    }
    
    if (!videoFile) {
        showAlert('❌ Selecione um arquivo de vídeo', 'error');
        return;
    }
    
    try {
        const uploadBtn = document.getElementById('uploadBtn');
        const uploadStatus = document.getElementById('uploadStatus');
        
        uploadBtn.disabled = true;
        uploadBtn.textContent = '📤 Fazendo Upload...';
        uploadStatus.innerHTML = '<p>🔄 Fazendo upload do vídeo...</p>';
        
        const formData = new FormData();
        formData.append('file', videoFile);
        
        const response = await fetch(`/api/products/${productId}/upload`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(`HTTP ${response.status}: ${errorText}`);
        }
        
        const result = await response.json();
        showAlert('✅ Vídeo enviado com sucesso!', 'success');
        uploadStatus.innerHTML = '<p>✅ Vídeo enviado com sucesso!</p>';
        
        // Limpar arquivo selecionado
        document.getElementById('videoFile').value = '';
        
        // Atualizar lista de vídeos
        await loadVideos();
        
    } catch (error) {
        console.error('❌ Erro ao fazer upload:', error);
        showAlert(`❌ Erro ao fazer upload: ${error.message}`, 'error');
        document.getElementById('uploadStatus').innerHTML = `<p>❌ Erro: ${error.message}</p>`;
    } finally {
        const uploadBtn = document.getElementById('uploadBtn');
        uploadBtn.disabled = false;
        uploadBtn.textContent = '📤 Fazer Upload';
    }
}

// Variáveis para gravação de vídeo
let mediaRecorder = null;
let recordedChunks = [];
let stream = null;
let recordMime = 'video/webm';
let recordExt = 'webm';

function pickRecordingMime() {
    try {
        // Preferir MP4 (H.264) quando suportado pelo navegador
        const mp4Candidates = [
            'video/mp4;codecs=avc1.42E01E',
            'video/mp4;codecs=h264',
            'video/mp4'
        ];
        for (const m of mp4Candidates) {
            if (window.MediaRecorder && MediaRecorder.isTypeSupported && MediaRecorder.isTypeSupported(m)) {
                return { mime: m, ext: 'mp4' };
            }
        }
        // Fallbacks WebM
        const webmCandidates = [
            'video/webm;codecs=vp9',
            'video/webm;codecs=vp8',
            'video/webm'
        ];
        for (const m of webmCandidates) {
            if (window.MediaRecorder && MediaRecorder.isTypeSupported && MediaRecorder.isTypeSupported(m)) {
                return { mime: m, ext: 'webm' };
            }
        }
    } catch (_) {}
    // Último recurso
    return { mime: 'video/webm', ext: 'webm' };
}

// Função para iniciar gravação
async function startRecording() {
    const productId = document.getElementById('videoProductSelect').value;
    if (!productId) {
        showAlert('❌ Selecione um produto primeiro', 'error');
        return;
    }
    
    try {
        stream = await navigator.mediaDevices.getUserMedia({ 
            video: { 
                width: { ideal: 1280 },
                height: { ideal: 720 }
            }, 
            audio: false 
        });
        
        const recordVideo = document.getElementById('recordVideo');
        recordVideo.srcObject = stream;
        recordVideo.style.display = 'block';
        
        // Escolher MIME/contêiner preferido
    const chosen = pickRecordingMime();
        recordMime = chosen.mime;
        recordExt = chosen.ext;
        if (recordExt !== 'mp4') {
            console.warn('MP4 não suportado pelo navegador. Gravando em WebM.');
            showAlert('ℹ️ Seu navegador não suporta gravação MP4. Usando WebM como fallback.', 'info');
        }
    const fmtEl = document.getElementById('recordFormat');
    if (fmtEl) fmtEl.textContent = `Formato selecionado: ${recordExt.toUpperCase()} (${recordMime})`;

        // Configurar MediaRecorder
        mediaRecorder = new MediaRecorder(stream, { mimeType: recordMime });
        recordedChunks = [];
        
        mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                recordedChunks.push(event.data);
            }
        };
        
        mediaRecorder.onstop = () => {
            const blob = new Blob(recordedChunks, { type: recordMime });
            saveRecordedVideo(blob, productId);
        };
        
        // Iniciar gravação
        mediaRecorder.start();
        
        // Atualizar interface
        document.getElementById('startRecordBtn').disabled = true;
        document.getElementById('stopRecordBtn').disabled = false;
        document.getElementById('recordStatus').innerHTML = '<p>🔴 Gravando... Clique em "Parar Gravação" quando terminar</p>';
        
    } catch (error) {
        console.error('❌ Erro ao iniciar gravação:', error);
        showAlert('❌ Erro ao acessar câmera. Verifique as permissões.', 'error');
    }
}

// Função para parar gravação
function stopRecording() {
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
    }
    
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        stream = null;
    }
    
    // Atualizar interface
    document.getElementById('startRecordBtn').disabled = false;
    document.getElementById('stopRecordBtn').disabled = true;
    document.getElementById('recordVideo').style.display = 'none';
    document.getElementById('recordStatus').innerHTML = '<p>⏳ Processando vídeo...</p>';
}

// Função para salvar vídeo gravado
async function saveRecordedVideo(blob, productId) {
    try {
        // Criar arquivo a partir do blob
    const filename = `recorded_${Date.now()}.${recordExt}`;
    const file = new File([blob], filename, { type: recordMime });
        
        // Fazer upload do vídeo gravado
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await fetch(`/api/products/${productId}/upload`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(`HTTP ${response.status}: ${errorText}`);
        }
        
        const result = await response.json();
        showAlert('✅ Vídeo gravado e salvo com sucesso!', 'success');
        document.getElementById('recordStatus').innerHTML = '<p>✅ Vídeo gravado e salvo com sucesso!</p>';
        
        // Atualizar lista de vídeos
        await loadVideos();
        
    } catch (error) {
        console.error('❌ Erro ao salvar vídeo:', error);
        showAlert(`❌ Erro ao salvar vídeo: ${error.message}`, 'error');
        document.getElementById('recordStatus').innerHTML = `<p>❌ Erro: ${error.message}</p>`;
    }
}

// Função para excluir vídeo
async function deleteVideo(videoId) {
    if (!confirm('Tem certeza que deseja excluir este vídeo? Esta ação não pode ser desfeita.')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/videos/${videoId}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(`HTTP ${response.status}: ${errorText}`);
        }
        
        showAlert('✅ Vídeo excluído com sucesso!', 'success');
        
        // Atualizar lista de vídeos
        await loadVideos();
        
    } catch (error) {
        console.error('❌ Erro ao excluir vídeo:', error);
        showAlert(`❌ Erro ao excluir vídeo: ${error.message}`, 'error');
    }
}

// Função para extrair frames
async function extractFrames() {
    const productId = getCurrentProductId();
    if (!productId) {
        showAlert('❌ Selecione um produto primeiro', 'error');
        return;
    }
    
    try {
        const extractBtn = document.getElementById('extractBtn');
        extractBtn.disabled = true;
        extractBtn.textContent = 'Extraindo...';
        
        const response = await fetch(`/api/products/${productId}/extract`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ fps: 2.0 })
        });
        
        if (!response.ok) throw new Error('Failed to extract frames');
        
        const data = await response.json();
        console.log('Frame extraction started:', data);
        
        // Iniciar polling
        pollTaskWithType(data.task_id, 'extract');
        
    } catch (error) {
        console.error('Error extracting frames:', error);
        showAlert('❌ Erro ao extrair frames', 'error');
        
        const extractBtn = document.getElementById('extractBtn');
        extractBtn.disabled = false;
        extractBtn.textContent = '🎬 Extrair Frames';
    }
}

// Função para auto-labeling
async function autoLabel() {
    const productId = getCurrentProductId();
    if (!productId) {
        showAlert('❌ Selecione um produto primeiro', 'error');
        return;
    }
    
    try {
        const autolabelBtn = document.getElementById('autolabelBtn');
        autolabelBtn.disabled = true;
        autolabelBtn.textContent = 'Labeling...';
        
        // Get user-selected configurations
        const model = document.getElementById('modelSelect')?.value || 'yolov8m.pt';
        const conf = parseFloat(document.getElementById('confSelect')?.value || '0.35');
        const iou = parseFloat(document.getElementById('iouSelect')?.value || '0.5');
        const imgsz = parseInt(document.getElementById('imgsizeSelect')?.value || '640');
        
        console.log(`🏷️ Starting auto-labeling with:`, {
            model: model,
            confidence: conf,
            iou: iou,
            imageSize: imgsz
        });
        
        const response = await fetch(`/api/products/${productId}/autolabel`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                model: model, 
                conf: conf, 
                iou: iou, 
                imgsz: imgsz 
            })
        });
        
        if (!response.ok) throw new Error('Failed to start auto-labeling');
        
        const data = await response.json();
        console.log('Auto-labeling started:', data);
        
        // Iniciar polling
        pollTaskWithType(data.task_id, 'autolabel');
        
    } catch (error) {
        console.error('Error starting auto-labeling:', error);
        showAlert('❌ Erro ao iniciar auto-labeling', 'error');
        
        const autolabelBtn = document.getElementById('autolabelBtn');
        autolabelBtn.disabled = false;
        autolabelBtn.textContent = '🏷️ Auto-labeling';
    }
}

// Função para preparar dataset
async function prepareDataset() {
    const productId = getCurrentProductId();
    if (!productId) {
        showAlert('❌ Selecione um produto primeiro', 'error');
        return;
    }
    
    try {
        const prepareBtn = document.getElementById('prepareBtn');
        prepareBtn.disabled = true;
        prepareBtn.textContent = 'Preparando...';
        
        const response = await fetch(`/api/products/${productId}/prepare`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ val: 0.15, test: 0.1 })
        });
        
        if (!response.ok) throw new Error('Failed to prepare dataset');
        
        const data = await response.json();
        console.log('Dataset preparation started:', data);
        
        // Iniciar polling
        pollTaskWithType(data.task_id, 'prepare');
        
    } catch (error) {
        console.error('Error preparing dataset:', error);
        showAlert('❌ Erro ao preparar dataset', 'error');
        
        const prepareBtn = document.getElementById('prepareBtn');
        prepareBtn.disabled = false;
        prepareBtn.textContent = '📊 Preparar Dataset';
    }
}

// Função para iniciar treinamento
async function startTraining() {
    const productId = getCurrentProductId();
    if (!productId) {
        showAlert('❌ Selecione um produto primeiro', 'error');
        return;
    }
    
    try {
        const trainBtn = document.getElementById('trainBtn');
        trainBtn.disabled = true;
        trainBtn.textContent = 'Treinando...';
        
        const response = await fetch('/api/train', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ product_id: productId, epochs: 10 })
        });
        
        if (!response.ok) throw new Error('Failed to start training');
        
        const data = await response.json();
        console.log('Training started:', data);
        
        // Iniciar polling com tipo específico para treinamento
        pollTaskWithType(data.task_id, 'train');
        
    } catch (error) {
        console.error('Error starting training:', error);
        showAlert('❌ Erro ao iniciar treinamento', 'error');
        
        const trainBtn = document.getElementById('trainBtn');
        trainBtn.disabled = false;
        trainBtn.textContent = '🤖 Treinar Modelo';
    }
}

// Função para polling com tipo específico
function pollTaskWithType(taskId, type) {
    const pollInterval = setInterval(async () => {
        try {
            const response = await fetch(`/api/tasks/${taskId}`);
            if (!response.ok) throw new Error('Failed to fetch task status');
            
            const data = await response.json();
            const task = data.task;
            
            console.log(`Task ${taskId} (${type}) status:`, task.status);
            
            // Atualizar status na interface
            updateTaskStatus(task, type);
            
            if (task.status === 'finished') {
                clearInterval(pollInterval);
                
                if (type === 'train') {
                    showAlert('🎉 TREINAMENTO CONCLUÍDO COM SUCESSO! O modelo foi treinado e está pronto para uso!', 'success');
                } else {
                    showAlert('✅ TAREFA CONCLUÍDA!', 'success');
                }
                
                // Atualizar interface baseado no tipo
                if (type === 'extract') {
                    refreshFrames();
                }
                
                // Reabilitar botões
                enableButtons();
                
            } else if (task.status === 'failed') {
                clearInterval(pollInterval);
                showAlert(`❌ TAREFA FALHOU! Erro: ${task.error || 'Erro desconhecido'}`, 'error');
                enableButtons();
                
            } else if (task.status === 'running') {
                // Task ainda rodando, continuar
                console.log(`Task ${type} ainda executando...`);
            }
            
        } catch (error) {
            console.error('Error polling task:', error);
            clearInterval(pollInterval);
            showAlert('❌ Erro ao verificar status da task', 'error');
            enableButtons();
        }
    }, 2000); // Poll a cada 2 segundos
}

// Função para atualizar status da task
function updateTaskStatus(task, type) {
    const statusDiv = document.getElementById('lastTask');
    if (statusDiv) {
        let statusText = `Tipo: ${type}\n`;
        statusText += `Status: ${task.status}\n`;
        statusText += `Comando: ${task.cmd}\n`;
        
        if (task.error) {
            statusText += `Erro: ${task.error}\n`;
        }
        
        if (task.status === 'finished') {
            statusText += '\n✅ TAREFA CONCLUÍDA!';
        } else if (task.status === 'failed') {
            statusText += '\n❌ TAREFA FALHOU!';
        } else if (task.status === 'running') {
            statusText += '\n🔄 Executando...';
        }
        
        statusDiv.textContent = statusText;
    }
}

// Função para habilitar botões
function enableButtons() {
    const extractBtn = document.getElementById('extractBtn');
    const autolabelBtn = document.getElementById('autolabelBtn');
    const prepareBtn = document.getElementById('prepareBtn');
    const trainBtn = document.getElementById('trainBtn');
    
    if (extractBtn) {
        extractBtn.disabled = false;
        extractBtn.textContent = '🎬 Extrair Frames';
    }
    if (autolabelBtn) {
        autolabelBtn.disabled = false;
        autolabelBtn.textContent = '🏷️ Auto-labeling';
    }
    if (prepareBtn) {
        prepareBtn.disabled = false;
        prepareBtn.textContent = '📊 Preparar Dataset';
    }
    if (trainBtn) {
        trainBtn.disabled = false;
        trainBtn.textContent = '🤖 Treinar Modelo';
    }
}

// Função para atualizar frames
async function refreshFrames() {
    const productId = getCurrentProductId();
    if (!productId) return;
    
    try {
        const response = await fetch(`/api/products/${productId}/frames`);
        if (!response.ok) throw new Error('Failed to fetch frames');
        
        const frames = await response.json();
        const framesGrid = document.getElementById('framesGrid');
        
        if (frames.length === 0) {
            framesGrid.innerHTML = '<div style="grid-column: 1 / -1; text-align: center; opacity: 0.7;">Nenhum frame encontrado</div>';
            return;
        }
        
        framesGrid.innerHTML = frames.map(frame => `
            <div class="frame-item">
                <img src="/api/storage/frames/${productId}/${frame}" alt="${frame}" onerror="this.style.display='none'">
                <div class="frame-name">${frame}</div>
                <div style="margin-top:6px; display:flex; gap:8px;">
                    <a class="btn btn-secondary" style="text-decoration:none;" href="/labeler?product_id=${productId}&filename=${encodeURIComponent(frame)}">✏️ Editar Label</a>
                </div>
            </div>
        `).join('');
        
    } catch (error) {
        console.error('Error refreshing frames:', error);
        showAlert('❌ Erro ao atualizar frames', 'error');
    }
}

// Inicialização
document.addEventListener('DOMContentLoaded', () => {
    loadProducts();
    
    // Atualizar frames quando produto for selecionado
    const productSelect = document.getElementById('productSelect');
    if (productSelect) {
        productSelect.addEventListener('change', () => {
            if (productSelect.value) {
                refreshFrames();
            }
        });
    }
    
    // Habilitar botão de upload quando arquivo for selecionado
    const videoFile = document.getElementById('videoFile');
    if (videoFile) {
        videoFile.addEventListener('change', () => {
            const uploadBtn = document.getElementById('uploadBtn');
            if (uploadBtn) {
                uploadBtn.disabled = !videoFile.files[0];
            }
        });
    }
});
