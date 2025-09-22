// Configuração da API
const API_BASE = '/api';

// Utilitários
function showAlert(title, message, type = 'info') {
    const modal = new bootstrap.Modal(document.getElementById('alertModal'));
    document.getElementById('alertModalTitle').textContent = title;
    document.getElementById('alertModalBody').innerHTML = `<div class="alert alert-${type}">${message}</div>`;
    modal.show();
}

function formatDate(dateString) {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleDateString('pt-BR');
}

function formatDateForInput(dateString) {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toISOString().split('T')[0];
}

// Funções do formulário de laudo
function limparFormulario() {
    document.getElementById('laudoForm').reset();
    // Restaura valores padrão
    document.getElementById('medico_nome').value = 'DR. CARLOS DE OLIVEIRA MELO';
    document.getElementById('medico_crm').value = 'PE 9471';
    document.getElementById('medico_rqe').value = '436';
    document.getElementById('medico_especialidade').value = 'Neurologista';
}

// Submissão do formulário de laudo
document.getElementById('laudoForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const formData = {
        nome_paciente: document.getElementById('nome_paciente').value,
        numero_controle: document.getElementById('numero_controle').value,
        data_nascimento: document.getElementById('data_nascimento').value,
        sexo: document.getElementById('sexo').value,
        data_exame: document.getElementById('data_exame').value,
        rg: document.getElementById('rg').value,
        cpf: document.getElementById('cpf').value,
        convenio: document.getElementById('convenio').value,
        tipo_exame: document.getElementById('tipo_exame').value,
        indicacao: document.getElementById('indicacao').value,
        medico_nome: document.getElementById('medico_nome').value,
        medico_crm: document.getElementById('medico_crm').value,
        medico_rqe: document.getElementById('medico_rqe').value,
        medico_especialidade: document.getElementById('medico_especialidade').value
    };

    try {
        const response = await fetch(`${API_BASE}/laudos`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });

        if (response.ok) {
            const laudo = await response.json();
            showAlert('Sucesso', `Laudo criado com sucesso! Código: ${laudo.codigo_validador}`, 'success');
            limparFormulario();
            
            // Pergunta se quer sincronizar com Google Sheets
            if (confirm('Deseja sincronizar este laudo com o Google Sheets?')) {
                sincronizarLaudo(laudo.id);
            }
        } else {
            const error = await response.json();
            showAlert('Erro', error.error || 'Erro ao criar laudo', 'danger');
        }
    } catch (error) {
        showAlert('Erro', 'Erro de conexão: ' + error.message, 'danger');
    }
});

