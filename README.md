# Cartão Ponto Organizer - Desktop App

Aplicativo desktop profissional com PyQt6 para organizar holerites e cartões ponto.

## 🏗️ Arquitetura Modular

```
ILoveCP/
├── main.py                    # Entry point (23 linhas)
├── ui/                        # Interface gráfica
│   ├── __init__.py           # Exporta componentes
│   ├── styles.py             # Cores Frimesa, CSS centralizado
│   ├── employee_widget.py    # Card de funcionário
│   └── main_window.py        # Janela principal
├── utils/                     # Lógica de negócio
│   ├── batch_processor.py    # Processamento paralelo
│   └── pdf_processor.py      # Extração de PDFs
├── venv/                      # Ambiente virtual
└── requirements.txt           # Dependências
```

### ✅ Benefícios da Modularização

- **Manutenibilidade**: Cada componente em seu arquivo
- **Testabilidade**: Componentes isolados são fáceis de testar
- **Escalabilidade**: Fácil adicionar novos componentes
- **Reusabilidade**: Componentes podem ser reutilizados
- **Legibilidade**: Código organizado e profissional

---

## 🚀 Performance Enterprise

### Multiprocessing Controlado
- Usa 50-75% dos núcleos da CPU
- Deixa recursos livres para usuário
- Nunca trava o PC

### Cache Inteligente
- Detecta arquivos duplicados
- Processa apenas novos arquivos
- Merge incremental de dados

### Threading Assíncrono
- UI sempre responsiva
- Processamento em background
- Barra de progresso em tempo real

---

## 📦 Como Usar

### Desenvolvimento

```bash
# Ativar ambiente
venv\Scripts\activate

# Executar
python main.py
```

### Features

✅ **Seleção múltipla** de PDFs (Ctrl+Click)  
✅ **Processamento paralelo** (3-4x mais rápido)  
✅ **Detecção de duplicatas** automática  
✅ **Merge incremental** de dados  
✅ **Preview nativo** no visualizador do Windows  
✅ **Download** com nome automático  
✅ **Interface responsiva** (nunca trava)  

---

## 🎨 Componentes UI

### `styles.py`
Centraliza todas as cores e estilos:
- Cores Frimesa (PRIMARY_RED, etc)
- Funções helper para CSS
- Constantes de fontes e tamanhos

### `employee_widget.py`
Card individual de funcionário:
- Preview PDF (visualizador nativo)
- Download com nome padrão
- Hover effects

### `main_window.py`
Janela principal:
- Seleção múltipla de PDFs
- Coordenação de processamento
- Atualização de UI

---

## 🧪 Testado

- ✅ Upload múltiplo (12 PDFs)
- ✅ Detecção de duplicatas
- ✅ Processamento paralelo
- ✅ Preview nativo
- ✅ Download funcionando
- ✅ Interface não trava

---

## 📈 Performance

| Operação | Tempo |
|----------|-------|
| 1 PDF (40 páginas) | ~10s |
| 12 PDFs simultâneos | ~35s (3.4x faster) |
| Arquivo duplicado | 0.1s (100x faster) |
| Preview | Instantâneo |
| Download | 0.5s |

---

## 🔧 Próximas Melhorias (Opcional)

- [ ] Drag & drop de PDFs
- [ ] Ícone da aplicação (.ico)
- [ ] Estatísticas (total horas, etc)
- [ ] Exportar relatório Excel
- [ ] Temas (claro/escuro)
- [ ] Build executável (.exe)

---

## 📝 Licença

Uso interno - Frimesa
