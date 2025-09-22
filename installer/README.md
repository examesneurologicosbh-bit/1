# Sistema Integrado de Análise de EEG

Este repositório contém o sistema integrado para agendamento e análise automatizada de exames de Eletroencefalograma (EEG). Ele é composto por dois módulos principais:

1.  **Sistema de Agendamento (PHP)**: Gerencia agendamentos, pacientes e o fluxo clínico.
2.  **Sistema de Análise de EEG (Python/Flask)**: Processa os PDFs dos exames de EEG, realiza a pré-avaliação de qualidade e gera relatórios.

Ambos os sistemas se comunicam via APIs RESTful para um fluxo de trabalho contínuo.

## 🚀 Instalação Rápida (Linux/Ubuntu)

Este script automatiza a instalação das dependências e a configuração inicial dos sistemas PHP e Python.

1.  **Baixe os arquivos do projeto:**
    Certifique-se de ter os arquivos `laudo_system.zip` e `agendamento_modificado_final(1).zip` no mesmo diretório do script `install.sh`.

2.  **Torne o script executável:**
    ```bash
    chmod +x install.sh
    ```

3.  **Execute o script de instalação:**
    ```bash
    ./install.sh
    ```
    O script irá:
    -   Atualizar os pacotes do sistema.
    -   Instalar PHP, Python, SQLite e outras dependências.
    -   Descompactar os arquivos do projeto.
    -   Configurar os ambientes Python (venv) e PHP.
    -   Inicializar os bancos de dados (SQLite) de ambos os sistemas.
    -   Perguntar se você deseja iniciar os serviços imediatamente.

## ▶️ Como Iniciar os Serviços Manualmente

Se você optou por não iniciar os serviços durante a instalação, pode fazê-lo a qualquer momento:

1.  **Iniciar o Servidor Flask (Análise de EEG):**
    ```bash
    cd laudo_system
    source venv/bin/activate
    python3 src/main.py &
    ```

2.  **Iniciar o Servidor PHP (Agendamento):**
    ```bash
    cd agendamento_novo/agendamento_modificado
    php -S 0.0.0.0:8080 &
    ```

## 🌐 Acessando o Sistema

Após iniciar os serviços, você pode acessar o sistema através do seu navegador:

-   **Sistema de Agendamento Principal**: `http://localhost:8080/index.html`
-   **Dashboard de Análise de EEG**: `http://localhost:8080/eeg_dashboard.html`

## ⚙️ Configurações Importantes

### Portas
-   **Flask**: Porta `5001` (padrão)
-   **PHP**: Porta `8080` (padrão)

Você pode alterar as portas editando o script `install.sh` e os arquivos de configuração relevantes (`laudo_system/src/.env` e `agendamento_novo/agendamento_modificado/eeg_integration.php`).

### Banco de Dados
Ambos os sistemas utilizam **SQLite** por padrão, o que simplifica a instalação e não requer um servidor de banco de dados separado. Os arquivos de banco de dados são:
-   **Flask**: `laudo_system/src/database/app.db`
-   **PHP**: `agendamento_novo/agendamento_modificado/agendamentos.db`

Para cenários de produção, é recomendável migrar para bancos de dados mais robustos como PostgreSQL ou MySQL. As configurações de conexão podem ser ajustadas nos respectivos arquivos:
-   **Flask**: `laudo_system/src/config.py` (ou variáveis de ambiente)
-   **PHP**: `agendamento_novo/agendamento_modificado/database_new.php`

## ☁️ Opções de Hospedagem em Nuvem

Para um ambiente de produção, é altamente recomendável hospedar o sistema em uma plataforma de nuvem. Abaixo, algumas opções e considerações:

### 1. Google Cloud Platform (GCP)

#### Máquina Virtual (Compute Engine)
-   **Ideal para**: Controle total sobre o ambiente, personalização.
-   **Passos**: 
    1.  Crie uma instância de VM (e.g., Ubuntu 22.04).
    2.  Conecte-se via SSH.
    3.  Transfira os arquivos do projeto para a VM.
    4.  Execute o script `install.sh` na VM.
    5.  Configure as regras de firewall (VPC Network -> Firewall rules) para permitir tráfego nas portas `80` (HTTP), `443` (HTTPS), `8080` (PHP) e `5001` (Flask).
    6.  Considere usar um servidor web como Nginx ou Apache como proxy reverso para o Flask e PHP, e para gerenciar SSL/TLS.