// Carregar laudos
async function carregarLaudos() {
    try {
        const response = await fetch(`${API_BASE}/laudos`);
        if (response.ok) {
            const laudos = await response.json();
            const tbody = document.getElementById('laudosTableBody');
            
            tbody.innerHTML = '';
            
            laudos.forEach(laudo => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td><strong>${laudo.codigo_validador}</strong></td>
                    <td>${laudo.nome_paciente}</td>
                    <td>${laudo.tipo_exame}</td>
                    <td>${laudo.data_exame}</td>
                    <td>
                        <button class="btn btn-sm btn-primary" onclick="baixarPDF(${laudo.id})">
                            <i class="fas fa-download"></i> PDF
                        </button>
                        <button class="btn btn-sm btn-success" onclick="sincronizarLaudo(${laudo.id})">
                            <i class="fas fa-sync"></i> Sync
                        </button>
                        <button class="btn btn-sm btn-warning" onclick="editarLaudo(${laudo.id})">
                            <i class="fas fa-edit"></i> Editar
                        </button>
                        <button class="btn btn-sm btn-danger" onclick="excluirLaudo(${laudo.id})">
                            <i class="fas fa-trash"></i> Excluir
                        </button>
                    </td>
                `;
                tbody.appendChild(row);
            });
        } else {
            showAlert('Erro', 'Erro ao carregar laudos', 'danger');
        }
    } catch (error) {
        showAlert('Erro', 'Erro de conexão: ' + error.message, 'danger');
    }
}

// Baixar PDF
async function baixarPDF(laudoId) {
    try {
        const response = await fetch(`${API_BASE}/laudos/${laudoId}/pdf`);
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `laudo_${laudoId}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
        } else {
            showAlert('Erro', 'Erro ao gerar PDF', 'danger');
        }
    } catch (error) {
        showAlert('Erro', 'Erro de conexão: ' + error.message, 'danger');
    }
}

// Sincronizar laudo com Google Sheets
async function sincronizarLaudo(laudoId) {
    try {
        const response = await fetch(`${API_BASE}/sheets/sync/${laudoId}`, {
            method: 'POST'
        });
        
        if (response.ok) {
            const result = await response.json();
            showAlert('Sucesso', result.message, 'success');
        } else {
            const error = await response.json();
            showAlert('Erro', error.error || 'Erro ao sincronizar', 'warning');
        }
    } catch (error) {
        showAlert('Erro', 'Erro de conexão: ' + error.message, 'danger');
    }
}

// Editar laudo (função placeholder)
function editarLaudo(laudoId) {
    showAlert('Em desenvolvimento', 'Funcionalidade de edição em desenvolvimento', 'info');
}

// Excluir laudo
async function excluirLaudo(laudoId) {
    if (!confirm('Tem certeza que deseja excluir este laudo?')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/laudos/${laudoId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            showAlert('Sucesso', 'Laudo excluído com sucesso', 'success');
            carregarLaudos();
        } else {
            showAlert('Erro', 'Erro ao excluir laudo', 'danger');
        }
    } catch (error) {
        showAlert('Erro', 'Erro de conexão: ' + error.message, 'danger');
    }
}

// Testar conexão com Google Sheets
async function testarConexao() {
    const statusDiv = document.getElementById('connectionStatus');
    statusDiv.innerHTML = `
        <div class="loading" style="display: block;">
            <div class="spinner-border" role="status"></div>
            <p class="mt-2">Testando conexão...</p>
        </div>
    `;
    
    try {
        const response = await fetch(`${API_BASE}/sheets/test`);
        const result = await response.json();
        
        if (response.ok && result.status === 'success') {
            statusDiv.innerHTML = `
                <div class="alert alert-success">
                    <i class="fas fa-check-circle"></i> ${result.message}
                    <br><small>Planilha: ${result.worksheet_title}</small>
                </div>
            `;
        } else {
            statusDiv.innerHTML = `
                <div class="alert alert-danger">
                    <i class="fas fa-times-circle"></i> ${result.message || 'Erro na conexão'}
                </div>
            `;
        }
    } catch (error) {
        statusDiv.innerHTML = `
            <div class="alert alert-danger">
                <i class="fas fa-times-circle"></i> Erro de conexão: ${error.message}
            </div>
        `;
    }
}

// Sincronizar todos os laudos
async function sincronizarTodos() {
    if (!confirm('Deseja sincronizar todos os laudos com o Google Sheets?')) {
        return;
    }
    
    try {
        // Primeiro carrega todos os laudos
        const response = await fetch(`${API_BASE}/laudos`);
        if (response.ok) {
            const laudos = await response.json();
            let sucessos = 0;
            let erros = 0;
            
            for (const laudo of laudos) {
                try {
                    const syncResponse = await fetch(`${API_BASE}/sheets/sync/${laudo.id}`, {
                        method: 'POST'
                    });
                    
                    if (syncResponse.ok) {
                        sucessos++;
                    } else {
                        erros++;
                    }
                } catch (error) {
                    erros++;
                }
            }
            
            showAlert('Sincronização Completa', 
                `Sucessos: ${sucessos}<br>Erros: ${erros}`, 
                erros > 0 ? 'warning' : 'success');
        }
    } catch (error) {
        showAlert('Erro', 'Erro ao sincronizar: ' + error.message, 'danger');
    }
}

// Carregar registros do Google Sheets
async function carregarRegistrosSheets() {
    const month = document.getElementById('monthSelect').value;
    const recordsDiv = document.getElementById('sheetsRecords');
    
    recordsDiv.innerHTML = `
        <div class="text-center">
            <div class="spinner-border" role="status"></div>
            <p class="mt-2">Carregando registros...</p>
        </div>
    `;
    
    try {
        const url = month ? `${API_BASE}/sheets/records?month=${month}` : `${API_BASE}/sheets/records`;
        const response = await fetch(url);
        
        if (response.ok) {
            const records = await response.json();
            
            if (records.length === 0) {
                recordsDiv.innerHTML = '<div class="alert alert-info">Nenhum registro encontrado</div>';
                return;
            }
            
            let tableHTML = `
                <div class="table-responsive">
                    <table class="table table-sm table-striped">
                        <thead>
                            <tr>
                                <th>Nome</th>
                                <th>Tipo de Exame</th>
                                <th>Data</th>
                                <th>Ano Nasc</th>
                                <th>Compareceu</th>
                            </tr>
                        </thead>
                        <tbody>
            `;
            
            records.forEach(record => {
                tableHTML += `
                    <tr>
                        <td>${record.Nome || ''}</td>
                        <td>${record['Tipo de Exame'] || ''}</td>
                        <td>${record.DATA || ''}</td>
                        <td>${record['ANO Nasc'] || ''}</td>
                        <td>
                            <span class="status-badge ${record.COMPARECEU == '1' ? 'status-success' : 'status-warning'}">
                                ${record.COMPARECEU == '1' ? 'Sim' : 'Não'}
                            </span>
                        </td>
                    </tr>
                `;
            });
            
            tableHTML += '</tbody></table></div>';
            recordsDiv.innerHTML = tableHTML;
            
        } else {
            const error = await response.json();
            recordsDiv.innerHTML = `<div class="alert alert-danger">Erro: ${error.error}</div>`;
        }
    } catch (error) {
        recordsDiv.innerHTML = `<div class="alert alert-danger">Erro de conexão: ${error.message}</div>`;
    }
}

// Configurações do Google Sheets
document.getElementById('configForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const credentials = document.getElementById('credentials').value;
    
    if (!credentials.trim()) {
        showAlert('Erro', 'Por favor, insira as credenciais JSON', 'warning');
        return;
    }
    
    try {
        const credentialsObj = JSON.parse(credentials);
        
        const response = await fetch(`${API_BASE}/sheets/setup`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(credentialsObj)
        });
        
        if (response.ok) {
            const result = await response.json();
            showAlert('Sucesso', result.message, 'success');
            document.getElementById('credentials').value = '';
        } else {
            const error = await response.json();
            showAlert('Erro', error.error, 'danger');
        }
    } catch (error) {
        if (error instanceof SyntaxError) {
            showAlert('Erro', 'JSON inválido. Verifique o formato das credenciais.', 'warning');
        } else {
            showAlert('Erro', 'Erro de conexão: ' + error.message, 'danger');
        }
    }
});

// Inicialização
document.addEventListener('DOMContentLoaded', function() {
    // Carrega laudos quando a aba é ativada
    document.getElementById('laudos-tab').addEventListener('click', carregarLaudos);
    
    // Carrega registros do sheets quando a aba é ativada
    document.getElementById('sheets-tab').addEventListener('click', function() {
        carregarRegistrosSheets();
    });
    
    // Define data padrão como hoje
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('data_exame').value = today;
});

