# -*- coding: utf-8 -*-
"""
decisor_aprendizado.py — Cérebro Autônomo de Aprendizado (Trava 15d + 70/20/10 + Quarentena)

Responsabilidades:
1. Trava de segurança de 15 dias a partir da virada de nicho (DATA_INICIO_NICHO = 2026-12-26).
   Durante os primeiros 15 dias, opera em modo COLETA_PURA (sem viés prematuro).
2. Calcula Score Objetivo específico por função do formato (descoberta, captura, vínculo, story).
3. Ranqueia cada peça do genoma (tema, gancho, musica_real, query_video, animacao, efeito)
   usando apenas posts maturados (>= 48h) da janela móvel de 15 dias.
4. Aplica Quarentena Automática (30 dias) em itens com >= 5 usos seguidos abaixo da média.
5. Decide cada nova postagem pela regra 70% Exploit / 20% Experimento A/B / 10% Explore.
"""

import json
import os
import random
from datetime import datetime, timezone
from loguru import logger

DATA_INICIO_NICHO = "2026-12-26 00:00:00"
DIAS_TRAVA = 15
JANELA_DIAS = 15
HORAS_MATURACAO = 48
MIN_POSTS_MATURADOS = 25
MIN_USOS_QUARENTENA = 5

RECOMENDACOES_FILE = "core/analytics/dados/recomendacoes.json"
METRICAS_FILE = "core/analytics/dados/metricas_consolidadas.json"


def _parse_data(data_str):
    if not data_str:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(str(data_str)[:19], fmt)
        except Exception:
            continue
    return None


def verificar_trava_15_dias(agora=None):
    """
    Retorna status da trava de 15 dias.
    Só destrava quando decorridos >= 15 dias da DATA_INICIO_NICHO.
    """
    agora = agora or datetime.now(timezone.utc).replace(tzinfo=None)
    inicio = _parse_data(DATA_INICIO_NICHO)
    dias_passados = max(0, (agora - inicio).days) if inicio else 0
    travado = dias_passados < DIAS_TRAVA
    return {
        "travado": travado,
        "dias_passados": dias_passados,
        "dias_restantes": max(0, DIAS_TRAVA - dias_passados),
        "data_inicio_nicho": DATA_INICIO_NICHO,
        "modo_padrao": "COLETA_PURA" if travado else "ATIVO_70_20_10",
    }


def calcular_score_objetivo(metricas, info_post):
    """
    Calcula o score ponderado pela função real do formato no funil:
      - reels (06h): alcance + retenção + visitas ao perfil
      - reels_leads (11h): comentários (SABEDORIA) + compartilhamentos + visitas
      - reels_conquistador (22h): compartilhamentos + salvamentos
      - story_manha / story_tarde: interações + alcance
    """
    tipo = str((info_post or {}).get("tipo", "reels")).lower()
    views = max(1, metricas.get("views", metricas.get("plays", metricas.get("reach", 0))) or 0)
    likes = metricas.get("likes", 0) or 0
    comments = metricas.get("comments", 0) or 0
    saves = metricas.get("saved", 0) or 0
    shares = metricas.get("shares", 0) or 0
    follows = metricas.get("follows", 0) or 0
    prof_visits = metricas.get("profile_visits", 0) or 0
    avg_watch = metricas.get("ig_reels_avg_watch_time", 0) or 0
    duracao = (info_post or {}).get("duracao_video", 0) or 0

    tx_visita = prof_visits / views
    tx_comment = comments / views
    tx_share = shares / views
    tx_save = saves / views
    tx_like = likes / views
    tx_follow = (follows / prof_visits) if prof_visits > 0 else 0.0
    tx_retencao = min(1.0, (avg_watch / 1000.0 / duracao)) if (avg_watch > 0 and duracao > 0) else 0.0

    if tipo == "reels_leads":
        score = (0.40 * tx_comment) + (0.25 * tx_visita) + (0.20 * tx_share) + (0.15 * tx_retencao)
    elif tipo == "reels_conquistador":
        score = (0.40 * tx_share) + (0.35 * tx_save) + (0.15 * tx_retencao) + (0.10 * tx_like)
    elif tipo in ("story_manha", "story_tarde", "story", "pexels_story", "pexels_story_noite"):
        score = (0.45 * tx_comment) + (0.30 * tx_share) + (0.25 * tx_like)
    else:
        # reels (descoberta)
        score = (0.30 * tx_visita) + (0.25 * tx_retencao) + (0.20 * tx_follow) + (0.15 * tx_share) + (0.10 * tx_save)

    return round(score, 5)


