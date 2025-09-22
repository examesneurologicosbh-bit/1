#!/bin/bash

# install.sh - Script de Instalação para o Sistema Integrado de Análise de EEG

# Cores para saída do terminal
RED=\033[0;31m
GREEN=\033[0;32m
YELLOW=\033[0;33m
BLUE=\033[0;34m
NC=\033[0m # No Color

log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# --- Variáveis de Configuração Padrão ---
FLASK_PORT=5001
PHP_PORT=8080
FLASK_DB_PATH="$(pwd)/laudo_system/src/database/app.db"
PHP_DB_PATH="$(pwd)/agendamento_novo/agendamento_modificado/agendamentos.db"

# --- Funções de Instalação ---

install_dependencies() {
    log_info "Atualizando pacotes do sistema..."
    sudo apt update || { log_error "Falha ao atualizar pacotes."; exit 1; }
    log_success "Pacotes do sistema atualizados."

    log_info "Instalando dependências PHP (php, php-sqlite3, php-curl)..."
    sudo apt install -y php php-sqlite3 php-curl || { log_error "Falha ao instalar PHP e extensões."; exit 1; }
    log_success "PHP e extensões instalados com sucesso."

    log_info "Instalando dependências Python (python3, python3-venv, pip)..."
    sudo apt install -y python3 python3-venv python3-pip || { log_error "Falha ao instalar Python."; exit 1; }
    log_success "Python e ferramentas instalados com sucesso."

    log_info "Instalando unzip..."
    sudo apt install -y unzip || { log_error "Falha ao instalar unzip."; exit 1; }
    log_success "Unzip instalado com sucesso."
}

setup_flask() {
    log_info "Configurando o sistema Flask..."
    
    if [ ! -d "laudo_system" ]; then
        log_error "Diretório 'laudo_system' não encontrado. Certifique-se de que o ZIP foi descompactado corretamente."
        exit 1
    fi

    cd laudo_system || { log_error "Não foi possível entrar no diretório laudo_system."; exit 1; }

    log_info "Criando ambiente virtual Python..."
    python3 -m venv venv || { log_error "Falha ao criar ambiente virtual."; exit 1; }
    source venv/bin/activate || { log_error "Falha ao ativar ambiente virtual."; exit 1; }

    log_info "Instalando dependências Python (requirements.txt)..."
    pip install -r requirements.txt || { log_error "Falha ao instalar dependências Python."; exit 1; }
    log_success "Dependências Python instaladas."

    log_info "Inicializando banco de dados Flask..."
    python3 src/main.py init_db || { log_error "Falha ao inicializar banco de dados Flask."; exit 1; }
    log_success "Banco de dados Flask inicializado."

    cd .. # Voltar para o diretório raiz do instalador
    log_success "Sistema Flask configurado com sucesso."
}

setup_php() {
    log_info "Configurando o sistema PHP..."

    if [ ! -d "agendamento_novo/agendamento_modificado" ]; then
        log_error "Diretório 'agendamento_novo/agendamento_modificado' não encontrado. Certifique-se de que o ZIP foi descompactado corretamente."
        exit 1
    fi

    cd agendamento_novo/agendamento_modificado || { log_error "Não foi possível entrar no diretório agendamento_novo/agendamento_modificado."; exit 1; }

    log_info "Inicializando banco de dados PHP..."
    # O banco de dados PHP é um arquivo SQLite, ele é criado automaticamente pelo sistema PHP na primeira execução
    # ou se o arquivo agendamentos.db não existir.
    # Vamos garantir que o arquivo existe ou será criado.
    if [ ! -f "agendamentos.db" ]; then
        log_warning "Arquivo agendamentos.db não encontrado. Será criado na primeira execução do servidor PHP."
        # O sistema PHP já tem lógica para criar o DB e popular tabelas na primeira execução.
    fi
    log_success "Banco de dados PHP pronto para uso."

    cd ../.. # Voltar para o diretório raiz do instalador
    log_success "Sistema PHP configurado com sucesso."
}

configure_environment() {
    log_info "Configurando variáveis de ambiente..."
    
    # Criar arquivo .env para o Flask
    echo "FLASK_API_URL=http://localhost:${FLASK_PORT}/api" > laudo_system/.env
    echo "PHP_WEBHOOK_URL=http://localhost:${PHP_PORT}/api_eeg_integration.php?action=webhook-update" >> laudo_system/.env
    log_success "Variáveis de ambiente Flask configuradas em laudo_system/.env."

    # Não há um arquivo .env padrão para o PHP neste projeto, mas podemos simular a configuração
    # A classe EEGIntegration já tem o URL do Flask hardcoded, mas pode ser alterado.
    log_warning "Lembre-se de configurar o URL do Flask na classe EEGIntegration.php se o Flask não estiver em localhost:${FLASK_PORT}."
    log_success "Variáveis de ambiente configuradas."
}

start_services() {
    log_info "Iniciando serviços..."

    log_info "Iniciando servidor Flask em background na porta ${FLASK_PORT}..."
    nohup bash -c "cd laudo_system && source venv/bin/activate && python3 src/main.py" > flask_output.log 2>&1 &
    FLASK_PID=$!
    log_success "Servidor Flask iniciado (PID: ${FLASK_PID}). Log em flask_output.log"

    log_info "Aguardando Flask iniciar (10 segundos)..."
    sleep 10
    curl -s http://localhost:${FLASK_PORT}/api/health > /dev/null || log_warning "Flask pode não ter iniciado corretamente."

    log_info "Iniciando servidor PHP em background na porta ${PHP_PORT}..."
    nohup bash -c "cd agendamento_novo/agendamento_modificado && php -S 0.0.0.0:${PHP_PORT}" > php_output.log 2>&1 &
    PHP_PID=$!
    log_success "Servidor PHP iniciado (PID: ${PHP_PID}). Log em php_output.log"

    log_info "Aguardando PHP iniciar (5 segundos)..."
    sleep 5
    curl -s http://localhost:${PHP_PORT}/api_eeg_integration.php?action=flask-health > /dev/null || log_warning "PHP pode não ter iniciado corretamente."

    log_success "Todos os serviços iniciados."
    log_info "Acesse o sistema de agendamento: ${BLUE}http://localhost:${PHP_PORT}/index.html${NC}"
    log_info "Acesse o Dashboard EEG: ${BLUE}http://localhost:${PHP_PORT}/eeg_dashboard.html${NC}"
    log_info "Para parar os serviços, execute: ${RED}kill ${FLASK_PID} ${PHP_PID}${NC}"
}

# --- Main Installation Logic ---

log_info "Iniciando instalação do Sistema Integrado de Análise de EEG..."

# 1. Instalar dependências do sistema
install_dependencies

# 2. Descompactar arquivos do projeto (assumindo que os zips estão no mesmo diretório do instalador)
log_info "Descompactando arquivos do projeto..."

# Descompactar laudo_system.zip
if [ -f "laudo_system.zip" ]; then
    unzip -o laudo_system.zip -d . || { log_error "Falha ao descompactar laudo_system.zip."; exit 1; }
    log_success "laudo_system.zip descompactado."
else
    log_warning "laudo_system.zip não encontrado. Pulando descompactação. Certifique-se de que os arquivos já estão no lugar."
fi

# Descompactar agendamento_modificado_final(1).zip
if [ -f "agendamento_modificado_final(1).zip" ]; then
    unzip -o "agendamento_modificado_final(1).zip" -d agendamento_novo || { log_error "Falha ao descompactar agendamento_modificado_final(1).zip."; exit 1; }
    log_success "agendamento_modificado_final(1).zip descompactado."
else
    log_warning "agendamento_modificado_final(1).zip não encontrado. Pulando descompactação. Certifique-se de que os arquivos já estão no lugar."
fi

# 3. Configurar Flask
setup_flask

# 4. Configurar PHP
setup_php

# 5. Configurar variáveis de ambiente
configure_environment

log_success "Instalação concluída com sucesso!"

# 6. Perguntar se deseja iniciar os serviços
read -p "Deseja iniciar os serviços agora? (y/N): " start_now
if [[ "$start_now" =~ ^[Yy]$ ]]; then
    start_services
else
    log_info "Para iniciar os serviços manualmente, execute:"
    log_info "  cd laudo_system && source venv/bin/activate && python3 src/main.py &
    log_info "  cd agendamento_novo/agendamento_modificado && php -S 0.0.0.0:${PHP_PORT} &"
fi

log_info "Consulte o README.md para mais informações sobre uso e deployment."


