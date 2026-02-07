"""
Processador de PDFs - Versão standalone para desktop app
Adaptado do projeto Streamlit
"""
import re
import io
import pdfplumber
from pypdf import PdfReader


def process_pdf(pdf_path):
    """
    Processa um PDF e retorna lista de documentos encontrados.
    Versão standalone sem dependência do Streamlit.
    """
    extracted_docs = []
    
    with open(pdf_path, 'rb') as file:
        pdf_bytes = file.getvalue() if hasattr(file, 'getvalue') else file.read()
        
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        pdf_reader = PdfReader(io.BytesIO(pdf_bytes))
        
        for i, page in enumerate(pdf.pages):
            width = page.width
            height = page.height
            mid_x = width / 2
            
            # Zonas de Texto
            left_crop = page.within_bbox((0, 0, mid_x, height))
            right_crop = page.within_bbox((mid_x, 0, width, height))
            
            left_text = left_crop.extract_text() or ""
            right_text = right_crop.extract_text() or ""
            
            # --- DETECÇÃO ---
            is_ponto_left = "Cartão Ponto" in left_text
            is_holerite_left = any(kw in left_text for kw in ["Demonstrativo de Pagamento", "Holerite", "Recibo de Pagamento"])
            has_bank_left = any(kw in left_text for kw in ["Banco de Horas", "Saldo Atual", "Bancos de Horas"])
            
            is_ponto_right = "Cartão Ponto" in right_text
            is_holerite_right = any(kw in right_text for kw in ["Demonstrativo de Pagamento", "Holerite", "Recibo de Pagamento"])
            has_bank_right = any(kw in right_text for kw in ["Banco de Horas", "Saldo Atual", "Bancos de Horas"])
            is_protocolo_left = "Protocolo de Entrega" in left_text
            is_protocolo_right = "Protocolo de Entrega" in right_text
            
            side_to_save = None
            doc_type = "OUTROS"
            
            # Lógica de Decisão
            if is_ponto_left:
                side_to_save, doc_type = 'LEFT', 'PONTO'
            elif is_ponto_right and not is_ponto_left:
                side_to_save, doc_type = 'RIGHT', 'PONTO'
            elif is_holerite_left or is_holerite_right:
                doc_type = 'HOLERITE'
                if is_holerite_left and is_holerite_right:
                    if has_bank_left: side_to_save = 'LEFT'
                    elif has_bank_right: side_to_save = 'RIGHT'
                    elif is_protocolo_right: side_to_save = 'LEFT'
                    elif is_protocolo_left: side_to_save = 'RIGHT'
                    else: side_to_save = 'LEFT'
                elif is_holerite_left: side_to_save = 'LEFT'
                elif is_holerite_right: side_to_save = 'RIGHT'
            
            if side_to_save:
                target_text = left_text if side_to_save == 'LEFT' else right_text
                target_crop = left_crop if side_to_save == 'LEFT' else right_crop
                
                # Extração específica para PONTO
                if doc_type == "PONTO":
                    nome = extract_ponto_employee(target_crop, target_text)
                    
                    # Tenta extrair data de admissão do outro lado (Holerite)
                    other_text = right_text if side_to_save == 'LEFT' else left_text
                    _, _, _, admissao = extract_metadata(other_text)
                    
                    # Extrai mês/ano do período
                    mes, ano = 1, 0
                    period_match = re.search(r"Período:?\s*(\d{2})/(\d{2})/(\d{4})\s*a", target_text)
                    if period_match:
                        mes = int(period_match.group(2))
                        ano = int(period_match.group(3))
                    else:
                        alt_match = re.search(r"Per[ií]odo[:\s]*(\d{2})[/\.](\d{2})[/\.](\d{4})", target_text, re.IGNORECASE)
                        if alt_match:
                            mes = int(alt_match.group(2))
                            ano = int(alt_match.group(3))
                else:
                    nome, mes, ano, admissao = extract_metadata(target_text)
                
                # Tentativa de recuperação do outro lado
                if nome == "Desconhecido":
                    other_text = right_text if side_to_save == 'LEFT' else left_text
                    other_nome, _, _, other_admissao = extract_metadata(other_text)
                    if other_nome != "Desconhecido":
                        nome = other_nome
                        if admissao == "-":
                            admissao = other_admissao

                # FILTRO: Ignora páginas sem funcionário identificado
                if nome == "Desconhecido":
                    continue
                
                extracted_docs.append({
                    "source_file": pdf_path,
                    "page_index": i,
                    "employee": nome,
                    "admission": admissao,
                    "period": f"{mes:02d}/{ano}",
                    "tipo": doc_type,
                    "crop_side": side_to_save,
                    # "original_pdf_bytes": pdf_bytes, # REMOVIDO PARA ECONOMIZAR MEMÓRIA
                    "raw_text": target_text
                })
                
    return extracted_docs


