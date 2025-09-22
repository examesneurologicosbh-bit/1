from flask import Blueprint, request, jsonify
from src.services.google_sheets import GoogleSheetsService
from src.models.laudo import Laudo
from datetime import datetime

sheets_bp = Blueprint('sheets', __name__)

@sheets_bp.route('/sheets/sync/<int:laudo_id>', methods=['POST'])
def sync_laudo_to_sheets(laudo_id):
    """Sincroniza um laudo com o Google Sheets"""
    try:
        laudo = Laudo.query.get_or_404(laudo_id)
        
        sheets_service = GoogleSheetsService()
        
        laudo_data = {
            'nome_paciente': laudo.nome_paciente,
            'tipo_exame': laudo.tipo_exame,
            'data_exame': laudo.data_exame,
            'data_nascimento': laudo.data_nascimento
        }
        
        success = sheets_service.add_patient_record(laudo_data)
        
        if success:
            return jsonify({'message': 'Laudo sincronizado com sucesso'}), 200
        else:
            return jsonify({'error': 'Erro ao sincronizar com Google Sheets'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@sheets_bp.route('/sheets/records', methods=['GET'])
def get_sheets_records():
    """Obtém registros do Google Sheets"""
    try:
        month = request.args.get('month')  # Formato: MM/YY
        
        sheets_service = GoogleSheetsService()
        records = sheets_service.get_patient_records(month)
        
        return jsonify(records), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@sheets_bp.route('/sheets/setup', methods=['POST'])
def setup_credentials():
    """Configura as credenciais do Google Sheets"""
    try:
        credentials_data = request.json
        
        sheets_service = GoogleSheetsService()
        
        # Cria o diretório de configuração se não existir
        import os
        config_dir = os.path.join(os.path.dirname(__file__), '..', 'config')
        os.makedirs(config_dir, exist_ok=True)
        
        # Salva as credenciais
        credentials_path = os.path.join(config_dir, 'credentials.json')
        
        import json
        with open(credentials_path, 'w') as f:
            json.dump(credentials_data, f, indent=2)
        
        # Testa a autenticação
        if sheets_service.authenticate():
            return jsonify({'message': 'Credenciais configuradas com sucesso'}), 200
        else:
            return jsonify({'error': 'Erro ao autenticar com as credenciais fornecidas'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@sheets_bp.route('/sheets/test', methods=['GET'])
def test_connection():
    """Testa a conexão com o Google Sheets"""
    try:
        sheets_service = GoogleSheetsService()
        
        if sheets_service.authenticate():
            # Tenta acessar a planilha
            worksheet = sheets_service.get_current_month_sheet()
            if worksheet:
                return jsonify({
                    'status': 'success',
                    'message': 'Conexão com Google Sheets estabelecida',
                    'worksheet_title': worksheet.title
                }), 200
            else:
                return jsonify({
                    'status': 'error',
                    'message': 'Erro ao acessar a planilha'
                }), 500
        else:
            return jsonify({
                'status': 'error',
                'message': 'Erro na autenticação'
            }), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@sheets_bp.route('/sheets/credentials-template', methods=['GET'])
def get_credentials_template():
    """Retorna um template para as credenciais"""
    try:
        sheets_service = GoogleSheetsService()
        template_path = sheets_service.create_credentials_template()
        
        return jsonify({
            'message': 'Template criado',
            'path': template_path,
            'instructions': [
                '1. Acesse o Google Cloud Console',
                '2. Crie um novo projeto ou selecione um existente',
                '3. Ative a API do Google Sheets',
                '4. Crie uma conta de serviço',
                '5. Baixe o arquivo JSON das credenciais',
                '6. Use o endpoint /api/sheets/setup para configurar'
            ]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

