import json
import random
import time
import os
from google import genai
from datetime import datetime, timezone

from core.config.settings import GEMINI_KEYS, GROQ_KEYS, OPENROUTER_KEY
from core.ai.prompts import FONTES_SABEDORIA, montar_instrucoes_copy
from core.ai.styles import sortear_estilo, eh_gancho_completar
from core.ai.olhos_da_rede import gerar_contexto_mundo_real
from core.config.state import carregar_estado, salvar_estado
from core.analytics.leitor_pdf import ler_resumo_ultimo_pdf
from loguru import logger


def buscar_historico_por_tema(tema, tipo_post=None, limite=8):
    """
    Busca os últimos posts do mesmo TEMA no historico_posts do Firebase.
    Filtra e ordena NO PYTHON para evitar dependência de índices compostos
    do Firebase que geram erros 400 silenciosos e deixam a IA rodar cega.
    """
    try:
        from core.analytics.db import get_db
        db = get_db()
        if not db:
            return ""

        # Busca apenas pelo tema (índice simples — nunca gera erro 400)
        docs = db.collection("historico_posts") \
                 .where("tema", "==", tema) \
                 .limit(40).stream()
        todos = [doc.to_dict() for doc in docs]

        # Filtra por tipo no Python, sem depender do Firebase
        if tipo_post:
            todos = [p for p in todos if p.get("tipo") == tipo_post]

        # Ordena do mais recente ao mais antigo no Python
        todos.sort(key=lambda x: x.get("data", ""), reverse=True)
        posts_anteriores = todos[:limite]

        if not posts_anteriores:
            return ""

        msg = "\n        PROIBIDO REPETIR (HISTÓRICO DO TEMA):\n"
        msg += f"        O tema de hoje é '{tema}'. Veja abaixo o que já foi publicado nesse tema recentemente.\n"
        msg += "        Você DEVE criar algo completamente diferente — novas frases, novas metáforas, novos ângulos:\n"
        for i, p in enumerate(posts_anteriores):
            frase = p.get("frase_visual") or ""
            # frase_visual pode ser lista (slides) ou string
            if isinstance(frase, list):
                frase = " | ".join(str(s) for s in frase[:3])
            legenda_trecho = (p.get("legenda") or "")[:120]
            data = p.get("data", "")[:10]
            tipo_reg = p.get("tipo", "")
            if frase or legenda_trecho:
                msg += f"        * Post {i+1} ({data}) [{tipo_reg}]: Frase='{str(frase)[:150]}' | Legenda='{legenda_trecho}...'\n"
        msg += "        Qualquer semelhança com os textos acima é inaceitável. Seja 100% original.\n"
        return msg

    except Exception as e:
        logger.warning(f"Erro ao buscar histórico por tema '{tema}': {e}")
        return ""

def buscar_historico_reels_leads(limite=6):
    """
    Busca os últimos reels_leads gerados em 'historico_reels_leads' no Firebase.
    Ordena NO PYTHON para evitar o erro 400 de índice composto do Firebase.
    Retorna string de contexto para a IA não repetir os mesmos ganchos e frases.
    """
    try:
        from core.analytics.db import get_db
        db = get_db()
        if not db:
            return ""
        # Busca sem order_by para não precisar de índice composto no Firebase
        docs = db.collection("historico_reels_leads").limit(30).stream()
        posts = [doc.to_dict() for doc in docs]
        # Ordena do mais recente ao mais antigo no Python
        posts.sort(key=lambda x: x.get("data", ""), reverse=True)
        posts = posts[:limite]
        if not posts:
            return ""
        msg = "\n        PROIBIDO REPETIR (HISTÓRICO DOS ÚLTIMOS REELS DE LEADS):\n"
        msg += "        Estes são os roteiros de captação já publicados. Crie algo 100% diferente em gancho, ângulo e frases de encerramento/CTA:\n"
        for i, p in enumerate(posts):
            titulo = p.get("titulo_pdf", "")
            gancho = (p.get("gancho_fase1") or "")[:120]
            cta_fechamento = (p.get("cta_final") or "")[:120]
            data = p.get("data", "")[:10]
            msg += f"        * Reels {i+1} ({data}): PDF='{titulo}' | Gancho='{gancho}' | Convite Final Usado='{cta_fechamento}'\n"
        msg += "        Qualquer semelhança com os ganchos ou frases finais acima é inaceitável. Seja 100% original em todo o roteiro.\n"
        return msg
    except Exception as e:
        logger.warning(f"Erro ao buscar histórico de reels_leads: {e}")
        return ""


def _garantir_prefixo_gancho(texto_ia, prefixo):
    """Garante que o gancho aberto comece exatamente com o prefixo sorteado, preservando o complemento da IA."""
    texto_limpo = (texto_ia or "").strip().strip('"').strip("'")
    prefixo_limpo = prefixo.strip()
    if not texto_limpo:
        return f"{prefixo_limpo}..."
    if texto_limpo.lower().startswith(prefixo_limpo.lower()):
        # Preserva a capitalização original do prefixo + o complemento da IA
        resto = texto_limpo[len(prefixo_limpo):].lstrip()
        return f"{prefixo_limpo} {resto}".strip() if resto else prefixo_limpo
    # Se a IA não começou com o prefixo, prefixa mantendo a continuação em minúscula
    primeira_letra = texto_limpo[0].lower() + texto_limpo[1:] if len(texto_limpo) > 1 else texto_limpo.lower()
    return f"{prefixo_limpo} {primeira_letra}"