#### App Engine (PaaS)
-   **Ideal para**: Escalabilidade automática, gerenciamento simplificado.
-   **Considerações**: 
    -   **Flask**: Pode ser implantado como um serviço Python padrão no App Engine Standard ou Flexible. Requer um `app.yaml` configurado.
    -   **PHP**: Pode ser implantado como um serviço PHP no App Engine Standard ou Flexible. Requer um `app.yaml` configurado.
    -   **Comunicação**: Os serviços Flask e PHP seriam implantados como serviços separados no App Engine e se comunicariam internamente via URLs de serviço (e.g., `http://flask-service.default.svc.cluster.local`).
    -   **Banco de Dados**: Use Cloud SQL (PostgreSQL/MySQL) para o banco de dados, pois SQLite não é adequado para App Engine.

### 2. Amazon Web Services (AWS)

#### EC2 (Máquina Virtual)
-   **Ideal para**: Controle total, flexibilidade.
-   **Passos**: 
    1.  Lance uma instância EC2 (e.g., Amazon Linux 2 ou Ubuntu Server).
    2.  Conecte-se via SSH.
    3.  Transfira os arquivos do projeto para a instância.
    4.  Execute o script `install.sh` na instância.
    5.  Configure o Security Group da instância para permitir tráfego nas portas `80`, `443`, `8080` e `5001`.
    6.  Assim como no GCP, use Nginx/Apache como proxy reverso e para SSL/TLS.

#### Elastic Beanstalk (PaaS)
-   **Ideal para**: Implantação simplificada, escalabilidade automática.
-   **Considerações**: 
    -   **Flask**: Crie um ambiente Python no Elastic Beanstalk. O `Procfile` e `requirements.txt` serão usados para configurar a aplicação.
    -   **PHP**: Crie um ambiente PHP no Elastic Beanstalk. O `composer.json` (se usado) e a estrutura de arquivos serão reconhecidos.
    -   **Comunicação**: Similar ao App Engine, os ambientes Elastic Beanstalk podem se comunicar internamente. Pode ser necessário configurar VPCs e Security Groups para comunicação privada.
    -   **Banco de Dados**: Use Amazon RDS (PostgreSQL/MySQL) para o banco de dados.

#### AWS Lambda (Serverless)
-   **Considerações**: Embora seja possível, implantar uma aplicação Flask e PHP completa em Lambda é mais complexo e pode não ser a melhor abordagem para este tipo de sistema. Seria mais adequado para APIs muito específicas e sem estado.

## 🔒 Segurança

-   **Credenciais**: Nunca armazene credenciais diretamente no código. Use variáveis de ambiente ou serviços de gerenciamento de segredos (e.g., Google Secret Manager, AWS Secrets Manager).
-   **HTTPS**: Sempre use HTTPS em produção. Configure um Load Balancer (GCP) ou Application Load Balancer (AWS) com certificados SSL/TLS.
-   **Firewall**: Restrinja o acesso às portas apenas ao necessário.
-   **Atualizações**: Mantenha o sistema operacional, PHP, Python e todas as bibliotecas atualizadas para proteger contra vulnerabilidades.

## 🛑 Como Parar os Serviços

Para parar os serviços que foram iniciados em background pelo script `install.sh`:

1.  **Encontre os PIDs (Process IDs):**
    ```bash
    ps aux | grep -E "(python main.py|php -S)" | grep -v grep
    ```
    Você verá algo como:
    ```
    ubuntu      1234  ... python main.py
    ubuntu      5678  ... php -S 0.0.0.0:8080
    ```
    Onde `1234` e `5678` são os PIDs.

2.  **Mate os processos:**
    ```bash
    kill 1234 5678
    ```
    Substitua `1234` e `5678` pelos PIDs reais dos seus processos.

---

**Desenvolvido por Manus AI**
**Data**: 29 de Agosto de 2025
**Versão**: 1.0

