import gspread
from oauth2client.service_account import ServiceAccountCredentials
import json
import os
from datetime import datetime

class GoogleSheetsService:
    def __init__(self):
        # Para usar com credenciais de service account
        # Você precisará criar um arquivo credentials.json no Google Cloud Console
        self.credentials_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'credentials.json')
        self.spreadsheet_id = '1ExDZRevPDuh2aYk6Ibck0uYFBxx2V1hRmwZFeIKoFO0'
        self.client = None
        
    def authenticate(self):
        """Autentica com o Google Sheets usando service account"""
        try:
            if not os.path.exists(self.credentials_path):
                print(f"Arquivo de credenciais não encontrado: {self.credentials_path}")
                return False
                
            scope = ['https://spreadsheets.google.com/feeds',
                    'https://www.googleapis.com/auth/drive']
            
            creds = ServiceAccountCredentials.from_json_keyfile_name(self.credentials_path, scope)
            self.client = gspread.authorize(creds)
            return True
        except Exception as e:
            print(f"Erro na autenticação: {e}")
            return False
    
    def get_current_month_sheet(self):
        """Obtém a planilha do mês atual"""
        try:
            if not self.client:
                if not self.authenticate():
                    return None
                    
            spreadsheet = self.client.open_by_key(self.spreadsheet_id)
            
            # Formato da aba: MM/YY (ex: 08/25)
            current_month = datetime.now().strftime('%m/%y')
            
            try:
                worksheet = spreadsheet.worksheet(current_month)
                return worksheet
            except gspread.WorksheetNotFound:
                # Se não encontrar a aba do mês atual, cria uma nova
                return self.create_month_sheet(spreadsheet, current_month)
                
        except Exception as e:
            print(f"Erro ao acessar planilha: {e}")
            return None
    
    def create_month_sheet(self, spreadsheet, month_name):
        """Cria uma nova aba para o mês"""
        try:
            # Cria a nova aba
            worksheet = spreadsheet.add_worksheet(title=month_name, rows=1000, cols=10)
            
            # Adiciona cabeçalhos
            headers = ['Nome', 'Tipo de Exame', 'Repasse', 'COMPARECEU', 'DATA', 'ANO Nasc']
            worksheet.append_row(headers)
            
            return worksheet
        except Exception as e:
            print(f"Erro ao criar nova aba: {e}")
            return None
    
    def add_patient_record(self, laudo_data):
        """Adiciona um registro de paciente na planilha"""
        try:
            worksheet = self.get_current_month_sheet()
            if not worksheet:
                return False
            
            # Calcula o ano de nascimento
            ano_nascimento = laudo_data['data_nascimento'].year if laudo_data.get('data_nascimento') else ''
            
            # Prepara os dados para inserção
            row_data = [
                laudo_data.get('nome_paciente', ''),
                laudo_data.get('tipo_exame', ''),
                '',  # Repasse - será preenchido manualmente
                '1',  # COMPARECEU - assume que compareceu se está gerando laudo
                laudo_data.get('data_exame', '').strftime('%d/%m/%Y %H:%M') if laudo_data.get('data_exame') else '',
                ano_nascimento
            ]
            
            # Adiciona a linha na planilha
            worksheet.append_row(row_data)
            return True
            
        except Exception as e:
            print(f"Erro ao adicionar registro: {e}")
            return False
    
    def update_patient_record(self, nome_paciente, data_exame, laudo_data):
        """Atualiza um registro existente na planilha"""
        try:
            worksheet = self.get_current_month_sheet()
            if not worksheet:
                return False
            
            # Busca o registro existente
            records = worksheet.get_all_records()
            
            for i, record in enumerate(records):
                if (record.get('Nome', '').lower() == nome_paciente.lower() and 
                    data_exame.strftime('%d/%m/%Y') in record.get('DATA', '')):
                    
                    # Atualiza a linha (i+2 porque começa do índice 0 e tem cabeçalho)
                    row_num = i + 2
                    
                    ano_nascimento = laudo_data['data_nascimento'].year if laudo_data.get('data_nascimento') else ''
                    
                    worksheet.update(f'A{row_num}:F{row_num}', [[
                        laudo_data.get('nome_paciente', ''),
                        laudo_data.get('tipo_exame', ''),
                        record.get('Repasse', ''),  # Mantém o valor existente
                        '1',  # COMPARECEU
                        laudo_data.get('data_exame', '').strftime('%d/%m/%Y %H:%M') if laudo_data.get('data_exame') else '',
                        ano_nascimento
                    ]])
                    
                    return True
            
            # Se não encontrou, adiciona novo registro
            return self.add_patient_record(laudo_data)
            
        except Exception as e:
            print(f"Erro ao atualizar registro: {e}")
            return False
    
    def get_patient_records(self, month=None):
        """Obtém todos os registros de pacientes"""
        try:
            if month:
                # Busca uma aba específica
                if not self.client:
                    if not self.authenticate():
                        return []
                        
                spreadsheet = self.client.open_by_key(self.spreadsheet_id)
                worksheet = spreadsheet.worksheet(month)
            else:
                # Busca a aba do mês atual
                worksheet = self.get_current_month_sheet()
                
            if not worksheet:
                return []
            
            return worksheet.get_all_records()
            
        except Exception as e:
            print(f"Erro ao obter registros: {e}")
            return []
    
    def create_credentials_template(self):
        """Cria um template do arquivo de credenciais"""
        config_dir = os.path.join(os.path.dirname(__file__), '..', 'config')
        os.makedirs(config_dir, exist_ok=True)
        
        template_path = os.path.join(config_dir, 'credentials_template.json')
        
        template = {
            "type": "service_account",
            "project_id": "SEU_PROJECT_ID",
            "private_key_id": "SEU_PRIVATE_KEY_ID",
            "private_key": "-----BEGIN PRIVATE KEY-----\nSUA_PRIVATE_KEY\n-----END PRIVATE KEY-----\n",
            "client_email": "SEU_SERVICE_ACCOUNT_EMAIL",
            "client_id": "SEU_CLIENT_ID",
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "client_x509_cert_url": "SUA_CERT_URL"
        }
        
        with open(template_path, 'w') as f:
            json.dump(template, f, indent=2)
        
        return template_path

