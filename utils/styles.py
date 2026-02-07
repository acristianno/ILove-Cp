"""
Estilos CSS para o aplicativo Streamlit.
"""

def get_css():
    """Retorna o CSS customizado da aplicação."""
    return """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
            color: #1f2937;
        }

        /* Layout Limpo - Fundo Branco/Cinza Claro */
        .stApp {
            background-color: #f3f4f6;
        }

        /* Remove padding padrão do Streamlit */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 0rem;
            max-width: 100%;
        }

        /* Cards */
        .css-1r6slb0, .stFileUploader, .stDataFrame {
            background-color: white;
            border-radius: 0.75rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            padding: 1.5rem;
        }

        /* Upload Area Style */
        .stFileUploader {
            border-color: #e5e7eb;
        }

        /* Botões */
        .stButton>button {
            background-color: #ef4444;
            color: white;
            font-weight: 600;
            border-radius: 0.5rem;
            border: none;
            height: 3rem;
            transition: background-color 0.2s;
        }
        .stButton>button:hover {
            background-color: #dc2626;
            color: white;
        }

        /* Sidebar compacta */
        [data-testid="stSidebar"] {
            background-color: white;
        }
    </style>
    """
