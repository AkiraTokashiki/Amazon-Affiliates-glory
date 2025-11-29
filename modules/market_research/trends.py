import logging
import time
import random
import pandas as pd
from pytrends.request import TrendReq

# Configuración del Logger específico para este módulo
logger = logging.getLogger(__name__)

class TrendAnalyzer:
    def __init__(self, geo='ES', timeframe='today 1-m', hl='es-ES'):
        """
        Inicializa el analizador de tendencias.
        """
        self.geo = geo
        self.timeframe = timeframe
        self.hl = hl
        # Inicializamos Pytrends
        self.pytrends = TrendReq(hl=self.hl, tz=60, timeout=(10, 25), retries=2, backoff_factor=0.1)
        logger.info(f"TrendAnalyzer inicializado [{geo} | {timeframe}]")

    def _calcular_cambio(self, serie):
        """
        Calcula el porcentaje de cambio.
        """
        if len(serie) < 5:
            return 0.0
            
        inicio_avg = serie.head(3).mean()
        final_avg = serie.tail(3).mean()
        
        if inicio_avg == 0:
            return 100.0 if final_avg > 0 else 0.0
            
        cambio = ((final_avg - inicio_avg) / inicio_avg) * 100
        return round(cambio, 2)

    def filtrar_tendencias_positivas(self, keywords):
        """
        Filtra y devuelve solo keywords con tendencia alza.
        """
        resultados_positivos = []
        chunk_size = 5
        chunks = [keywords[i:i + chunk_size] for i in range(0, len(keywords), chunk_size)]

        logger.info(f"Procesando {len(keywords)} keywords en {len(chunks)} lotes...")

        for batch in chunks:
            try:
                time.sleep(random.uniform(1.5, 3.0))
                
                self.pytrends.build_payload(batch, cat=0, timeframe=self.timeframe, geo=self.geo)
                data = self.pytrends.interest_over_time()

                if data.empty:
                    logger.warning(f"Batch {batch} devolvio datos vacios.")
                    continue

                for kw in batch:
                    if kw in data.columns:
                        cambio_pct = self._calcular_cambio(data[kw])
                        
                        if cambio_pct > 0:
                            data_point = {
                                "keyword": kw,
                                "trend_direction": "UP",
                                "growth_percent": cambio_pct,
                                "avg_interest": int(data[kw].mean())
                            }
                            resultados_positivos.append(data_point)
                            logger.info(f"[DETECTADO] {kw} (+{cambio_pct}%)")
                        else:
                            logger.info(f"[DESCARTADO] {kw} ({cambio_pct}%)")

            except Exception as e:
                # Quitamos emojis para evitar error de encoding en Windows
                logger.error(f"[ERROR] Consultando batch {batch}: {e}")
        
        resultados_positivos.sort(key=lambda x: x['growth_percent'], reverse=True)
        return resultados_positivos