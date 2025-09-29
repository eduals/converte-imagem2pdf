import streamlit as st
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO
import tempfile
import os

def criar_pdf_com_imagens(imagens):
    """
    Cria um PDF com uma imagem por página
    """
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    largura_pagina, altura_pagina = A4
    
    for idx, imagem_file in enumerate(imagens):
        # Abre a imagem
        img = Image.open(imagem_file)
        
        # Salva temporariamente para uso no ReportLab
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
            # Converte para RGB se necessário (para evitar problemas com PNG transparente)
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            
            img.save(tmp_file.name, 'JPEG', quality=95)
            tmp_path = tmp_file.name
        
        # Calcula dimensões mantendo proporção
        img_width, img_height = img.size
        aspect = img_height / img_width
        
        # Ajusta para caber na página com margens
        margem = 30
        max_width = largura_pagina - 2 * margem
        max_height = altura_pagina - 2 * margem
        
        if img_width > img_height:
            # Imagem landscape
            width = min(max_width, img_width)
            height = width * aspect
            if height > max_height:
                height = max_height
                width = height / aspect
        else:
            # Imagem portrait
            height = min(max_height, img_height)
            width = height / aspect
            if width > max_width:
                width = max_width
                height = width * aspect
        
        # Centraliza a imagem na página
        x = (largura_pagina - width) / 2
        y = (altura_pagina - height) / 2
        
        # Desenha a imagem
        c.drawImage(tmp_path, x, y, width=width, height=height)
        
        # Remove arquivo temporário
        os.unlink(tmp_path)
        
        # Nova página para próxima imagem (exceto na última)
        if idx < len(imagens) - 1:
            c.showPage()
    
    c.save()
    buffer.seek(0)
    return buffer

def main():
    st.set_page_config(
        page_title="Gerador de PDF - Imóveis",
        page_icon="🏠",
        layout="centered"
    )
    
    st.title("🏠 Gerador de PDF para Imóveis")
    st.write("Faça upload de várias imagens e gere um PDF com uma imagem por página")
    
    # Upload de múltiplos arquivos
    uploaded_files = st.file_uploader(
        "Arraste e solte as imagens aqui ou clique para fazer upload",
        type=['png', 'jpg', 'jpeg', 'webp'],
        accept_multiple_files=True,
        help="Você pode selecionar várias imagens de uma vez"
    )
    
    if uploaded_files:
        st.success(f"✅ {len(uploaded_files)} imagem(ns) carregada(s)")
        
        # Preview das imagens
        with st.expander("👁️ Visualizar imagens carregadas", expanded=True):
            cols = st.columns(3)
            for idx, file in enumerate(uploaded_files):
                with cols[idx % 3]:
                    st.image(file, caption=file.name, use_container_width=True)
        
        # Botão para gerar PDF
        if st.button("📄 Gerar PDF", type="primary", use_container_width=True):
            with st.spinner("Gerando PDF..."):
                try:
                    # Reset file pointers
                    for f in uploaded_files:
                        f.seek(0)
                    
                    pdf_buffer = criar_pdf_com_imagens(uploaded_files)
                    
                    st.success("✅ PDF gerado com sucesso!")
                    
                    # Botão de download
                    st.download_button(
                        label="⬇️ Baixar PDF",
                        data=pdf_buffer,
                        file_name="imovel_fotos.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                    
                except Exception as e:
                    st.error(f"❌ Erro ao gerar PDF: {str(e)}")
    else:
        st.info("👆 Faça upload de pelo menos uma imagem para começar")
    
    # Rodapé com informações
    st.divider()
    st.caption("💡 Dica: As imagens serão automaticamente ajustadas para caber em cada página mantendo suas proporções")

if __name__ == "__main__":
    main()