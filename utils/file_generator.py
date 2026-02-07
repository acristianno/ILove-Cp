import io
import zipfile
import re
from collections import defaultdict
from utils.pdf_processor import merge_employee_pdfs

def generate_zip(entries):
    """Gera o ZIP final com um PDF por funcionário (mesclado)."""
    output_zip = io.BytesIO()
    
    # 1. Agrupar por funcionário
    employees_docs = defaultdict(list)
    for entry in entries:
        employees_docs[entry['employee']].append(entry)
    
    with zipfile.ZipFile(output_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        # 2. Processar cada funcionário
        for employee_name, docs in employees_docs.items():
            try:
                # Gera PDF mesclado para o funcionário
                merged_pdf_bytes = merge_employee_pdfs(docs)
                
                # Gera nome do arquivo
                safe_name = re.sub(r'[^a-zA-Z0-9\s\-_]', '', employee_name).strip()
                filename = f"{safe_name}.pdf"
                
                # Salva no ZIP
                zf.writestr(filename, merged_pdf_bytes)
                
            except Exception as e:
                print(f"Erro ao gerar PDF para {employee_name}: {e}")
                
    output_zip.seek(0)
    return output_zip