def filtrar_posts_maturados(dados_metricas, dias_janela=JANELA_DIAS, min_horas=HORAS_MATURACAO):
    """
    Filtra apenas posts:
      - Publicados >= DATA_INICIO_NICHO
      - Dentro da janela dos últimos `dias_janela` dias
      - Com pelo menos `min_horas` horas no ar (para estabilizar métricas)
    """
    posts = (dados_metricas or {}).get("posts", {})
    inicio_nicho = _parse_data(DATA_INICIO_NICHO)
    agora = datetime.now(timezone.utc).replace(tzinfo=None)
    filtrados = []

    for post_id, dados in posts.items():
        info = dados.get("info_post", {})
        mets = dados.get("metricas", {})
        dt = _parse_data(info.get("data"))
        if not dt:
            continue
        if inicio_nicho and dt < inicio_nicho:
            continue
        idade_horas = (agora - dt).total_seconds() / 3600.0
        if idade_horas < min_horas:
            continue
        if (agora - dt).days > dias_janela:
            continue

        score = calcular_score_objetivo(mets, info)
        filtrados.append({
            "post_id": post_id,
            "data": dt,
            "info": info,
            "metricas": mets,
            "score_objetivo": score,
        })

    return filtrados


def _ranquear_dimensao(posts_maturados, campo, media_global):
    """Agrupa posts por uma chave do genoma e detecta quarentena (>=5 usos seguidos abaixo da média)."""
    grupos = {}
    for p in sorted(posts_maturados, key=lambda x: x["data"]):
        val = str(p["info"].get(campo, "") or "").strip()
        if not val or val in ("desconhecido", "Biblioteca Local", "Sem Música"):
            continue
        grupos.setdefault(val, []).append(p["score_objetivo"])

    ranking = {}
    quarentena = []
    for val, scores in grupos.items():
        media = round(sum(scores) / len(scores), 5)
        ranking[val] = {"score": media, "count": len(scores)}
        if len(scores) >= MIN_USOS_QUARENTENA:
            ultimos = scores[-MIN_USOS_QUARENTENA:]
            if all(s < media_global for s in ultimos):
                quarentena.append(val)

    ordenado = dict(sorted(ranking.items(), key=lambda x: x[1]["score"], reverse=True))
    return ordenado, quarentena


def gerar_resumo_aprendizado(dados_metricas):
    """
    Constrói rankings completos de mídia/texto + listas de quarentena
    para salvar dentro de recomendacoes.json.
    """
    trava = verificar_trava_15_dias()
    maturados = filtrar_posts_maturados(dados_metricas)
    media_global = (
        sum(p["score_objetivo"] for p in maturados) / len(maturados)
        if maturados else 0.0
    )

    dimensoes = {
        "temas": "tema",
        "ganchos": "gancho_categoria",
        "musicas": "musica_real",
        "queries_video": "query_video",
        "animacoes": "animacao",
        "efeitos": "efeito",
    }

    rankings = {}
    quarentenas = {}
    for nome_dim, campo in dimensoes.items():
        rank, quar = _ranquear_dimensao(maturados, campo, media_global)
        rankings[nome_dim] = rank
        quarentenas[nome_dim] = quar

    # Destrava apenas se passou 15 dias E já há massa crítica maturada
    destravado = (not trava["travado"]) and (len(maturados) >= MIN_POSTS_MATURADOS)
    trava["destravado_efetivo"] = destravado
    trava["posts_maturados_janela"] = len(maturados)
    trava["media_global_objetivo"] = round(media_global, 5)

    return {
        "trava_15d": trava,
        "rankings_genoma": rankings,
        "quarentena": quarentenas,
    }


def _carregar_estado_aprendizado():
    if os.path.exists(RECOMENDACOES_FILE):
        try:
            with open(RECOMENDACOES_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data.get("aprendizado_autonomo", {})
        except Exception:
            pass
    return {}


def escolher_por_bandit(dimensao, candidatos, default_fallback=None):
    """
    Seleciona um candidato usando a regra 70/20/10 quando destravado.
    Durante a trava de 15 dias (COLETA_PURA), retorna (None, 'COLETA_PURA')
    para preservar o rodízio equilibrado inicial.
    """
    if not candidatos:
        return default_fallback, "COLETA_PURA"

    ap = _carregar_estado_aprendizado()
    trava = ap.get("trava_15d") or verificar_trava_15_dias()
    if not trava.get("destravado_efetivo"):
        return None, "COLETA_PURA"

    rankings = ap.get("rankings_genoma", {}).get(dimensao, {})
    quarentena = set(ap.get("quarentena", {}).get(dimensao, []))

    elegiveis = [c for c in candidatos if c not in quarentena] or list(candidatos)

    r = random.random()
    if r < 0.70 and rankings:
        # 70% EXPLOIT: escolhe entre os top 3 elegíveis com maior score
        com_score = [(c, rankings[c]["score"]) for c in elegiveis if c in rankings]
        if com_score:
            com_score.sort(key=lambda x: x[1], reverse=True)
            top = [c for c, _ in com_score[:3]]
            return random.choice(top), "EXPLOIT_70"

    if r < 0.90:
        # 20% EXPERIMENTO: prioriza candidatos com menos amostras (<5) para testar A/B
        poucos_dados = [c for c in elegiveis if rankings.get(c, {}).get("count", 0) < 5]
        if poucos_dados:
            return random.choice(poucos_dados), "EXPERIMENTO_20"

    # 10% EXPLORE: descoberta livre entre elegíveis
    return random.choice(elegiveis), "EXPLORE_10"