def extract_metadata(text):
    """Extrai Nome, Mês, Ano e Data de Admissão"""
    emp_match = re.search(r"(?:Empregado|Funcion[áa]rio|Matr[íi]cula|Colaborador):\s*(\d+)\s*[-–]\s*([A-ZÁÉÍÓÚÃÕÇ\s.]+)", text, re.IGNORECASE)
    
    if not emp_match:
        candidates = re.findall(r"^(\d+)\s+([A-ZÁÉÍÓÚÃÕÇ\s.-]+)", text, re.MULTILINE)
        for code, name in candidates:
            if not re.search(r"FRIMESA|CNPJ|COOPERATIVA|P[áa]gina|Data|Emiss[ãa]o", name, re.IGNORECASE):
                if len(name.strip().split()) >= 2:
                    emp_match = type('obj', (object,), {'group': lambda x: code if x==1 else name})
                    break
    
    admissao_match = re.search(r"Admiss[ãa]o:?\s*(\d{2}/\d{2}/\d{4})", text, re.IGNORECASE)
    data_match = re.search(r"(\d{2})/(\d{4})", text)
    
    nome = "Desconhecido"
    mes, ano = 0, 0
    admissao = "-"
    
    if emp_match:
        raw_name = emp_match.group(2)
        clean_name = re.split(r"Cargo|Localização|Seção|DATA|CTPS|Referência|Admissão", raw_name, flags=re.IGNORECASE)[0]
        nome = f"{emp_match.group(1)} - {clean_name.strip()}"
        
        if not admissao_match:
            try:
                name_idx = text.find(raw_name)
                context = text[name_idx:name_idx+100]
                date_search = re.search(r"(\d{2}/\d{2}/\d{4})", context)
                if date_search:
                    admissao = date_search.group(1)
            except:
                pass

    if data_match:
        mes = int(data_match.group(1))
        ano = int(data_match.group(2))
    
    if admissao_match:
        admissao = admissao_match.group(1)
        
    return nome, mes, ano, admissao


def extract_ponto_employee(page, target_text):
    """Extração especializada para Cartão Ponto."""
    try:
        emp_match = re.search(r"(\d{4,6})\s+([A-ZÁÉÍÓÚÃÕÇ\s]+(?:DA|DE|DO)\s+[A-ZÁÉÍÓÚÃÕÇ\s]+)", target_text, re.MULTILINE)
        if emp_match:
            code = emp_match.group(1)
            name = emp_match.group(2).strip()
            if len(name.split()) >= 2 and not re.search(r"FRIMESA|COOPERATIVA|EMPRESA", name, re.IGNORECASE):
                return f"{code} - {name}"
        
        words = page.extract_words(x_tolerance=3, y_tolerance=3)
        page_height = page.height
        lower_half_words = [w for w in words if w['top'] > page_height * 0.5]
        
        for i, word in enumerate(lower_half_words):
            text = word['text']
            if re.match(r'^\d{4,6}$', text):
                name_parts = []
                for j in range(i+1, min(i+10, len(lower_half_words))):
                    next_word = lower_half_words[j]['text']
                    if re.match(r'^\d+$', next_word) or next_word in ['Seção', 'Cargo', 'Centro']:
                        break
                    if next_word.isupper() and len(next_word) > 2:
                        name_parts.append(next_word)
                    elif len(name_parts) > 0:
                        break
                
                if len(name_parts) >= 2:
                    full_name = ' '.join(name_parts)
                    return f"{text} - {full_name}"
        
        return "Desconhecido"
    except Exception as e:
        print(f"Erro na extração de Ponto: {e}")
        return "Desconhecido"


def merge_employee_pdfs(employee_docs):
    """
    Mescla todos os PDFs de um funcionário em um único arquivo.
    Retorna bytes do PDF mesclado.
    """
    from pypdf import PdfWriter, PdfReader
    import io
    
    # Ordenar: Ano/Mês crescente, Ponto antes de Holerite
    sorted_docs = sorted(
        employee_docs,
        key=lambda x: (
            int(x['period'].split('/')[1]),  # Ano
            int(x['period'].split('/')[0]),  # Mês
            0 if x['tipo'] == 'PONTO' else 1  # Ponto primeiro
        )
    )
    
    writer = PdfWriter()
    
    for doc in sorted_docs:
        try:
            # Carregar PDF original do disco (mais eficiente que memória)
            if 'source_file' in doc and doc['source_file']:
                pdf_reader = PdfReader(doc['source_file'])
                page = pdf_reader.pages[doc['page_index']]
                
                # Aplicar cropbox
                width = float(page.mediabox.width)
                height = float(page.mediabox.height)
                
                if doc['crop_side'] == 'LEFT':
                    page.cropbox.upper_right = (width / 2, height)
                else:  # RIGHT
                    page.cropbox.lower_left = (width / 2, 0)
                
                writer.add_page(page)
            else:
                print(f"Aviso: source_file não encontrado para documento")
        except Exception as e:
            print(f"Erro ao mesclar documento: {e}")
            continue
    
    # Retornar bytes
    output = io.BytesIO()
    writer.write(output)
    return output.getvalue()
