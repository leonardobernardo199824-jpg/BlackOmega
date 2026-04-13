import cv2
import os
import numpy as np
from yt_dlp import YoutubeDL
from moviepy.editor import VideoFileClip, vfx
import logging
from datetime import datetime

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CS2Pipeline:
    def __init__(self, query, output_dir="outputs"):
        self.query = query
        self.output_dir = output_dir
        self.raw_path = os.path.join(output_dir, "raw_highlight.mp4")
        self.processed_path = os.path.join(output_dir, "final_highlight_4k.mp4")
        
        # Criar diretório de saída se não existir
        os.makedirs(output_dir, exist_ok=True)

    # AGENTE 1: O Pesquisador (Scraper)
    def agent_researcher(self):
        logger.info("[AGENTE 1] 🔍 Buscando highlights de CS2...")
        try:
            ydl_opts = {
                'format': 'bestvideo[height<=1080]+bestaudio/best',
                'default_search': 'ytsearch1',
                'outtmpl': self.raw_path.replace('.mp4', ''),
                'noplaylist': True,
                'quiet': False,
            }
            with YoutubeDL(ydl_opts) as ydl:
                ydl.download([f"{self.query} cs2 highlights clips"])
            logger.info(f"✅ Vídeo baixado: {self.raw_path}")
            return self.raw_path
        except Exception as e:
            logger.error(f"❌ Erro ao buscar vídeo: {e}")
            raise

    # AGENTE 2: O Filtro (OpenCV Cleaner)
    def agent_cleaner(self, input_path):
        logger.info("[AGENTE 2] 🎬 Removendo elementos indesejados...")
        try:
            clip = VideoFileClip(input_path)
            
            # Remove áudio original (evita copyright)
            clip = clip.without_audio()
            logger.info("  ✓ Áudio removido")
            
            # Crop para remover webcam e overlays
            w, h = clip.size
            clip_cleaned = clip.fx(vfx.crop, x1=w*0.05, y1=0, x2=w*0.95, y2=h*0.9)
            logger.info("  ✓ Crop aplicado (16:9)")
            
            return clip_cleaned
        except Exception as e:
            logger.error(f"❌ Erro na limpeza: {e}")
            raise

    # AGENTE 3: O Auditor (Rectifier)
    def agent_auditor(self, clip):
        logger.info("[AGENTE 3] 🔍 Verificando integridade e corrigindo cores...")
        try:
            # Correção de contraste
            rectified_clip = clip.fx(vfx.colorx, 1.2)
            logger.info("  ✓ Contraste ajustado")
            
            if rectified_clip.duration < 1:
                raise ValueError("Clip muito curto ou corrompido")
            
            logger.info(f"  ✓ Duração: {rectified_clip.duration:.2f}s")
            return rectified_clip
        except Exception as e:
            logger.error(f"❌ Erro na auditoria: {e}")
            raise

    # AGENTE 4: O Produtor (4K Upscaler)
    def agent_producer(self, clip):
        logger.info("[AGENTE 4] 🎥 Renderizando em 4K (2160p)...")
        try:
            final_clip = clip.resize(height=2160)
            logger.info("  ✓ Upscale para 4K completo")
            
            final_clip.write_videofile(
                self.processed_path,
                codec="libx264",
                audio=False,
                bitrate="20000k",
                threads=4,
                verbose=False,
                logger=None
            )
            logger.info(f"✅ PROCESSO CONCLUÍDO: {self.processed_path}")
            return self.processed_path
        except Exception as e:
            logger.error(f"❌ Erro na renderização: {e}")
            raise

# --- EXECUÇÃO DA PIPELINE ---
if __name__ == "__main__":
    busca = "S1mple clutch"
    
    pipeline = CS2Pipeline(busca)
    
    try:
        video_bruto = pipeline.agent_researcher()
        video_limpo = pipeline.agent_cleaner(video_bruto)
        video_auditado = pipeline.agent_auditor(video_limpo)
        pipeline.agent_producer(video_auditado)
        
    except Exception as e:
        logger.error(f"❌ Falha na Pipeline: {e}")
