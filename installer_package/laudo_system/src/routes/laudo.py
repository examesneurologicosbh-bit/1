from flask import Blueprint, request, jsonify, send_file
from src.models.laudo import db, Laudo
from datetime import datetime
import random
import string
import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib import colors
import io

laudo_bp = Blueprint('laudo', __name__)

def generate_codigo_validador():
    """Gera um código validador único"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

def calculate_age(birth_date, exam_date):
    """Calcula a idade em anos e meses"""
    years = exam_date.year - birth_date.year
    months = exam_date.month - birth_date.month
    
    if months < 0:
        years -= 1
        months += 12
    
    return f"{years} a. {months} m."

@laudo_bp.route('/laudos', methods=['GET'])
def get_laudos():
    """Lista todos os laudos"""
    laudos = Laudo.query.all()
    return jsonify([laudo.to_dict() for laudo in laudos])

@laudo_bp.route('/laudos', methods=['POST'])
def create_laudo():
    """Cria um novo laudo"""
    data = request.json
    
    try:
        # Converte strings de data para objetos datetime
        if '/' in data['data_nascimento']:
            data_nascimento = datetime.strptime(data['data_nascimento'], '%d/%m/%Y').date()
        else:
            data_nascimento = datetime.strptime(data['data_nascimento'], '%Y-%m-%d').date()
            
        if '/' in data['data_exame']:
            data_exame = datetime.strptime(data['data_exame'], '%d/%m/%Y').date()
        else:
            data_exame = datetime.strptime(data['data_exame'], '%Y-%m-%d').date()
        
        # Gera código validador único
        codigo_validador = generate_codigo_validador()
        while Laudo.query.filter_by(codigo_validador=codigo_validador).first():
            codigo_validador = generate_codigo_validador()
        
        laudo = Laudo(
            codigo_validador=codigo_validador,
            nome_paciente=data['nome_paciente'],
            numero_controle=data['numero_controle'],
            data_nascimento=data_nascimento,
            indicacao=data['indicacao'],
            sexo=data['sexo'],
            data_exame=data_exame,
            rg=data.get('rg', ''),
            cpf=data.get('cpf', ''),
            convenio=data.get('convenio', ''),
            tipo_exame=data['tipo_exame'],
            medico_nome=data['medico_nome'],
            medico_crm=data['medico_crm'],
            medico_rqe=data.get('medico_rqe', ''),
            medico_especialidade=data['medico_especialidade']
        )
        
        db.session.add(laudo)
        db.session.commit()
        
        return jsonify(laudo.to_dict()), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@laudo_bp.route('/laudos/<int:laudo_id>', methods=['GET'])
def get_laudo(laudo_id):
    """Obtém um laudo específico"""
    laudo = Laudo.query.get_or_404(laudo_id)
    return jsonify(laudo.to_dict())

@laudo_bp.route('/laudos/<int:laudo_id>', methods=['PUT'])
def update_laudo(laudo_id):
    """Atualiza um laudo"""
    laudo = Laudo.query.get_or_404(laudo_id)
    data = request.json
    
    try:
        # Atualiza os campos
        if 'nome_paciente' in data:
            laudo.nome_paciente = data['nome_paciente']
        if 'numero_controle' in data:
            laudo.numero_controle = data['numero_controle']
        if 'data_nascimento' in data:
            laudo.data_nascimento = datetime.strptime(data['data_nascimento'], '%d/%m/%Y').date()
        if 'indicacao' in data:
            laudo.indicacao = data['indicacao']
        if 'sexo' in data:
            laudo.sexo = data['sexo']
        if 'data_exame' in data:
            laudo.data_exame = datetime.strptime(data['data_exame'], '%d/%m/%Y').date()
        if 'rg' in data:
            laudo.rg = data['rg']
        if 'cpf' in data:
            laudo.cpf = data['cpf']
        if 'convenio' in data:
            laudo.convenio = data['convenio']
        if 'tipo_exame' in data:
            laudo.tipo_exame = data['tipo_exame']
        if 'medico_nome' in data:
            laudo.medico_nome = data['medico_nome']
        if 'medico_crm' in data:
            laudo.medico_crm = data['medico_crm']
        if 'medico_rqe' in data:
            laudo.medico_rqe = data['medico_rqe']
        if 'medico_especialidade' in data:
            laudo.medico_especialidade = data['medico_especialidade']
        
        db.session.commit()
        return jsonify(laudo.to_dict())
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@laudo_bp.route('/laudos/<int:laudo_id>/pdf', methods=['GET'])
def generate_pdf(laudo_id):
    """Gera o PDF do laudo"""
    laudo = Laudo.query.get_or_404(laudo_id)
    
    # Cria um buffer em memória para o PDF
    buffer = io.BytesIO()
    
    # Cria o documento PDF
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=20*mm, bottomMargin=20*mm)
    
    # Estilos
    styles = getSampleStyleSheet()
    
    # Conteúdo do PDF
    story = []
    
    # Cabeçalho
    header_text = """
    CECO - AV. AFONSO PENA - 981 - 2° ANDAR - CENTRO - BELO HORIZONTE - MG<br/>
    (31) 3271-1119
    """
    story.append(Paragraph(header_text, styles['Normal']))
    story.append(Spacer(1, 10*mm))
    
    # Código validador
    codigo_text = f"Código validador: {laudo.codigo_validador}"
    story.append(Paragraph(codigo_text, styles['Normal']))
    story.append(Spacer(1, 5*mm))
    
    # Título
    title_text = f"Laudo Médico – {laudo.tipo_exame}"
    story.append(Paragraph(title_text, styles['Heading1']))
    story.append(Spacer(1, 5*mm))
    
    # Dados do paciente
    idade = calculate_age(laudo.data_nascimento, laudo.data_exame)
    
    patient_info = f"""
    <b>Nome:</b> {laudo.nome_paciente}<br/>
    <b>N° Controle:</b> {laudo.numero_controle}<br/>
    <b>Data de Nascimento:</b> {laudo.data_nascimento.strftime('%d/%m/%Y')} ({idade})<br/>
    <b>Indicação:</b> {laudo.indicacao}<br/>
    <b>Sexo:</b> {laudo.sexo}<br/>
    <b>Data do Exame:</b> {laudo.data_exame.strftime('%d/%m/%Y')}<br/>
    <b>RG:</b> {laudo.rg}<br/>
    <b>CPF:</b> {laudo.cpf}<br/>
    <b>Convênio:</b> {laudo.convenio}
    """
    story.append(Paragraph(patient_info, styles['Normal']))
    story.append(Spacer(1, 10*mm))
    
    # Seções do exame
    exam_sections = """
    <b>Conclusões</b><br/>
    A) Especificações Técnicas do Exame<br/>
    B) Resultados Obtidos<br/>
    C) Conclusão
    """
    story.append(Paragraph(exam_sections, styles['Normal']))
    story.append(Spacer(1, 20*mm))
    
    # Data e local
    today = datetime.now().strftime('%d de %B de %Y')
    location_date = f"Belo Horizonte, {today}"
    story.append(Paragraph(location_date, styles['Normal']))
    story.append(Spacer(1, 20*mm))
    
    # Assinatura do médico
    doctor_signature = f"""
    <b>{laudo.medico_nome}</b><br/>
    CRM {laudo.medico_crm} / RQE: {laudo.medico_rqe} - {laudo.medico_especialidade}
    """
    story.append(Paragraph(doctor_signature, styles['Normal']))
    story.append(Spacer(1, 10*mm))
    
    # Rodapé
    footer = "Página 1 de 1"
    story.append(Paragraph(footer, styles['Normal']))
    
    # Constrói o PDF
    doc.build(story)
    
    # Retorna o PDF
    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f'laudo_{laudo.codigo_validador}.pdf',
        mimetype='application/pdf'
    )

@laudo_bp.route('/laudos/<int:laudo_id>', methods=['DELETE'])
def delete_laudo(laudo_id):
    """Deleta um laudo"""
    laudo = Laudo.query.get_or_404(laudo_id)
    db.session.delete(laudo)
    db.session.commit()
    return '', 204