def _distribuir_texto_exato(texto, num_partes):
    """Distribui o texto exato do usuário em num_partes sem alterar nenhuma palavra."""
    linhas = [l.strip() for l in texto.splitlines() if l.strip()]
    if len(linhas) >= num_partes:
        grupos = [[] for _ in range(num_partes)]
        for i, linha in enumerate(linhas):
            idx = min(num_partes - 1, (i * num_partes) // len(linhas))
            grupos[idx].append(linha)
        return [" ".join(g) for g in grupos]

    palavras = texto.split()
    if not palavras:
        return [""] * num_partes
    if len(palavras) <= num_partes:
        return [palavras[i] if i < len(palavras) else "" for i in range(num_partes)]

    base, resto = divmod(len(palavras), num_partes)
    partes = []
    pos = 0
    for i in range(num_partes):
        tam = base + (1 if i < resto else 0)
        partes.append(" ".join(palavras[pos:pos + tam]))
        pos += tam
    return partes


def _aplicar_texto_exato(dados, tipo, texto_exato):
    """Garante deterministicamente que nenhuma palavra do texto exato do usuário foi alterada."""
    if not texto_exato:
        return dados

    palavras_esperadas = texto_exato.split()
    linhas = [l.strip() for l in texto_exato.splitlines() if l.strip()]

    if tipo == "story":
        dados["frase"] = texto_exato
    elif tipo == "story_manha":
        frase_atual = dados.get("frase")
        if isinstance(frase_atual, list):
            if " ".join(str(x) for x in frase_atual).split() != palavras_esperadas:
                dados["frase"] = linhas if len(linhas) >= 2 else _distribuir_texto_exato(texto_exato, max(1, len(frase_atual)))
        else:
            dados["frase"] = texto_exato
    elif tipo in ["reels", "reels_noite"]:
        dados["is_cena_unica"] = True
        g = str(dados.get("gancho", "")).strip()
        p = str(dados.get("problema", "")).strip()
        s = str(dados.get("solucao", "")).strip()
        if " ".join([g, p, s]).split() != palavras_esperadas:
            g, p, s = _distribuir_texto_exato(texto_exato, 3)
        dados["gancho"] = g
        dados["problema"] = p
        dados["solucao"] = s
        dados["slides"] = [g, p, s]
    elif tipo in ["pexels_story", "pexels_story_noite"]:
        slides_atual = [str(x).strip() for x in (dados.get("slides") or [])]
        if len(slides_atual) != 3 or " ".join(slides_atual).split() != palavras_esperadas:
            dados["slides"] = _distribuir_texto_exato(texto_exato, 3)
    elif tipo == "carousel":
        titulo_atual = str(dados.get("titulo", "")).strip()
        slides_atual = [str(x).strip() for x in (dados.get("slides") or [])]
        combinado = ([titulo_atual] if titulo_atual else []) + slides_atual
        if " ".join(combinado).split() != palavras_esperadas and " ".join(slides_atual).split() != palavras_esperadas:
            if len(linhas) >= 2:
                dados["titulo"] = linhas[0]
                dados["slides"] = linhas[1:]
            else:
                dados["titulo"] = texto_exato
                dados["slides"] = [texto_exato]
    else:
        slides_atual = [str(x).strip() for x in (dados.get("slides") or [])]
        if " ".join(slides_atual).split() != palavras_esperadas:
            dados["slides"] = linhas if len(linhas) >= 2 else _distribuir_texto_exato(texto_exato, 3)

    logger.info("✍️ [MODO TEXTO EXATO] Texto do usuário preservado integralmente no conteúdo.")
    return dados


def _pos_processar_dados(dados, tipo, tema_escolhido, detalhes_tema, gancho_categoria="", tipo_cta="", duracao_video=0, subtema="", tom_emocional="", gancho_literal="", gancho_prefixo="", texto_exato=""):
    """
    Funcao auxiliar para centralizar o pos-processamento dos dados gerados (IA ou Contingencia).
    Injeta as hashtags correspondentes na legenda e os metadados de analytics no dicionario.
    """
    # (Hashtags foram removidas da legenda a pedido do usuário)
    # Metadados internos para o sistema de analytics (prefixo _ indica uso interno)
    dados["_gancho_categoria"] = gancho_categoria
    dados["_tipo_cta"]         = tipo_cta
    dados["_duracao_video"]    = duracao_video
    dados["_subtema"]          = subtema
    dados["_tom_emocional"]    = tom_emocional
    # ── Trava literal de gancho (ou prefixo obrigatório para ganchos abertos) e injeção de estrutura ──
    if texto_exato:
        return _aplicar_texto_exato(dados, tipo, texto_exato)

    if tipo in ["reels", "reels_noite"]:
        # Estrutura de Cena Única: 3 blocos hierárquicos (topo, centro, base)
        dados["is_cena_unica"] = True
        g = dados.get("gancho", "")
        p = dados.get("problema", "")
        s = dados.get("solucao", "")
        if not g and "slides" in dados and len(dados["slides"]) > 0:
            g = dados["slides"][0]
        if not p and "slides" in dados and len(dados["slides"]) > 1:
            p = dados["slides"][1]
        if not s and "slides" in dados and len(dados["slides"]) > 2:
            s = dados["slides"][2]
        if gancho_literal:
            g = gancho_literal
        elif gancho_prefixo:
            g = _garantir_prefixo_gancho(g, gancho_prefixo)
        dados["gancho"] = g
        dados["problema"] = p
        dados["solucao"] = s
        dados["slides"] = [g, p, s]
    else:
        if gancho_literal or gancho_prefixo:
            if tipo == "carousel":
                dados["titulo"] = gancho_literal if gancho_literal else _garantir_prefixo_gancho(dados.get("titulo", ""), gancho_prefixo)
            elif tipo in ["reels_conquistador", "pexels_story", "pexels_story_noite"]:
                slides_tmp = list(dados.get("slides") or [])
                if slides_tmp:
                    slides_tmp[0] = gancho_literal if gancho_literal else _garantir_prefixo_gancho(slides_tmp[0], gancho_prefixo)
                else:
                    slides_tmp = [gancho_literal if gancho_literal else f"{gancho_prefixo}..."]
                dados["slides"] = slides_tmp

        if "slides" in dados and isinstance(dados["slides"], list):
            slides_val = list(dados["slides"])
            if tipo in ["pexels_story", "pexels_story_noite"]:
                while len(slides_val) < 3:
                    slides_val.append("Faça no escuro o que vai te destacar no claro.")
                if len(slides_val) > 3:
                    slides_val = slides_val[:3]
                dados["slides"] = slides_val

    # ── Truncador de segurança para imagens estáticas ──
    # A IA às vezes gera frases muito longas ignorando o limite pedido no prompt.
    # Para posts de imagem única (story), limitamos a 20 palavras
    # para garantir que o texto caiba no layout sem sobrepor o emblema ou a marca d'água.
    if tipo == "story" and "frase" in dados:
        frase_val = dados["frase"]
        if isinstance(frase_val, str):
            # Remove quebras de linha que a IA pode gerar
            frase_limpa = frase_val.replace("\n", " ").replace("\r", " ").strip()
            palavras = frase_limpa.split()
            if len(palavras) > 20:
                logger.warning(f"⚠️ [IA] Frase do {tipo} com {len(palavras)} palavras. AVISO: Ultrapassou o limite recomendado de 20.")
            dados["frase"] = frase_limpa

    # ── Truncador + normalizador para slides do story_tarde ──
    # O story_tarde usa o campo 'slides' (lista), não 'frase'.
    # Limita cada slide a 18 palavras e converte '\\n' literal (escape do JSON)
    # para '\n' real (quebra de linha Python), garantindo que o CTA seja
    # dividido em dois blocos visuais (topo e baixo) e que 'SABEDORIA' fique dourada.
    if tipo == "story_tarde" and "slides" in dados:
        slides_val = dados["slides"]
        if isinstance(slides_val, list):
            slides_normalizados = []
            ultimo_idx = len(slides_val) - 1
            penultimo_idx = ultimo_idx - 1
            for idx, s in enumerate(slides_val):
                # Converte \\n literal → \n real (vem assim do JSON do Gemini)
                s_norm = str(s).replace("\\n", "\n").strip()
                # NUNCA trunca o último slide (CTA) nem o penúltimo (Título PDF)
                if idx >= penultimo_idx:
                    slides_normalizados.append(s_norm)
                    continue
                palavras = s_norm.replace("\n", " ").split()
                if len(palavras) > 10:
                    logger.warning(f"⚠️ [IA] Slide do story_tarde com {len(palavras)} palavras. AVISO: Ultrapassou o limite de 10 palavras.")
                slides_normalizados.append(s_norm)
            dados["slides"] = slides_normalizados

    # ── Truncador + normalizador para slides do reels_leads ──
    # Limita cada slide de corpo (não o CTA nem o Título PDF) a 15 palavras máximas.
    if tipo == "reels_leads" and "slides" in dados:
        slides_val = dados["slides"]
        if isinstance(slides_val, list):
            slides_normalizados = []
            ultimo_idx = len(slides_val) - 1
            penultimo_idx = ultimo_idx - 1
            for idx, s in enumerate(slides_val):
                s_norm = str(s).replace("\\n", "\n").strip()
                # NUNCA trunca o último slide (CTA) nem o penúltimo (Título PDF)
                if idx >= penultimo_idx:
                    slides_normalizados.append(s_norm)
                    continue
                palavras = s_norm.replace("\n", " ").split()
                if len(palavras) > 10:
                    logger.warning(f"⚠️ [IA] Slide do reels_leads com {len(palavras)} palavras. AVISO: Ultrapassou o limite de 10 palavras.")
                slides_normalizados.append(s_norm)
            dados["slides"] = slides_normalizados

    # ── Proteção: garante aspas simples na keyword do CTA (reels_leads / story_tarde) ──
    # Se a IA não colocar aspas simples ao redor da keyword no slide de CTA, o motor visual
    # (pexels_story.py) não consegue detectar via regex e a cor dourada/esmeralda não é aplicada.
    # Esta proteção injeta as aspas automaticamente no último slide quando necessário.
    if tipo in ["reels_leads", "story_tarde"] and "slides" in dados and dados.get("cta_keyword"):
        import re as _re_kw
        kw = str(dados["cta_keyword"]).strip().upper()
        slides_val = dados.get("slides", [])
        if isinstance(slides_val, list) and slides_val:
            ultimo = str(slides_val[-1])
            # Verifica se a keyword existe no texto mas NÃO está entre aspas simples ou duplas
            tem_kw    = _re_kw.search(r'(?i)\b' + _re_kw.escape(kw) + r'\b', ultimo)
            tem_aspas = _re_kw.search(r"['\u2018\u2019\"]" + _re_kw.escape(kw) + r"['\u2018\u2019\"]", ultimo.upper())
            if tem_kw and not tem_aspas:
                ultimo_corrigido = _re_kw.sub(
                    r'(?i)\b' + _re_kw.escape(kw) + r'\b',
                    f"'{kw}'",
                    ultimo
                )
                slides_val[-1] = ultimo_corrigido
                dados["slides"] = slides_val
                logger.info(f"🔧 [_pos_processar] Aspas simples injetadas na keyword '{kw}' do slide CTA.")

    return dados

def gerar_conteudo_gemini(tipo, custom_tema=None, custom_mensagem=None, modo_texto="ia"):
    is_texto_exato = (modo_texto == "exato") and bool(custom_mensagem and custom_mensagem.strip())
    texto_exato_ativo = custom_mensagem.strip() if is_texto_exato else ""
    # Calcula número de slides para stories de forma alternada a cada dia (2 em um dia, 3 no outro)
    dia_ano = datetime.now(timezone.utc).timetuple().tm_yday
    num_slides_story = 2 if dia_ano % 2 == 0 else 3

    if tipo == "test":
        logger.info("Gerando conteudo de teste estatico...")
        prompt_visual = "A serene sunset reflecting on a calm lake, warm golden hour, realistic photograph"
        logger.info(f"Cena cinematografica (test): {prompt_visual}")
        return {
            "frase": "Seja forte e corajoso. Nao se apavore nem desanime, pois o Senhor, o seu Deus, estara com voce por onde voce andar.",
            "legenda": "Ambiente de automacao inicializado com sucesso no GitHub Actions!\n\nEste e um teste integrado disparado pelo bot para validar as permissoes e notificacoes do sistema.\n\n#bot #instagram #automacao #dev",
            "prompt_imagem": prompt_visual
        }, "espiritualidade", "teste"
        
    logger.info(f"🤖 Solicitando texto ao Gemini para post do tipo: {tipo.upper()}...")
    if not GEMINI_KEYS and not GROQ_KEYS and not OPENROUTER_KEY:
        raise ValueError("Nenhuma chave de API (Gemini, Groq ou OpenRouter) está configurada! Por favor, adicione-as ao arquivo .env ou Secrets.")
        
    # --- INTEGRAÇÃO COM ANALYTICS CRUZADO (ROLETA VICIADA) E CONQUISTADOR ---
    estado = carregar_estado()
    tema_escolhido = custom_tema
    contexto_analytics = ""
    evitar_repeticao_msg = ""
    
    agora = datetime.now(timezone.utc)
    dia_hoje_str = agora.strftime("%Y-%m-%d")

    is_conquistador = (tipo == "reels_conquistador")
    
    if is_conquistador and not custom_tema:
        # Loop Cego: Ignora o Analytics e roda pelos 8 temas em sequência
        temas_lista = [f["nome"] for f in FONTES_SABEDORIA]
        idx = estado.get("index_conquistador", 0)
        if idx >= len(temas_lista): idx = 0
            
        tema_escolhido = temas_lista[idx]
        
        # Avança pro próximo dia
        estado["index_conquistador"] = (idx + 1) % len(temas_lista)
        salvar_estado(estado)
        logger.info(f"🎯 [CONQUISTADOR] Tema forçado pelo ciclo: {tema_escolhido}")

        # Busca histórico DESTE TEMA para evitar repetição de mensagens no Conquistador
        evitar_repeticao_msg = buscar_historico_por_tema(tema_escolhido, tipo_post="reels_conquistador", limite=6)
    elif not custom_tema:
        # Se for o primeiro post do dia, rotaciona o tema sequencialmente
        if estado.get("data_tema_do_dia") == dia_hoje_str and estado.get("tema_do_dia"):
            tema_escolhido = estado["tema_do_dia"]
            logger.info(f"🎲 Tema do dia continuado: {tema_escolhido}")
        else:
            temas_lista = [f["nome"] for f in FONTES_SABEDORIA]
            tema_bandit = None
            modo_decisao = "COLETA_PURA"
            try:
                from core.analytics.decisor_aprendizado import escolher_por_bandit
                tema_bandit, modo_decisao = escolher_por_bandit("temas", temas_lista)
            except Exception as e_bt:
                logger.debug(f"Aviso Bandit tema: {e_bt}")

            if tema_bandit and tema_bandit in temas_lista:
                tema_escolhido = tema_bandit
                logger.info(f"🧠 [Bandit {modo_decisao}] Tema escolhido por desempenho: {tema_escolhido}")
            else:
                idx = estado.get("index_tema_diario", 0)
                if idx >= len(temas_lista): idx = 0
                tema_escolhido = temas_lista[idx]
                estado["index_tema_diario"] = (idx + 1) % len(temas_lista)
                logger.info(f"🎲 Novo tema sequencial diário ativado ({modo_decisao}): {tema_escolhido}")

            estado["tema_do_dia"] = tema_escolhido
            estado["data_tema_do_dia"] = dia_hoje_str
            salvar_estado(estado)
            try:
                from core.utils.contexto import registrar_contexto
                registrar_contexto("modo_decisao", modo_decisao)
            except Exception:
                pass

    if not custom_tema:
        # Busca histórico deste TEMA em TODOS os formatos (anti-repetição unificada)
        # Isso evita que uma ideia publicada em vídeo apareça como carrossel no mesmo dia
        evitar_repeticao_msg = buscar_historico_por_tema(tema_escolhido, tipo_post=None, limite=10)
        if evitar_repeticao_msg:
            logger.info(f"📚 Histórico unificado do tema '{tema_escolhido}' carregado (todos os formatos).")

        # NOVO FLUXO: Lê diretamente o contexto mestre gerado pela IA Estrategista
        recomendacoes_file = "core/analytics/dados/recomendacoes.json"
        
        try:
            if os.path.exists(recomendacoes_file):
                with open(recomendacoes_file, "r", encoding="utf-8") as f:
                    rec_cruzada = json.load(f)
                
                # Monta um super contexto com toda a inteligência gerada pela IA estrategista
                contexto_analytics += "=== DIRETRIZES ESTRATÉGICAS DA SEMANA (IA) ===\n"
                
                if rec_cruzada.get("vibe_da_semana"):
                    contexto_analytics += f"VIBE DA SEMANA: {rec_cruzada['vibe_da_semana']}\n\n"
                
                if rec_cruzada.get("padroes_campeoes"):
                    contexto_analytics += f"PADRÕES QUE BOMBARAM (Replique isso): {rec_cruzada['padroes_campeoes']}\n\n"
                
                if rec_cruzada.get("ganchos_exclusivos"):
                    ganchos_str = "\n  - ".join(rec_cruzada["ganchos_exclusivos"])
                    contexto_analytics += f"GANCHOS INÉDITOS SUGERIDOS:\n  - {ganchos_str}\n\n"
                
                if rec_cruzada.get("ideias_de_narrativa"):
                    narrativas_str = "\n  - ".join(rec_cruzada["ideias_de_narrativa"])
                    contexto_analytics += f"IDEIAS DE NARRATIVA PARA EXPLORAR:\n  - {narrativas_str}\n\n"
                
                if rec_cruzada.get("aviso_estrategico"):
                    contexto_analytics += f"AVISO URGENTE DA IA ESTRATEGISTA: {rec_cruzada['aviso_estrategico']}\n\n"

                if rec_cruzada.get("regras_evitar"):
                    evitar_str = "\n  - ".join(rec_cruzada["regras_evitar"])
                    contexto_analytics += f"ERROS A EVITAR (baseado nos piores posts):\n  - {evitar_str}\n\n"
                
                # Também adiciona o resumo clássico (fallback matemático / resumo final)
                contexto_analytics += f"RESUMO DO CONTEXTO: {rec_cruzada.get('contexto_para_gemini', '')}\n\n"
                
                logger.info("✅ Super Contexto estratégico (IA) injetado no prompt.")
                
                try:
                    from core.utils.contexto import registrar_contexto
                    registrar_contexto("analytics_ativo", True)
                    registrar_contexto("analytics_vibe", rec_cruzada.get("vibe_da_semana", ""))
                    registrar_contexto("analytics_padroes", rec_cruzada.get("padroes_campeoes", ""))
                except Exception as ctx_err:
                    logger.debug(f"Erro ao registrar contexto analytics: {ctx_err}")
        except Exception as e:
            logger.warning(f"Erro ao ler contexto estratégico (recomendacoes.json): {e}")

    # Sorteia sentimento a cada postagem — sem travar por data
    # Assim cada publicação do dia carrega uma cor emocional diferente
    sentimento_escolhido = None
    if not is_conquistador:
        from core.ai.styles import SENTIMENTOS_CONFIG
        hist_sentimentos = estado.get("historico_sentimentos", [])
        # Filtra sentimentos ainda não usados recentemente
        opcoes_sentimentos = [s for s in SENTIMENTOS_CONFIG.keys() if s not in hist_sentimentos]
        if not opcoes_sentimentos:  # Todos já foram usados: reseta e recomeça
            hist_sentimentos = []
            opcoes_sentimentos = list(SENTIMENTOS_CONFIG.keys())
        sentimento_escolhido = random.choice(opcoes_sentimentos)
        hist_sentimentos.append(sentimento_escolhido)
        estado["historico_sentimentos"] = hist_sentimentos[-10:]  # Guarda os últimos 10
        estado["sentimento_do_dia"] = sentimento_escolhido  # Mantém compatível com rest of code
        salvar_estado(estado)
        logger.info(f"🧠 Sentimento da postagem: {sentimento_escolhido.upper()} (varia a cada post)")
        
    detalhes_tema = next((f for f in FONTES_SABEDORIA if f["nome"] == tema_escolhido), {"nome": tema_escolhido, "essencia": ""})
    logger.info(f"✨ Tema que guiará o bot hoje: {detalhes_tema['nome']}")
    
    # ---------------- CICLO SEQUENCIAL DE GANCHOS E CTAs ----------------
    hist_angulos = estado.get("historico_angulos", [])
    hist_estilos = estado.get("historico_estilos", [])

    # Índices sequenciais: avançam 1 por postagem
    indice_gancho             = estado.get("indice_gancho", 0)
    indice_gancho_conquistador = estado.get("indice_gancho_conquistador", 0)
    indice_cta                = estado.get("indice_cta", 0)
    indice_arquitetura        = estado.get("indice_arquitetura", 0)

    # Seleciona o índice correto de gancho conforme o modo da postagem
    idx_atual = indice_gancho_conquistador if is_conquistador else indice_gancho

    # Monta instrucoes de copy (gancho sequencial + cta sequencial + arquitetura narrativa + ângulo anti-repetição)
    instrucoes_copy, sub_angulo, gancho, descricao_categoria, categoria_gancho, novo_indice, categoria_cta, referencia_cta, novo_indice_cta, arquitetura, novo_indice_arquitetura = montar_instrucoes_copy(
        contexto_analytics=contexto_analytics,
        historico_fontes=hist_angulos,
        indice_gancho=idx_atual,
        indice_cta=indice_cta,
        indice_arquitetura=indice_arquitetura,
        is_conquistador=is_conquistador,
        sentimento_escolhido=sentimento_escolhido
    )

    # Injeta o histórico do tema no instrucoes_copy → propagado automaticamente para TODOS os tipos de post
    if evitar_repeticao_msg:
        instrucoes_copy += evitar_repeticao_msg

    if custom_mensagem:
        if is_texto_exato:
            instrucoes_copy += (
                f"\n\n====================\n"
                f"MODO TEXTO EXATO ATIVADO (REGRA ABSOLUTA):\n"
                f"\"{texto_exato_ativo}\"\n"
                f"Você está PROIBIDO de reescrever, resumir, corrigir, substituir palavras ou adicionar ganchos/CTAs ao texto visual. "
                f"Preserve TODAS as palavras do usuário exatamente como escritas.\n"
                f"====================\n"
            )
            logger.info(f"✍️ [Studio de Criação] MODO TEXTO EXATO ativado: {texto_exato_ativo[:60]}...")
        else:
            instrucoes_copy += f"\n\n====================\nMENSAGEM E CONCEITO OBRIGATÓRIO SOLICITADO PELO USUÁRIO NO DASHBOARD:\n\"{custom_mensagem}\"\nVocê DEVE obrigatoriamente construir a postagem com base nesta mensagem/ideia do usuário.\n====================\n"
            logger.info(f"💬 [Studio de Criação] Mensagem do usuário injetada no prompt: {custom_mensagem[:60]}...")

    # Estilo de abordagem sorteado (com anti-repetição)
    estilo_escolhido = sortear_estilo(hist_estilos)
    logger.info(f"🎭 Estilo de abordagem sorteado: {estilo_escolhido.split(':')[0].upper()}")
    logger.info(f"🎣 Mecanismo Psicológico: {categoria_gancho.upper()} | Slide 1: \"{gancho}\"")
    logger.info(f"📐 Arquitetura narrativa: {arquitetura['nome']}")
    
    try:
        from core.utils.contexto import registrar_contexto
        registrar_contexto("sub_angulo", sub_angulo)
        registrar_contexto("gancho_abertura", gancho)
        registrar_contexto("arquitetura_nome", arquitetura.get('nome', ''))
        registrar_contexto("sentimento_post", sentimento_escolhido or "")
        registrar_contexto("estilo_escolhido", estilo_escolhido.split(':')[0].strip() if estilo_escolhido else "")
    except Exception as ctx_err:
        logger.debug(f"Erro ao registrar contexto estratégico: {ctx_err}")

    # Atualiza histórico de ângulos e estilos (mantém os últimos 25)
    hist_angulos.append(sub_angulo)
    hist_estilos.append(estilo_escolhido)

    estado["historico_angulos"] = hist_angulos[-25:]
    estado["historico_estilos"] = hist_estilos[-25:]

    # Define se esta postagem consome e avança o índice de Gancho, CTA e Arquitetura
    tipos_com_cta = ["carousel", "reels", "reels_conquistador", "pexels_story", "reels_noite", "pexels_story_noite"]
    if is_texto_exato:
        is_gancho_completar = False
        gancho_prefixo_ativo = ""
        gancho_literal_ativo = ""
        regra_gancho_prompt = "NÃO use gancho do sistema; preserve integralmente o texto exato fornecido pelo usuário."
    else:
        is_gancho_completar = (tipo in tipos_com_cta) and eh_gancho_completar(gancho)
        gancho_prefixo_ativo = gancho.rstrip(".").strip() if is_gancho_completar else ""
        gancho_literal_ativo = gancho if (tipo in tipos_com_cta and not is_gancho_completar) else ""
        if is_gancho_completar:
            regra_gancho_prompt = f'COMECE EXATAMENTE com "{gancho_prefixo_ativo}" e COMPLETE a frase de forma curta e direta (mais 3 a 6 palavras) ligada ao tema de hoje.'
        else:
            regra_gancho_prompt = f'Use EXATAMENTE a frase "{gancho}" sem alterar nenhuma palavra.'

    if tipo in tipos_com_cta and not is_texto_exato:
        if is_conquistador:
            estado["indice_gancho_conquistador"] = novo_indice
        else:
            estado["indice_gancho"] = novo_indice
        estado["indice_cta"] = novo_indice_cta
        estado["indice_arquitetura"] = novo_indice_arquitetura
        logger.info(f"📣 CTA sequencial #{indice_cta}: [{categoria_cta.upper()}] -> '{referencia_cta}'")

    salvar_estado(estado)
    # --------------------------------------------------------------------

    # Instruções de livros já estão embutidas na Sabedoria Viva.
    instrucoes_livros = ""


    if tipo == "story":
        prompt = f"""
        Você cria Stories de Instagram direcionados estritamente para pessoas que JÁ TE SEGUEM (audiência quente).
        Sua comunicação deve ser uma CONVERSA ÍNTIMA, EXCLUSIVA, PROPOSITAL E DIRECIONAL.
        Estilo obrigatório para este story: {estilo_escolhido}

        CONTEXTO DO DIA (use como bússola de valor — não copie literalmente):
        - Tema do dia: {detalhes_tema['nome']}
        - Ângulo de inspiração: "{sub_angulo}"
        - Tom emocional do dia: {sentimento_escolhido.upper() if sentimento_escolhido else 'REFLEXÃO'}

        DIRETRIZ DE ESCRITA E PERCEPÇÃO DE VALOR:
        - Fale de igual para igual, como um mentor compartilhando uma percepção pessoal profunda do seu dia a dia.
        - O story deve parecer um pensamento que normalmente só surge depois de muita experiência observando pessoas e a própria vida.
        - Escreva como alguém que fala pouco, mas quando fala muda a forma como o leitor enxerga uma situação.
        - Evite frases prontas ou conselhos de autoajuda vazios. O objetivo deixa de ser "motivação" e passa a ser "lucidez".
        - Escreva uma única frase curta e com altíssimo impacto emocional (entre 10 e 15 palavras) que gere uma pequena mudança de perspectiva.
        - NÃO use "..." de forma automática — use no máximo 1 vez por sequência, somente quando criar tensão real.
        - NÃO use ponto de exclamação. Use ponto final ou interrogação.
        - NÃO inclua CTA, convite para seguir ou qualquer chamada para ação.
        
        Responda APENAS em formato JSON válido assim:
        {{
          "frase": "Sua frase de conversa íntima com seu seguidor aqui"
        }}
        """
    elif tipo == "story_manha":
        prompt = f"""
        Você cria uma sequência de Stories matinais práticos e diretos para a audiência do @codigodasabedoria.8.
        NICHO EXCLUSIVO: Relacionamentos humanos (Casais, Família e Amigos) — psicologia prática, comunicação e limites (sem tom religioso).
        Sua missão é entregar UMA REGRA PRÁTICA DE RELACIONAMENTO: zero frase feita, zero poesia abstrata, foco total em atitude aplicável hoje com quem convive com você.
        Estilo obrigatório para esta sequência: {estilo_escolhido}

        CONTEXTO DO DIA (use como bússola prática — não copie literalmente):
        - Tema do dia: {detalhes_tema['nome']}
        - Ângulo prático: "{sub_angulo}"
        - Tom do dia: {sentimento_escolhido.upper() if sentimento_escolhido else 'CLAREZA E AÇÃO'}

        CRIE UMA SEQUÊNCIA DE EXATAMENTE {num_slides_story} FRASES CONECTADAS (ENTRE 10 E 15 PALAVRAS POR FRASE):
        - SLIDE 1 (ARMADILHA DA MANHÃ): Aponte um erro concreto que trava a produtividade logo ao acordar (10 a 15 palavras). Nada de clichê motivacional.
        - SLIDES INTERMEDIÁRIOS (AÇÃO PRÁTICA DE HOJE): Entregue uma regra ou micro-hábito específico que a pessoa aplica em 5 minutos hoje para destravar o dia.
        - SLIDE FINAL (CRITÉRIO DE EXECUÇÃO): Feche com uma instrução direta de comportamento mensurável para hoje.
        - PROIBIDO: Frases genéricas de autoajuda ("seja sua melhor versão", "acredite no processo"), tom poético vago ou listas abstratas.
        - NÃO inclua CTA, convite para seguir ou qualquer chamada para ação.
        - Não use ponto de exclamação.
        - Escolha se quer usar música de fundo ou não no story (true ou false).
        
        Responda APENAS em formato JSON válido assim (o array 'frase' DEVE ter EXATAMENTE {num_slides_story} itens):
        {{
          "frase": [
            "Slide 1 (Armadilha prática da manhã - 10 a 15 palavras)",
            "Slide 2 (Regra prática aplicável hoje - 10 a 15 palavras)",
            "Slide {num_slides_story} (Critério direto de execução - 10 a 15 palavras)"
          ],
          "usar_musica": true
        }}
        """
    elif tipo == "story_tarde":
        resumo_pdf_tarde = ler_resumo_ultimo_pdf() or "Nenhum PDF encontrado. Construa o roteiro com base nos princípios filosóficos e de crescimento pessoal."
        titulo_pdf_tarde = "Material da Semana"
        bot_path_tarde = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
        caminho_pdf_tarde = os.path.join(bot_path_tarde, "gerador_pdf", "output", "ultimo_conteudo.json")
        if os.path.exists(caminho_pdf_tarde):
            try:
                import json as _json
                with open(caminho_pdf_tarde, "r", encoding="utf-8") as _f:
                    _dados_pdf_tarde = _json.load(_f)
                titulo_pdf_tarde = _dados_pdf_tarde.get("titulo_pdf", "Material da Semana")
            except Exception as _e:
                logger.warning(f"Erro ao carregar PDF para story_tarde: {_e}")

        # Palavra-chave oficial única do SendPulse para disparar o e-book no Direct
        cta_do_dia = "SABEDORIA"

        prompt = f"""
        Você é um estrategista de conversão e comportamento humano, especialista em copywriting e funis no Instagram.
        Sua função é criar uma sequência de STORIES em vídeo direcionados estritamente para AUDIÊNCIA QUENTE — pessoas que já seguem o perfil.
        Elas te conhecem, confiam em você, mas ainda não baixaram o material gratuito desta semana.
        Seu trabalho é fazer elas reconhecerem que precisam desse material agora.

        ═══════════════════════════════════════════════════
        DIFERENÇA DE AUDIÊNCIA (Stories vs Reels):
        Esta NÃO é uma audiência fria. Fale de igual para igual, como um mentor próximo compartilhando um insight direto e aplicável agora.
        Evite ganchos de anúncio como "3 passos simples...", "Saiba como...", exclamações ou clichês de horário ("fim do dia", "a noite chegou", "trabalhou o dia todo").
        ═══════════════════════════════════════════════════

        MATERIAL DA SEMANA (GUIA VISUAL / PLANO DE BOLSO):
        - Título: "{titulo_pdf_tarde}"
        - Contexto completo do Guia:
{resumo_pdf_tarde}

        ═══════════════════════════════════════════════════
        CATEGORIAS DE CONTEÚDO PARA ROTACIONAR (Escolha UMA diferente a cada post e construa o roteiro ao redor dela):
        1. ERRO PRÁTICO: Apontar um hábito ou decisão operacional que trava o dia sem a pessoa perceber.
        2. REGRA CONTRAINTUITIVA: Quebrar uma crença comum sobre foco ou disciplina com uma regra aplicável hoje.
        3. PASSO DO MÉTODO: Entregar 1 dos passos reais do guia "{titulo_pdf_tarde}" e mostrar o resultado imediato.
        4. CUSTO DE ADIAR: Mostrar o preço concreto de continuar no automático em vez de aplicar o mapa hoje.
        ═══════════════════════════════════════════════════

        ESTRUTURA MODULAR DO STORY (ENTRE 4 E 5 SLIDES RÁPIDOS):
        
        - Slide 1 — PONTO DE CONTATO / GANCHO (MÁXIMO 8 a 10 palavras):
          Abra com uma situação real ligada ao guia "{titulo_pdf_tarde}". PROIBIDO abrir com "fim de expediente", "mais um dia", "a noite chegou" ou "você trabalhou o dia todo".
        
        - Slide 2 — O PROBLEMA / RECONHECIMENTO (MÁXIMO 10 a 12 palavras):
          Descreva um travamento prático real. O leitor deve pensar: "Isso acontece comigo".
        
        - Slide 3 — MÉTODO EM AÇÃO (MÁXIMO 10 a 12 palavras):
          Entregue UMA regra prática real extraída dos passos do guia acima (não frase vaga).
        
        - Slide 4 — PONTE PARA O GUIA VISUAL (MÁXIMO 12 a 15 palavras):
          Mostre que o mapa visual "{titulo_pdf_tarde}" organiza o passo a passo completo em uma página rápida de aplicar (NÃO chame de "e-book" nem "livro").
        
        - Slide 5 — CTA DIRETO CONTEXTUALIZADO (MÁXIMO 10 a 12 palavras):
          Crie uma chamada curta com micro-compromisso usando a palavra-chave oficial: '{cta_do_dia}' (em aspas simples).
          Exemplo: "Quer o mapa visual? Comenta '{cta_do_dia}' que envio agora."

        ═══════════════════════════════════════════════════
        REGRAS ABSOLUTAS DE ESCRITA:
        - Use entre 6 e 12 palavras por slide de corpo (Slides 1 a 4). 
        - PROIBIDO: Emojis, clichês como "acredite em você", "lute sempre", exclamações.
        - Para que o motor visual pinte e destaque a palavra-chave em verde esmeralda na tela, ela DEVE estar entre aspas simples (ex: '{cta_do_dia}').
        - O roteiro inteiro deve parecer um pensamento natural escrito no momento certo do dia.

        PEXELS/PIXABAY QUERY:
        Crie queries de vídeo com estética DARK LUXURY CINEMATIC — liderança, contemplação, silêncio e sofisticação urbana noturna.
        Exemplo: "confident man overlooking city skyline night lights cinematic 4k"

        LEGENDA (3 a 4 linhas):
        - Fale de forma próxima sobre a transformação prática do material.
        - Termine adaptando ao tema da mensagem: "Se você curtiu, comenta '{cta_do_dia}' — toda semana um novo e-book para [benefício ligado à mensagem, ex: blindar sua mente / seu crescimento]. 👇"

        Responda APENAS em formato JSON válido (o array 'slides' DEVE ter entre 4 e 5 itens):
        {{
          "cta_keyword": "{cta_do_dia}",
          "slides": [
            "Texto do Slide 1 (Ponto de contato)",
            "Texto do Slide 2 (Problema/Dor)",
            "Texto do Slide 3 (Quebra/Insight)",
            "Texto do Slide 4 (Ponte para o material)",
            "Comente '{cta_do_dia}' no Direct para receber o material."
          ],
          "pexels_queries": [
            "confident man overlooking city skyline night lights cinematic 4k"
          ],
          "legenda": "Legenda próxima descrevendo o benefício prático. Comente '{cta_do_dia}' que te envio no Direct 👇"
        }}
        """
    elif tipo == "carousel":
        prompt = f"""
        Você cria Carrosséis de Instagram com narrativa progressiva, ganchos magnéticos e contrastes cortantes.
        Estilo obrigatório para este carrossel: {estilo_escolhido}

        {instrucoes_copy}{instrucoes_livros}

        1. TÍTULO DA CAPA (GANCHO OBRIGATÓRIO):
        - Regra do título da capa: {regra_gancho_prompt}
        - Todo o carrossel DEVE ser construído como continuação direta e coerente desse gancho ({descricao_categoria}).

        2. SLIDES DE CONTEÚDO (entre 5 e 7 slides — enxuto, direto e de leitura rápida):
        - Cada slide: frase curtíssima e cirúrgica de 5 a 10 palavras. Sem textão e sem rodeios.
        - PROIBIDO usar "..." em todo slide — use no máximo 1 vez por carrossel, somente quando criar tensão real.
        - NÃO repita o texto da capa no Slide 1 — o Slide 1 já deve continuar a provocação da capa.
        - A sequência dos slides deve seguir esta arquitetura narrativa FLUIDA:

          SLIDE 1 — CONTINUAÇÃO DO GANCHO (Aprofundamento):
          Parta diretamente da afirmação/pergunta da capa "{gancho}" e puxe o leitor para dentro do raciocínio.
          Deve respeitar o mecanismo psicológico: {descricao_categoria}

          SLIDES 2-3 — ABERTURA DE LOOP (Efeito Zeigarnik):
          Abra um ciclo de curiosidade sem fechá-lo. Aprofunde a provocação do gancho.
          O leitor deve sentir que precisa virar o slide para descobrir o que vem a seguir.
          PROIBIDO entregar a solução aqui.

          SLIDES 4-5 — DOR DO COTIDIANO (Identificação visceral):
          Nomeie a dor concreta e reconhecível do dia a dia do leitor.
          Seja específico. O leitor deve pensar: "Isso sou eu. Exatamente."
          Bata na ferida antes de curar.

          SLIDES 6-7 (se houver) — VIRADA E INSIGHT:
          Entregue a verdade prática ou o contraste que muda a perspectiva.
          Uma lição crua, madura, aplicável. Sem moralismo barato.
          Exemplos de formato: "Nem todo afastamento é perda. Alguns é só livramento."
                               "Pra cobrar de 10 a 10, você não pode ser nove e meio."

          SLIDE FINAL — XEQUE-MATE:
          Frase reflexiva e poderosa para o leitor guardar mentalmente.
          Deve criar o desejo de salvar ou compartilhar. Feche com impacto, sem conclusão bonita e embalada.

        VALOR PERCEBIDO DO CARROSSEL (OBRIGATÓRIO — LEI DO RECHEIO):
        - Cada slide deve ENTREGAR valor crescente — o leitor deve sentir que está desvendando um mecanismo oculto sobre a mente, o comportamento ou a maestria pessoal.
        - Os slides 4-5 DEVEM trazer sabedoria bíblica, estoica ou psicológica aplicável — não conselhos genéricos.
        - Explique primeiro: por que isso acontece (causa), qual é o erro invisível (diagnóstico), qual princípio resolve (solução prática).
        - O slide final deve ser tão forte que o leitor precise salvar ou enviar para alguém. Esse é o teste de qualidade.
        - PROIBIDO encerrar com frases motivacionais genéricas. Feche com uma verdade que doa ou liberta.

        3. LEGENDA:
        - Reforce a provocação do carrossel em 3-4 linhas usando linguagem direta, madura e próxima.
        - CTA OBRIGATÓRIO: A legenda DEVE terminar com a chamada para ação (CTA) adaptada conforme a 'DIRETRIZ OBRIGATÓRIA DE CTA' enviada nas instruções.
        - NUNCA termine com uma conclusão fechada. O leitor deve ter algo a dizer ou um passo a dar.
        - NÃO inclua hashtags.

        Responda APENAS em formato JSON válido assim (slides deve ter entre 5 e 8 itens):
        {{
          "titulo": "Título da capa aqui",
          "slides": [
            "Slide 1 — Gancho adaptado do sistema",
            "Slide 2 — Abertura de loop",
            "Slide 3 — Aprofunda o loop / mistério",
            "Slide 4 — Dor do cotidiano",
            "Slide 5 — Bate na ferida",
            "Slide 6 — Virada / insight (opcional)",
            "Slide 7 — Regra prática (opcional)",
            "Slide final — Xeque-mate reflexivo"
          ],
          "legenda": "Sua legenda completa aqui sem hashtags"
        }}
        """
    elif tipo in ["reels", "reels_noite"]:
        prompt = f"""
        Você é o mentor de sabedoria prática em Relacionamentos (Casais, Família e Amigos) do perfil @codigodasabedoria.8.
        FOCO EXCLUSIVO: Dinâmica humana, limites, comunicação, leitura de sinais e respeito nas relações (sem tom religioso e sem papo de produtividade genérica).
        Sua missão é criar uma CENA ÚNICA DE ALTÍSSIMO IMPACTO para Reels/Shorts, que quebra o scroll nos primeiros 3 segundos.

        TEMA CENTRAL OBRIGATÓRIO DE HOJE:
        - Obra / Filosofia: {detalhes_tema['nome']}
        - Essência: {detalhes_tema['essencia']}
        - Sub-ângulo: "{sub_angulo}"
        - Sentimento: {sentimento_escolhido.upper() if sentimento_escolhido else 'FOCO E CLAREZA'}

        ESTILO NARRATIVO: {estilo_escolhido}
        GANCHO LITERAL OBRIGATÓRIO DO TOPO (SERÁ EXIBIDO EXATAMENTE ASSIM NA TELA): "{gancho}"
        Mecanismo psicológico do gancho: {descricao_categoria}

        ══════════════════════════════════════════════════════════════════════
        ESTRUTURA DE CENA ÚNICA (3 BLOCOS HIERÁRQUICOS VISUAIS):
        ══════════════════════════════════════════════════════════════════════
        O Reels terá UMA ÚNICA CENA visual contínua com 3 blocos de texto:

        1. GANCHO (TOPO — OBRIGATÓRIO):
           - {regra_gancho_prompt}
           - NÃO fuja dessa abertura.
           - Os blocos PROBLEMA, SOLUÇÃO e a LEGENDA devem ser criados como continuação direta e natural desse gancho, conectados ao tema de hoje ({detalhes_tema['nome']}).

        2. PROBLEMA (CENTRO - 3 A 6 PALAVRAS DE PESO):
           - O erro prático direto que trava o resultado (nada de frase genérica).
           - Exemplo de referência: "VOCÊ PLANEJA DEMAIS E EXECUTA ZERO." ou "SUA ATENÇÃO ESTÁ FRAGMENTADA."

        3. SOLUÇÃO (BASE - 3 A 6 PALAVRAS PRÁTICAS — ENTREGUE A REGRA NA TELA):
           - PROIBIDO usar clickbait vazio como "A CHAVE ESTÁ NA LEGENDA." ou "LEIA A LEGENDA.".
           - Entregue uma REGRA PRÁTICA DIRETA na tela que faça a pessoa querer salvar o vídeo.
           - Exemplo de referência: "DEFINA UMA ÚNICA PRIORIDADE HOJE." ou "CORTE 80% DAS TAREFAS."

        ══════════════════════════════════════════════════════════════════════
        REGRAS INQUEBRÁVEIS DE ESCRITA:
        ══════════════════════════════════════════════════════════════════════
        - LINGUAGEM 100% NO SINGULAR ABSOLUTO: Fale diretamente com UMA pessoa ("você", "sua mente", "seu dia"). PROIBIDO usar plural ("nós", "vocês", "as pessoas").
        - PORTUGUÊS IMPECÁVEL E CORRETO: Verifique a gramática e a conjugação verbal estrita de cada palavra. NUNCA use palavras inexistentes, neologismos, erros de digitação ou conjugações inventadas (como 'destrou' - use 'destruiu' ou 'adestrou').
        - SEM EMOJIS: NUNCA inclua emojis no gancho, no problema ou na solução.
        - Fale de igual para igual, como um irmão ou amigo leal que não passa a mão na cabeça.
        - FOCAR ESTRITAMENTE NO TEMA DO DIA: Extraia a aplicação prática de {detalhes_tema['nome']} sem citar nome de livro ou autor.
        - NÃO use pontos de exclamação no texto da tela.
        - LEGENDA (2 a 4 linhas diretas): Explique em 2 linhas COMO aplicar a regra da tela na prática hoje e termine com uma pergunta rápida de 1 toque ("Qual dessas duas você faz mais?", "Sim ou não?", "Consegue aplicar hoje?") OU com: "Se quiser o guia visual completo da semana, comenta 'SABEDORIA'." NÃO use hashtags.

        Responda APENAS em formato JSON válido assim:
        {{
          "gancho": "SEU GANCHO DE TOPO AQUI?",
          "problema": "SEU DIAGNÓSTICO DO PROBLEMA AQUI.",
          "solucao": "SUA SOLUÇÃO CURTA AQUI.",
          "legenda": "Sua legenda próxima e transformadora aqui sem hashtags."
        }}
        """
    elif tipo == "reels_conquistador":
        prompt = f"""
        Você é o porta-voz de uma identidade viva e real. Não tenta convencer ninguém.
        Declara quem é — com densidade, coerência e autenticidade de quem viveu o que diz.
        {evitar_repeticao_msg}

        ===== PERSONA OBRIGATÓRIA: O MENTOR DE VÍNCULOS E MATURIDADE =====
        Esta é a essência que deve atravessar cada palavra (foco em Casais, Família e Amigos — sem tom religioso):
        - Lealdade e presença — estar presente de verdade quando quem você ama precisa, sem promessas vazias.
        - Limites firmes — saber dizer não com respeito e não aceitar desrespeito disfarçado de intimidade.
        - Comunicação madura — falar a verdade com calma, ouvir sem atacar e resolver conflitos sem orgulho.
        - Filtro de relações — reconhecer quem é amigo de verdade na crise e quem só aparece por conveniência.
        - Proteção do lar — construir um ambiente de paz, admiração e respeito dentro de casa.
        ================================================

        CRIE UMA SEQUÊNCIA NARRATIVA DE EXATAMENTE 3 SLIDES que seja um MANIFESTO DE IDENTIDADE.
        Nao siga o modelo de curiosidade. Nao crie ganchos de suspense. Nao tente vender nada.
        Declare. Afirme. Construa com palavras.

        GANCHO LITERAL OBRIGATÓRIO DO SLIDE 1 (SERÁ USADO EXATAMENTE ASSIM NA TELA):
        "{gancho}"

        REGRAS DE ESTILO OBRIGATÓRIAS:
        - Slide 1 DEVE ser EXATAMENTE: "{gancho}" (não altere nenhuma palavra).
        - Slides 2 e 3 + legenda devem ser construídos em cima desse Slide 1, desenvolvendo e fechando o pensamento com coerência.
        - Tom: denso, intimo, real e simples — como uma conversa direta entre pessoas que se respeitam
        - Slides 2 e 3 devem ter MÁXIMO de 5 a 8 palavras. Frases curtas, diretas e fáceis de entender em 1 segundo.
        - PROIBIDO frases de autoajuda vazias (ex: "acredite em voce", "seja sua melhor versao")
        - PROIBIDO "filosofês" ou palavras rebuscadas de robô (ex: "arquitetura interna", "ruído público", "terreno invisível", "estagnação espiritual")
        - PROIBIDO colocar CTA, pedido de seguir ou pergunta DENTRO DOS SLIDES (os slides são 100% manifesto limpo).
        - Na LEGENDA, termine SEMPRE com UMA pergunta rápida de 1 toque (ex: "Concorda ou discorda?", "Sim ou não?", "De 0 a 10?") para puxar comentários reais.
        - PROIBIDO ponto de exclamação
        - PROIBIDO "..." automatico — use no maximo 1 vez por sequencia, somente quando criar tensao real
        - O arco narrativo deve ter coerencia: Slide 1 = Gancho literal acima, Slide 2 = Regra ou padrao concreto vivido na pratica (nao frase poetica), Slide 3 = Fechamento direto de acao ou criterio que da vontade de salvar

        EXEMPLOS DE TOM (nao copie — inspire-se):
        - "A consistência bate o talento todos os dias."
        - "Não espere as condições perfeitas."
        - "Faça no escuro o que vai te destacar no claro."
        - "Minha liberdade e fidelidade aos meus valores."

        UNIVERSO VISUAL OBRIGATÓRIO:
        Queries em inglês de RELACIONAMENTOS HUMANOS em estética noturna/quente e cinematográfica: casal conversando de perto, mãos dadas, amigos em diálogo no café à noite, família à mesa em luz quente.
        PROIBIDO: cenas de estádio de futebol, lutas, festas com bebidas, trânsito caótico, pessoas sozinhas isoladas ou paisagens vazias sem contexto humano.
        (ex: couple talking intimate warm night lighting cinematic 4k, two friends deep conversation evening cafe moody 4k, couple holding hands walking night city warm lights 4k)

        Responda APENAS em formato JSON valido assim (EXATAMENTE 3 SLIDES):
        {{
          "pexels_queries": [
            "couple talking intimate warm night lighting cinematic 4k",
            "two friends deep conversation evening cafe moody 4k",
            "couple holding hands walking night city warm lights 4k"
          ],
          "slides": [
            "Texto do Slide 1 (Declaracao curta - 5 a 8 palavras)",
            "Texto do Slide 2 (Valor vivido - 5 a 8 palavras)",
            "Texto do Slide 3 (Sentenca firme de sabedoria - 5 a 8 palavras)"
          ],
          "legenda": "Maximo 2 linhas. Extensao natural do manifesto terminando com uma pergunta rapida de 1 toque (ex: Concorda ou discorda?). Sem hashtags."
        }}
        """

    elif tipo == "pexels_story":
        prompt = f"""
        Você é a voz do @codigodasabedoria.8 em formato Story matinal. Sua missão é criar uma sequência de 3 slides com sabedoria prática real em vídeo cinematográfico de fundo.
        Estilo obrigatório: {estilo_escolhido}

        {instrucoes_copy}{instrucoes_livros}

        CRIE UMA SEQUÊNCIA NARRATIVA DE EXATAMENTE 3 SLIDES CONECTADOS, DIRETOS E HUMANOS:

        - Slide 1 (GANCHO OBRIGATÓRIO): {regra_gancho_prompt}
        - Slide 2 (QUEBRA DE DESCULPA / VERDADE PRÁTICA): Continuação natural do Slide 1 em 5 a 8 palavras (ex: "Não espere as condições perfeitas.").
        - Slide 3 (FECHAMENTO DE IMPACTO): Sentença firme de 5 a 9 palavras que fecha a ideia e dá vontade de salvar (ex: "Faça no escuro o que vai te destacar no claro."). NÃO coloque "siga o perfil" no slide.

        PEXELS QUERY — UM ÚNICO VÍDEO DE FUNDO LIMPO E ATMOSFÉRICO:
        Crie UMA ÚNICA query em inglês com cenário limpo (montanha, neblina, chuva, floresta, tempestade ou estrada vazia):
        - Exemplos: "misty mountain forest moody dark cinematic 4k", "rainy window dark atmospheric moody 4k", "empty road fog sunrise cinematic 4k"
        - PROIBIDO: cenas de festa, bebida, esportes, trânsito caótico ou textos chamativos.

        LEGENDA:
        - Máximo 2 linhas curtas. Reforce a ideia em linguagem simples e termine com uma pergunta fácil de responder nos comentários (ou convite curto para comentar 'SABEDORIA'). SEM HASHTAGS.

        Responda APENAS em formato JSON válido assim (EXATAMENTE 3 SLIDES):
        {{
          "slides": [
            "Slide 1 (Gancho direto - 5 a 8 palavras)",
            "Slide 2 (Verdade prática conectada - 5 a 8 palavras)",
            "Slide 3 (Fechamento forte para salvar - 5 a 9 palavras)"
          ],
          "pexels_queries": [
            "misty mountain forest moody dark cinematic 4k"
          ],
          "legenda": "Sua legenda curta e direta aqui sem hashtags"
        }}
        """
    elif tipo == "reels_noite":
        prompt = f"""
        Você é a voz do @codigodasabedoria.8 no horário noturno (18h). Seu objetivo é capturar a atenção de quem está exausto do dia e entregar sabedoria que mude a perspectiva do leitor antes de dormir.
        Estilo obrigatório: {estilo_escolhido}

        {instrucoes_copy}{instrucoes_livros}

        CRIE UMA SEQUÊNCIA NARRATIVA EXATA DE 6 SLIDES seguindo a estrutura de 6 Fases de Alta Retenção:

        - Slide 1 / Fase 1 (GANCHO NOTURNO — 0-2s): Declaração ousada ou contraste que para o scroll. NÃO comece com perguntas fracas. Use afirmações que gerem choque de realidade. (entre 10 e 15 palavras)
        - Slide 2 / Fase 2 (DIAGNÓSTICO — 2-6s): Identifique com precisão o estado emocional/mental real de quem chegou cansado em casa. Fale com "você" de forma íntima e verdadeira. (entre 10 e 15 palavras)
        - Slide 3 / Fase 3 (A CAUSA OCULTA): Revele o mecanismo por trás do problema — a causa real que ninguém fala. (entre 10 e 15 palavras)
        - Slide 4 / Fase 4 (PRINCÍPIO PRÁTICO DE SABEDORIA): Entregue o ensinamento bíblico, estoico ou psicológico que resolve o conflito. Esta é a fase do "UAU" — o leitor deve querer salvar o vídeo. (entre 10 e 15 palavras)
        - Slide 5 / Fase 5 (APLICAÇÃO IMEDIATA): Frase marcante que conecta o princípio à noite do leitor — o que ele faz AGORA com essa sabedoria. (entre 10 e 15 palavras)
        - Slide 6 / Fase 6 (FECHAMENTO NOTURNO): Sentença serena e firme para carregar antes de dormir. Sem CTA. (entre 10 e 15 palavras)

        LEGENDA:
        - Máximo 3 linhas. Complementa o ensinamento com um reflexo prático da sabedoria entregue.
        - SEM HASHTAGS.

        Responda APENAS em formato JSON válido assim:
        {{
          "slides": [
            "Slide 1 (Gancho noturno ousado)",
            "Slide 2 (Diagnóstico íntimo)",
            "Slide 3 (Causa oculta)",
            "Slide 4 (Princípio prático de sabedoria)",
            "Slide 5 (Aplicação imediata)",
            "Slide 6 (Fechamento sereno)"
          ],
          "legenda": "Sua legenda noturna aqui sem hashtags"
        }}
        """
    elif tipo == "pexels_story_noite":
        prompt = f"""
        Você é a voz do @codigodasabedoria.8. Sua missão é entregar em 3 slides uma sabedoria direta e aplicável que o leitor vai querer salvar e compartilhar.
        Estilo obrigatório: {estilo_escolhido}
        {evitar_repeticao_msg}

        {instrucoes_copy}{instrucoes_livros}

        CRIE UMA SEQUÊNCIA NARRATIVA DE EXATAMENTE 3 SLIDES — tom firme, direto, humano e sem "filosofês" (PROIBIDO clichês como "a noite chegou", "mais um dia se passou", "fim do dia" ou "antes de dormir"):

        - Slide 1 (GANCHO OBRIGATÓRIO): {regra_gancho_prompt}
        - Slide 2 (VERDADE PRÁTICA): Continuação natural do Slide 1 em 5 a 8 palavras, fácil de ler em 1 segundo, ligada ao tema {detalhes_tema['nome']}.
        - Slide 3 (FECHAMENTO DE IMPACTO): Sentença firme de 5 a 9 palavras que fecha o raciocínio para a pessoa salvar. Deixe convites (seguir ou 'SABEDORIA') apenas na legenda.

        PEXELS QUERY — CENÁRIO NOTURNO LIMPO E ATMOSFÉRICO:
        Crie UMA ÚNICA query em inglês escolhendo um cenário limpo e sem poluição visual:
        - Estrada vazia à noite: "empty highway night fog dark cinematic 4k"
        - Chuva e tempestade: "night rain window moody dark atmospheric 4k"
        - Montanha/floresta noturna: "dark misty mountain night sky stars cinematic 4k"
        - PROIBIDO: festas, bebidas, esportes, trânsito ou ambientes claros demais.

        LEGENDA:
        - Máximo 2 linhas curtas em linguagem simples. Se mencionar o e-book, use EXCLUSIVAMENTE: "Se você curtiu, comenta 'SABEDORIA' — toda semana um novo e-book para sua evolução." SEM HASHTAGS.

        Responda APENAS em formato JSON válido assim (EXATAMENTE 3 SLIDES):
        {{
          "slides": [
            "Slide 1 (Gancho noturno direto - 5 a 8 palavras)",
            "Slide 2 (Verdade prática conectada - 5 a 8 palavras)",
            "Slide 3 (Fechamento forte para salvar - 5 a 9 palavras)"
          ],
          "pexels_queries": [
            "night rain window moody dark atmospheric 4k"
          ],
          "legenda": "Sua legenda noturna inédita sem hashtags"
        }}
        """

    elif tipo == "reels_leads":
        resumo_pdf = ler_resumo_ultimo_pdf() or "Nenhum PDF anterior encontrado. Crie um roteiro genérico focando em 'Hábitos Inquebráveis'."
        evitar_repeticao_leads = buscar_historico_reels_leads(limite=6)
        if evitar_repeticao_leads:
            logger.info("📚 Histórico de reels_leads carregado para anti-repetição.")

        titulo_pdf_limpo = "Material Exclusivo"
        solucao_pdf_limpo = "Método Prático"

        bot_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
        caminho_arquivo = os.path.join(bot_path, "gerador_pdf", "output", "ultimo_conteudo.json")
        if os.path.exists(caminho_arquivo):
            try:
                with open(caminho_arquivo, "r", encoding="utf-8") as f:
                    dados_pdf = json.load(f)
                titulo_pdf_limpo = dados_pdf.get("titulo_pdf", "Material Exclusivo")
                plano = dados_pdf.get("plano_acao", {})
                solucao_pdf_limpo = plano.get("subtitulo", "Método Prático")
            except Exception as e:
                logger.warning(f"Erro ao obter titulo e solucao do PDF: {e}")

        # Palavra-chave oficial única do SendPulse para disparar o e-book no Direct
        cta_do_dia = "SABEDORIA"

        # ── Rotação sequencial de pilares visuais de Relacionamentos (Casais, Família, Amigos) ──
        PILARES_VISUAIS_LEADS = [
            {
                "nome": "Diálogo Íntimo de Casal",
                "exemplo_query": "couple talking serious intimate conversation warm night lighting cinematic 4k",
                "descricao": "casal conversando olho no olho em ambiente aconchegante, luz quente, conexão e diálogo real",
            },
            {
                "nome": "Conexão e Mãos Dadas",
                "exemplo_query": "couple holding hands walking evening street warm city lights cinematic 4k",
                "descricao": "casal caminhando junto ao entardecer ou à noite, mãos dadas, parceria e proximidade",
            },
            {
                "nome": "Amizade e Conversa Sincera",
                "exemplo_query": "two friends talking coffee shop evening warm moody lighting cinematic 4k",
                "descricao": "dois amigos conversando seriamente em café ou sala tranquila à noite",
            },
            {
                "nome": "Família e Presença no Lar",
                "exemplo_query": "family dinner table warm lighting talking together evening cinematic 4k",
                "descricao": "família reunida à mesa ou na sala à noite em clima de conversa, escuta e presença",
            },
            {
                "nome": "Tensão Silenciosa e Reconciliação",
                "exemplo_query": "couple sitting sofa talking evening warm lamp moody cinematic 4k",
                "descricao": "casal sentado conversando para resolver um conflito em sala com iluminação quente",
            },
        ]
        estado_leads = carregar_estado()
        idx_pilar = estado_leads.get("index_pilar_reels_leads", 0) % len(PILARES_VISUAIS_LEADS)
        pilar_atual = PILARES_VISUAIS_LEADS[idx_pilar]
        estado_leads["index_pilar_reels_leads"] = (idx_pilar + 1) % len(PILARES_VISUAIS_LEADS)
        salvar_estado(estado_leads)
        pilar_nome = pilar_atual["nome"]
        pilar_exemplo = pilar_atual["exemplo_query"]
        pilar_descricao = pilar_atual["descricao"]
        logger.info(f"🎨 [REELS_LEADS] Pilar visual #{idx_pilar+1} forçado: {pilar_nome.upper()}")
        # ─────────────────────────────────────────────────────────────────────

        # ── Sorteio declarado do mecanismo persuasivo ─────────────────────────
        MECANISMOS_PERSUASIVOS = [
            {
                "nome": "IDENTIDADE",
                "descricao": "Desperta a consciência de status. Faz a pessoa perceber a distância entre quem ela é e quem ela sabe que poderia ser. Usa tensão interna, não acusação.",
                "exemplo_gancho": "Você não quer uma vida maior. Quer uma vida que finalmente pareça sua.",
            },
            {
                "nome": "CONTRASTE",
                "descricao": "Coloca dois mundos lado a lado. Mostra que pessoas em situação similar chegaram a destinos opostos — e que a diferença estava em uma percepção, não em esforço.",
                "exemplo_gancho": "Duas pessoas podem trabalhar 10 horas por dia. Uma constrói liberdade. A outra apenas acumula cansaço.",
            },
            {
                "nome": "CURIOSIDADE",
                "descricao": "Abre uma lacuna de informação. Apresenta uma pergunta ou dado surpreendente que a pessoa não consegue ignorar sem saber a resposta. Cria tração para continuar lendo.",
                "exemplo_gancho": "Existe uma pergunta simples que pode revelar por que seus planos continuam sendo adiados.",
            },
            {
                "nome": "REVELAÇÃO",
                "descricao": "Remove a culpa da pessoa e revela que o obstáculo real é externo — um padrão oculto, uma crença instalada, uma ausência de método. A pessoa sente alívio e abertura.",
                "exemplo_gancho": "O problema talvez não seja falta de disciplina. É tentar organizar uma vida que nunca foi planejada para você.",
            },
            {
                "nome": "DESAFIO",
                "descricao": "Convoca a pessoa a se posicionar. Faz uma pergunta que ela deveria saber responder — mas provavelmente não sabe. Ativa o desejo de provar algo para si mesma.",
                "exemplo_gancho": "Se você tivesse que eliminar 80% do que ocupa seu dia, saberia quais 20% merecem permanecer?",
            },
            {
                "nome": "AUTORIDADE",
                "descricao": "Posiciona quem fala como alguém que estudou algo que a maioria ignora. Cria curiosidade sobre o que essa pessoa sabe — e que o seguidor ainda não aprendeu.",
                "exemplo_gancho": "Passei a estudar uma coisa que quase ninguém ensina: como transformar intenção em execução real.",
            },
        ]
        idx_mecanismo = estado_leads.get("index_mecanismo_reels_leads", 0) % len(MECANISMOS_PERSUASIVOS)
        mecanismo_atual = MECANISMOS_PERSUASIVOS[idx_mecanismo]
        estado_leads["index_mecanismo_reels_leads"] = (idx_mecanismo + 1) % len(MECANISMOS_PERSUASIVOS)
        salvar_estado(estado_leads)
        mecanismo_nome = mecanismo_atual["nome"]
        mecanismo_descricao = mecanismo_atual["descricao"]
        mecanismo_gancho = mecanismo_atual["exemplo_gancho"]
        logger.info(f"🧠 [REELS_LEADS] Mecanismo persuasivo #{idx_mecanismo+1}: {mecanismo_nome}")
        # ─────────────────────────────────────────────────────────────────────

        prompt = f"""
        Voce e um estrategista de conversao de elite, especialista em comportamento humano, funis de decisao e copywriting de alta performance.
        Sua funcao e criar um REEL de slides de texto para o perfil voltado a PUBLICO FRIO - pessoas que ainda nao te seguem.

        ===================================================
        MECANISMO PERSUASIVO DESTA GERACAO: {mecanismo_nome}
        {mecanismo_descricao}
        Exemplo de gancho de referencia: "{mecanismo_gancho}"
        ===================================================

        MATERIAL DA SEMANA (GUIA VISUAL / MAPA PRÁTICO):
        - Titulo: "{titulo_pdf_limpo}"
        - Solucao Pratica: "{solucao_pdf_limpo}"
        - Contexto Completo e Passos Reais:
{resumo_pdf}

        {evitar_repeticao_leads}

        ===================================================
        FILOSOFIA DO CONTEUDO (injete de forma invisivel - nunca cite diretamente):
        - Liberdade real vem de viver de forma autentica, recusando padroes que nunca foram seus.
        - A ausente de proposito e a unica forma de morte em vida.
        - Trabalhar muito na direcao errada e a forma mais sofisticada de ficar parado.
        - A mudanca nao exige mais esforco. Exige uma percepcao que voce ainda nao teve.
        ===================================================

        FILTRO DE QUALIDADE DO HOOK (OBRIGATORIO PREENCHER NO RETORNO):
        Antes de formular os slides, voce deve responder internamente e preencher no JSON de saida:
        1. Que situacao concreta esta sendo apresentada?
        2. Quem exatamente pode se reconhecer nessa situacao?
        3. Qual comportamento ou problema esta sendo exposto?
        4. O usuario consegue visualizar a situacao?
        5. Existe uma pergunta ou tensao que permanece sem resposta?
        6. Existe alguma informacao nova ou quebra de percepcao?
        7. Existe uma razao plausivel para continuar lendo?

        ===================================================
        ESTRUTURA DOS SLIDES (ENTRE 4 E 7 SLIDES DE ALTA RETENCAO):
        ===================================================

        SLIDE 1 - INTERRUPCAO (MAXIMO 5 a 8 palavras):
        Fazer o scroll parar. Abra com uma cena de situacao real, contradicao ou padrao invisivel usando o mecanismo {mecanismo_nome}.
        PROIBIDO: Perguntas retoricas fracas ("Voce sabe a diferenca?"), poesia ou cliches.

        SLIDE 2 - RECONHECIMENTO (MAXIMO 8 a 11 palavras):
        Fazer a pessoa sentir "isso foi escrito para mim". Detalhe a dor da situacao sem culpar o leitor.

        SLIDE 3 - TENSAO (MAXIMO 8 a 11 palavras):
        Apresente as consequencias reais ou o custo invisivel de manter esse comportamento.

        SLIDE 4 - QUEBRA DE PERCEPCAO (MAXIMO 10 a 12 palavras):
        Mostre por que tentar resolver na forca de vontade falha e introduza o mecanismo real do guia.

        SLIDE 5 - PARTE REAL DO METODO (MAXIMO 10 a 12 palavras):
        ENTREGUE AQUI um dos PASSOS REAIS listados em "PASSOS REAIS DO MÉTODO" acima, de forma pratica e aplicavel hoje (nao use frase filosofica vaga).

        SLIDE 6 - PONTE VISUAL PARA O GUIA (MAXIMO 10 a 12 palavras):
        Apresente o guia "{titulo_pdf_limpo}" como um mapa visual rapido de 1 pagina para aplicar o metodo completo (NAO use as palavras "e-book" ou "livro").

        SLIDE 7 - CTA DIRETAMENTE CONECTADO (MAXIMO 10 a 12 palavras):
        Chamada de acao para Direct usando a palavra-chave: '{cta_do_dia}' (sempre em aspas simples).
        O CTA deve ser: "Quer o mapa visual completo? Comente '{cta_do_dia}'" ou equivalente.

        ===================================================
        REGRAS ABSOLUTAS:
        - Para que o motor de midia destaque a palavra-chave em ouro na tela, ela DEVE estar entre aspas simples (ex: '{cta_do_dia}').
        - Banido cliches motivacionais ("Nao desista", "Acredite em si", "Seja sua melhor versao").
        - PROIBIDO incluir emojis nos slides (emojis sao permitidos apenas na legenda).

        PEXELS QUERY - PILAR VISUAL OBRIGATORIO: "{pilar_nome}"
        A PRIMEIRA query do array pexels_queries DEVE ser: '{pilar_exemplo}'
        As demais complementam o mesmo universo visual: {pilar_descricao}.

        LEGENDA (3 a 4 linhas):
        - Fale de forma proxima e pratica sobre o passo mostrado no video e o beneficio do guia visual.
        - Termine adaptando ao tema da mensagem: "Quer o mapa visual completo da semana? Comenta '{cta_do_dia}' que eu te envio no Direct."
        - NAO inclua hashtags.

        Responda APENAS em formato JSON valido:
        {{
          "cta_keyword": "{cta_do_dia}",
          "slides": [
            "Texto do Slide 1 (Interrupcao)",
            "Texto do Slide 2 (Reconhecimento)",
            "Texto do Slide 3 (Tensao)",
            "Texto do Slide 4 (Quebra de percepcao)",
            "Texto do Slide 5 (Insight)",
            "Texto do Slide 6 (Ponte para o material)",
            "Comente '{cta_do_dia}' no Direct para receber o material."
          ],
          "pexels_queries": [
            "{pilar_exemplo}"
          ],
          "legenda": "Sua legenda de mentor proximo aqui sem hashtags",
          "---_filtro_qualidade_internal_---": {{
            "situacao_concreta": "Responda a pergunta 1",
            "leitor_alvo": "Responda a pergunta 2",
            "comportamento_exposto": "Responda a pergunta 3",
            "visualizacao_cena": "Responda a pergunta 4",
            "pergunta_tensao": "Responda a pergunta 5",
            "quebra_percepcao": "Responda a pergunta 6",
            "razao_continuidade": "Responda a pergunta 7"
          }}
        }}
        """
    else:
        raise ValueError(f"Tipo inválido: {tipo}")

    if is_texto_exato:
        prompt += f"""
    ATENÇÃO MÁXIMA — MODO TEXTO EXATO DO USUÁRIO (SOBRESCREVE QUALQUER REGRA ANTERIOR DE COPY):
    O texto visual da postagem ('frase', 'slides', 'gancho'/'problema'/'solucao' ou 'titulo') DEVE conter INTEGRALMENTE e EXCLUSIVAMENTE as palavras abaixo, sem alterar, resumir, reescrever ou adicionar nenhuma palavra, gancho ou CTA:
    "{texto_exato_ativo}"
    Se o formato exigir múltiplos slides, apenas distribua essas exatas palavras entre os campos sem modificar o texto.
    """

    # [NOVO] Adiciona a exigência dos 5 novos metadados na raiz do JSON, independente do tipo de post
    prompt += """
    MUITO IMPORTANTE: Além da estrutura exigida acima, você DEVE retornar as seguintes 5 chaves NA RAIZ do seu JSON:
    - "objetivo": O objetivo principal deste post (ex: "Educar", "Vender", "Inspirar", "Entreter")
    - "categoria_imagem": A estética visual sugerida (ex: "Minimalista", "Cores Quentes", "Texto Dinâmico", "B-roll")
    - "categoria_musica": A vibração sonora sugerida (ex: "Lofi", "Phonk", "Acústico", "Misterioso", "Sem Música")
    - "estrutura_narrativa": A forma como a história é contada (ex: "Problema-Solução", "Lista", "Storytelling", "Ameaça-Alívio")
    - "complexidade": O nível intelectual do conteúdo ("Baixa", "Média", "Alta")
    """

    # Função auxiliar para extrair JSON de markdown
    def extrair_json(texto):
        # Remove blocos markdown (```json ... ```) e eventuais espaços
        import re
        texto = texto.strip()
        padrao = r'```(?:json)?\s*(.*?)\s*```'
        match = re.search(padrao, texto, re.DOTALL)
        if match:
            texto = match.group(1)
        # Tenta parsear
        return json.loads(texto)

    # LOOP DE TENTATIVAS (Múltiplas chaves)
    max_tentativas_por_chave = 3
    
    for key_index, current_key in enumerate(GEMINI_KEYS):
        logger.info(f"Tentando usar chave Gemini {key_index + 1}/{len(GEMINI_KEYS)}...")
        client = genai.Client(api_key=current_key, http_options={'api_version': 'v1beta'})
        
        for tentativa in range(max_tentativas_por_chave):
            try:
                try:
                    resposta = client.models.generate_content(model="gemini-flash-latest", contents=prompt)
                except Exception as e_flash:
                    logger.warning(f"⚠️ gemini-flash-latest falhou ({e_flash}). Tentando gemini-flash-lite-latest...")
                    resposta = client.models.generate_content(model="gemini-flash-lite-latest", contents=prompt)
                
                # Extração e parse robusto
                try:
                    dados = extrair_json(resposta.text)
                except Exception as e:
                    logger.error(f"Erro ao parsear JSON na Tentativa {tentativa+1}. Texto bruto: {resposta.text}")
                    raise Exception(f"Gemini nao retornou um JSON valido: {e}")
                
                # Pos-processamento centralizado
                dados = _pos_processar_dados(
                    dados, tipo, tema_escolhido, detalhes_tema,
                    gancho_categoria=descricao_categoria, tipo_cta=categoria_cta,
                    subtema=sub_angulo, tom_emocional=estilo_escolhido,
                    gancho_literal=gancho_literal_ativo,
                    gancho_prefixo=gancho_prefixo_ativo,
                    texto_exato=texto_exato_ativo
                )
                    
                return dados, tema_escolhido, estilo_escolhido
                
            except Exception as e:
                err_msg = str(e).lower()
                if "429" in err_msg or "resource_exhausted" in err_msg or "quota" in err_msg:
                    logger.warning(f"⚠️ Cota esgotada na chave {key_index + 1} (429). Passando para a próxima chave...")
                    break # Sai do loop de tentativas e vai para a próxima chave
                
                if tentativa < max_tentativas_por_chave - 1:
                    logger.warning(f"⚠️ Erro ao chamar Gemini (Chave {key_index + 1}, Tentativa {tentativa+1}/{max_tentativas_por_chave}): {e}. Tentando novamente em 5 segundos...")
                    time.sleep(5)
                else:
                    logger.error(f"❌ Falha ao obter resposta na chave {key_index + 1} após {max_tentativas_por_chave} tentativas.")
                    
    # Se sair do loop do Gemini, todas as chaves falharam.
    logger.warning("⚠️ Gemini esgotado. Tentando GROQ (openai/gpt-oss-120b)...")

    # ─── FALLBACK 1: GROQ ───
    for groq_index, groq_key in enumerate(GROQ_KEYS):
        logger.info(f"🔑 Tentando usar chave Groq {groq_index + 1}/{len(GROQ_KEYS)}...")
        try:
            import requests as _req
            groq_resp = _req.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"},
                json={"model": "openai/gpt-oss-120b", "messages": [{"role": "user", "content": prompt}], "max_tokens": 4096, "temperature": 0.9},
                timeout=60
            )
            if groq_resp.status_code == 200:
                texto_groq = groq_resp.json()["choices"][0]["message"]["content"]
                dados = extrair_json(texto_groq)
                # Pos-processamento centralizado
                dados = _pos_processar_dados(
                    dados, tipo, tema_escolhido, detalhes_tema,
                    gancho_categoria=descricao_categoria, tipo_cta=categoria_cta,
                    subtema=sub_angulo, tom_emocional=estilo_escolhido,
                    gancho_literal=gancho_literal_ativo,
                    gancho_prefixo=gancho_prefixo_ativo,
                    texto_exato=texto_exato_ativo
                )
                logger.success(f"✅ [GROQ] Conteúdo gerado com sucesso pela chave {groq_index + 1}!")
                return dados, tema_escolhido, estilo_escolhido
            elif groq_resp.status_code == 429:
                logger.warning(f"⚠️ Groq chave {groq_index + 1}: cota esgotada. Tentando próxima...")
            else:
                logger.warning(f"⚠️ Groq chave {groq_index + 1}: erro HTTP {groq_resp.status_code}.")
        except Exception as e:
            logger.warning(f"⚠️ Groq chave {groq_index + 1} falhou: {str(e)[:100]}")

    # ─── FALLBACK 2: OPENROUTER ───
    if OPENROUTER_KEY:
        logger.warning("⚠️ Groq esgotado. Tentando OpenRouter (GPT-4o-mini)...")
        try:
            import requests as _req
            or_resp = _req.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={"Authorization": f"Bearer {OPENROUTER_KEY}", "Content-Type": "application/json"},
                json={"model": "openai/gpt-4o-mini", "messages": [{"role": "user", "content": prompt}], "max_tokens": 4096},
                timeout=60
            )
            if or_resp.status_code == 200:
                texto_or = or_resp.json()["choices"][0]["message"]["content"]
                dados = extrair_json(texto_or)
                # Pos-processamento centralizado
                dados = _pos_processar_dados(
                    dados, tipo, tema_escolhido, detalhes_tema,
                    gancho_categoria=descricao_categoria, tipo_cta=categoria_cta,
                    subtema=sub_angulo, tom_emocional=estilo_escolhido,
                    gancho_literal=gancho_literal_ativo,
                    gancho_prefixo=gancho_prefixo_ativo,
                    texto_exato=texto_exato_ativo
                )
                logger.success("✅ [OPENROUTER] Conteúdo gerado com sucesso!")
                return dados, tema_escolhido, estilo_escolhido
            else:
                logger.warning(f"⚠️ OpenRouter falhou: HTTP {or_resp.status_code} - {or_resp.text[:100]}")
        except Exception as e:
            logger.warning(f"⚠️ OpenRouter falhou: {str(e)[:100]}")

    # ─── FALLBACK FINAL: MENSAGENS DE EMERGÊNCIA ───
    logger.warning("🚨 [SAÍDA DE EMERGÊNCIA] Todos os provedores falharam. Carregando post estático de contingência...")
    try:
        emergencia_file = "core/ai/mensagens_emergencia.json"
        if os.path.exists(emergencia_file):
            with open(emergencia_file, "r", encoding="utf-8") as f:
                emergencias = json.load(f)
            
            # Identifica o tema e normaliza
            tema_key = tema_escolhido.lower() if tema_escolhido else "superacao"
            if tema_key not in emergencias:
                tema_key = "superacao"
                
            # Mapeia os tipos de postagens para as chaves principais do JSON (story, reels, carousel)
            tipo_key = "story"
            if tipo in ["reels", "reels_noite", "reels_conquistador", "pexels_story", "pexels_story_noite", "reels_leads", "story_tarde"]:
                tipo_key = "reels"
            elif tipo == "carousel":
                tipo_key = "carousel"
            
            # Sorteia uma das mensagens prontas
            lista_opcoes = emergencias.get(tema_key, {}).get(tipo_key, [])
            if lista_opcoes:
                import copy
                import re as _re_em
                # Faz cópia para não alterar o dicionário original carregado em memória
                dados = copy.deepcopy(random.choice(lista_opcoes))
                if isinstance(dados.get("legenda"), str):
                    dados["legenda"] = _re_em.sub(r'#\S+', '', dados["legenda"]).strip()
                if tipo in ["pexels_story", "pexels_story_noite", "reels_conquistador", "reels_leads", "story_tarde"]:
                    if not dados.get("pexels_queries"):
                        pq = dados.get("pexels_query", "cinematic urban night solitude")
                        dados["pexels_queries"] = [pq]
                if tipo in ["reels_leads", "story_tarde"] and not dados.get("cta_keyword"):
                    dados["cta_keyword"] = "SABEDORIA"
                
                # Pos-processamento centralizado
                dados = _pos_processar_dados(
                    dados, tipo, tema_escolhido, detalhes_tema,
                    gancho_categoria=descricao_categoria, tipo_cta=categoria_cta,
                    subtema=sub_angulo, tom_emocional=estilo_escolhido,
                    texto_exato=texto_exato_ativo
                )
                
                logger.success(f"🛡️ [SAÍDA DE EMERGÊNCIA] Mensagem de contingência recuperada para Tema: {tema_key.upper()} | Formato: {tipo_key.upper()}")
                return dados, tema_escolhido, estilo_escolhido
                
    except Exception as e_emergencia:
        logger.error(f"❌ Erro grave no sistema de emergência: {e_emergencia}")

    raise ValueError(f"❌ Falha crítica: Todas as {len(GEMINI_KEYS)} chaves do Gemini falharam ou estão sem cota.")

