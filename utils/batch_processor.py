"""
Sistema de processamento paralelo enterprise-grade
Gerencia múltiplos PDFs com controle de recursos
"""

import hashlib
import multiprocessing
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from PyQt6.QtCore import QThread, pyqtSignal
import os


def calculate_file_hash(file_path):
    """Calcula MD5 hash de um arquivo de forma eficiente"""
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        # Lê em chunks para não sobrecarregar RAM
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def process_single_pdf_worker(pdf_path):
    """
    Worker function para processar um único PDF
    Roda em processo separado para true paralelismo
    """
    try:
        from utils.pdf_processor import process_pdf
        import fitz
        
        # Calcula hash
        file_hash = calculate_file_hash(pdf_path)
        
        # Conta páginas
        doc = fitz.open(pdf_path)
        page_count = len(doc)
        doc.close()
        
        # Processa PDF
        data = process_pdf(pdf_path)
        
        # Injeta o caminho do arquivo em cada entrada para uso futuro (geração de zip)
        for entry in data:
            entry['source_path'] = pdf_path
        
        return {
            'success': True,
            'file_path': pdf_path,
            'file_hash': file_hash,
            'data': data,
            'doc_count': len(data),
            'page_count': page_count
        }
        
    except Exception as e:
        return {
            'success': False,
            'file_path': pdf_path,
            'error': str(e)
        }


class BatchPDFProcessorThread(QThread):
    """
    Thread para processar múltiplos PDFs em paralelo
    Com controle inteligente de recursos
    """
    
    # Signals
    file_progress = pyqtSignal(str, str, int)  # (filename, status, progress)
    overall_progress = pyqtSignal(int, int)  # (current, total)
    phase_changed = pyqtSignal(str, int)  # (phase_name, progress_percentage)
    file_completed = pyqtSignal(dict)  # resultado de um arquivo
    all_completed = pyqtSignal(dict)  # todos os resultados
    log = pyqtSignal(str)  # mensagens de log
    error = pyqtSignal(str, str)  # (filename, error)
    
    def __init__(self, pdf_paths, processed_cache=None):
        super().__init__()
        self.pdf_paths = pdf_paths
        self.processed_cache = processed_cache or {}
        self.should_cancel = False
        
    def run(self):
        """Processa PDFs em paralelo com controle de recursos"""
        try:
            total_files = len(self.pdf_paths)
            
            # FASE 1: CARREGANDO (0-10%)
            self.phase_changed.emit("📂 Lendo arquivos...", 5)
            self.log.emit(f"🚀 Iniciando processamento de {total_files} arquivos")
            
            # Determina número ótimo de workers
            cpu_count = multiprocessing.cpu_count()
            max_workers = max(1, min(cpu_count - 2, cpu_count // 2 + 1))
            self.log.emit(f"⚙️ Usando {max_workers} workers (CPU: {cpu_count} núcleos)")
            
            # Filtrar arquivos já processados
            self.phase_changed.emit("🔍 Verificando cache...", 8)
            files_to_process = []
            cached_count = 0
            
            for pdf_path in self.pdf_paths:
                if self.should_cancel:
                    break
                    
                file_hash = calculate_file_hash(pdf_path)
                
                if file_hash in self.processed_cache:
                    filename = Path(pdf_path).name
                    self.log.emit(f"⚡ Cache: {filename}")
                    self.file_progress.emit(filename, "cached", 100)
                    cached_count += 1
                else:
                    files_to_process.append(pdf_path)
            
            if cached_count > 0:
                self.log.emit(f"✓ {cached_count} arquivos encontrados em cache")
            
            # FASE 2: PROCESSANDO (10-90%)
            self.phase_changed.emit("⚙️ Processando PDFs...", 10)
            all_results = {}
            completed_count = cached_count
            
            if files_to_process and not self.should_cancel:
                # Configura ProcessPoolExecutor
                with ProcessPoolExecutor(max_workers=max_workers) as executor:
                    future_to_path = {
                        executor.submit(process_single_pdf_worker, path): path 
                        for path in files_to_process
                    }
                    
                    # Processa resultados conforme completam
                    for future in as_completed(future_to_path):
                        if self.should_cancel:
                            executor.shutdown(wait=False, cancel_futures=True)
                            break
                            
                        pdf_path = future_to_path[future]
                        filename = Path(pdf_path).name
                        
                        try:
                            result = future.result()
                            
                            if result['success']:
                                # Sucesso
                                self.log.emit(f"✓ {filename}: {result['doc_count']} documentos")
                                self.file_progress.emit(filename, "completed", 100)
                                
                                # Adiciona ao cache
                                self.processed_cache[result['file_hash']] = result['data']
                                all_results[pdf_path] = result['data']
                                
                                completed_count += 1
                                
                                # Atualiza progresso (10% a 90%)
                                progress = 10 + int((completed_count / total_files) * 80)
                                self.phase_changed.emit(
                                    f"⚙️ Processando PDFs... ({completed_count}/{total_files})", 
                                    progress
                                )
                                self.overall_progress.emit(completed_count, total_files)
                                self.file_completed.emit(result)
                                
                            else:
                                # Erro
                                self.log.emit(f"❌ {filename}: {result['error']}")
                                self.file_progress.emit(filename, "error", 0)
                                self.error.emit(filename, result['error'])
                                
                        except Exception as e:
                            self.log.emit(f"❌ {filename}: {str(e)}")
                            self.file_progress.emit(filename, "error", 0)
                            self.error.emit(filename, str(e))
            
            # FASE 3: ORGANIZANDO (90-100%)
            self.phase_changed.emit("📋 Organizando resultados...", 95)
            
            # Combina resultados (cache + novos)
            final_result = {
                'total_files': total_files,
                'processed': len(files_to_process),
                'cached': cached_count,
                'all_data': all_results,
                'cache': self.processed_cache
            }
            
            self.phase_changed.emit("✅ Concluído!", 100)
            self.log.emit(f"✅ Processamento concluído!")
            self.log.emit(f"   • {len(files_to_process)} arquivos processados")
            self.log.emit(f"   • {cached_count} do cache")
            
            self.all_completed.emit(final_result)
            
        except Exception as e:
            self.log.emit(f"❌ Erro crítico: {str(e)}")
            self.error.emit("Sistema", str(e))
    
    def cancel(self):
        """Cancela o processamento"""
        self.should_cancel = True


def set_low_priority():
    """Define prioridade baixa para o processo (Windows)"""
    try:
        import psutil
        p = psutil.Process(os.getpid())
        
        if os.name == 'nt':  # Windows
            p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
        else:  # Unix
            p.nice(10)
            
    except ImportError:
        # psutil não instalado, ignora
        pass
    except Exception:
        # Erro ao definir prioridade, ignora
        pass
