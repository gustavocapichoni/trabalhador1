"""
decisor.py — Inteligência de Decisão do PDF

Lê o recomendacoes.json (Analytics Interno) + tendências da semana (Olhos da Rede)
e decide qual tema e livro usar para o PDF desta semana.
"""
import json
import os
import sys
import random

from datetime import datetime, timedelta, timezone

# Raiz do repositório do bot (pasta pai do gerador_pdf)
BOT_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RECOMENDACOES_PATH = os.path.join(BOT_PATH, "core", "analytics", "dados", "recomendacoes.json")

sys.path.insert(0, BOT_PATH)

def buscar_sinais_chat_visitantes(dias=14, max_mensagens=20):
    """
    Lê mensagens livres recentes em 'caminho_do_visitante' (Firestore) para
    retroalimentar o gerador de PDF com a linguagem e as dores reais do público.
    """
    try:
        from core.analytics.db import get_db
        db = get_db()
        if not db:
            return "Sem conexão com Firestore para ler sinais do chat."

        limite_dt = datetime.now(timezone.utc) - timedelta(days=dias)
        docs = (
            db.collection("caminho_do_visitante")
            .order_by("ultima_atualizacao", direction="DESCENDING")
            .limit(80)
            .stream()
        )

        total_sessoes = 0
        sessoes_com_chat = 0
        sessoes_inscritas = 0
        mensagens_reais = []

        for doc in docs:
            d = doc.to_dict() or {}
            ts_str = d.get("ultima_atualizacao") or d.get("data_chegada")
            if ts_str:
                try:
                    dt = datetime.fromisoformat(str(ts_str).replace("Z", "+00:00"))
                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=timezone.utc)
                    if dt < limite_dt:
                        continue
                except Exception:
                    pass

            total_sessoes += 1
            funil = d.get("funil") or {}
            usuario = d.get("usuario") or {}
            if funil.get("fez_login_google") or funil.get("entrou_area_download") or usuario.get("email"):
                sessoes_inscritas += 1

            eventos = d.get("eventos") or []
            falas_sessao = []
            for ev in eventos:
                if ev.get("tipo") == "chatbot_option" and ev.get("escolha") == "mensagem_livre":
                    txt = str(ev.get("texto") or "").strip()
                    if len(txt) >= 5 and txt.lower() not in {"oi", "ola", "olá", "tudo bem", "bom dia", "boa tarde", "boa noite"}:
                        falas_sessao.append(txt[:180])

            if falas_sessao:
                sessoes_com_chat += 1
                mensagens_reais.extend(falas_sessao)

        if total_sessoes == 0:
            return "Sem sessões recentes no chat do site."

        resumo = (
            f"Nos últimos {dias} dias: {total_sessoes} visitantes no site | "
            f"{sessoes_com_chat} conversaram livremente com a IA | "
            f"{sessoes_inscritas} se inscreveram no e-book."
        )
        if mensagens_reais:
            amostra = "\n".join(f'  - "{m}"' for m in mensagens_reais[:max_mensagens])
            resumo += f"\nFalas reais digitadas pelos visitantes:\n{amostra}"
        else:
            resumo += "\nSem mensagens livres substantivas no período."
        return resumo
    except Exception as e:
        print(f"⚠️ Erro ao buscar sinais do chat de visitantes: {e}")
        return "Sem sinais recentes do chat disponíveis."


def buscar_historico_pdfs_recentes(limite=4):
    """
    Busca os últimos PDFs gerados em 'historico_pdfs' no Firebase.
    Usado para evitar repetir os mesmos temas e livros recentes.
    """
    try:
        from core.analytics.db import get_db
        db = get_db()
        if not db:
            return []
        docs = db.collection("historico_pdfs").order_by("semana", direction="DESCENDING").limit(limite).stream()
        return [doc.to_dict() for doc in docs]
    except Exception as e:
        print(f"⚠️ Erro ao buscar histórico de PDFs: {e}")
        return []

sys.path.insert(0, BOT_PATH)

# Mapeamento de temas para livros (espelhado do prompts.py do bot)
LIVROS_POR_TEMA = {
    "espiritualidade": {
        "nome_display": "Espiritualidade e Fé",
        "livros": ["Os Evangelhos", "Provérbios de Salomão", "O Homem Mais Inteligente da História"],
        "dor_central": "sentir que a vida perdeu o sentido e a conexão com algo maior"
    },
    "filosofia": {
        "nome_display": "Filosofia e Autoconhecimento",
        "livros": ["A Arte da Guerra", "O Vendedor de Sonhos"],
        "dor_central": "tentar agradar a todos enquanto se perde de si mesmo"
    },
    "psicologia": {
        "nome_display": "Psicologia e Comportamento Humano",
        "livros": ["Rápido e Devagar", "Blink", "Armadilhas da Mente"],
        "dor_central": "o cérebro que sabota e prefere o sofrimento conhecido à mudança"
    },
    "financas": {
        "nome_display": "Mentalidade Financeira",
        "livros": ["Pai Rico Pai Pobre", "Mais Esperto que o Diabo"],
        "dor_central": "trabalhar exausto sem nunca sentir que está chegando a algum lugar"
    },
    "liberdade": {
        "nome_display": "Liberdade e Coragem",
        "livros": ["O Vendedor de Sonhos", "O Poder da Ação", "Mais Esperto que o Diabo"],
        "dor_central": "adiar os próprios sonhos para construir a meta de outra pessoa"
    },
    "conexoes": {
        "nome_display": "Relacionamentos e IE",
        "livros": ["Como Fazer Amigos e Influenciar Pessoas", "A Arte da Persuasão"],
        "dor_central": "a solidão dentro de relacionamentos que já não se comunicam de verdade"
    },
    "superacao": {
        "nome_display": "Superação e Hábitos",
        "livros": ["O Poder do Hábito", "O Poder da Ação", "A Arte da Guerra"],
        "dor_central": "a voz interna que manda desistir toda vez que a mudança começa a doer"
    },
    "proposito": {
        "nome_display": "Propósito e Legado",
        "livros": ["Eclesiastes", "Provérbios de Salomão", "Mais Esperto que o Diabo"],
        "dor_central": "conquistar tudo materialmente mas sentir um vazio inexplicável por dentro"
    }
}

# Ciclo mensal de 4 semanas (arco lógico de transformação)
CICLO_MENSAL_SEMANAS = {
    1: {
        "nome_ciclo": "Semana 1 - Despertar",
        "pilares": "filosofia da liberdade, riqueza, crescimento e vontade de mudança",
        "temas_compativeis": ["liberdade", "financas", "filosofia"],
        "direcao_logica": (
            "Acordar o desejo genuíno de mudança. Mostrar que liberdade financeira e mental começam com "
            "decisão, responsabilidade própria e abandono da vida no automático."
        ),
    },
    2: {
        "nome_ciclo": "Semana 2 - Estrutura",
        "pilares": "metas, organização, propósito e direção",
        "temas_compativeis": ["proposito", "filosofia", "espiritualidade"],
        "direcao_logica": (
            "Transformar vontade em direção clara. Ensinar a definir metas reais, organizar prioridades e "
            "alinhar a rotina ao propósito, eliminando ruído e dispersão."
        ),
    },
    3: {
        "nome_ciclo": "Semana 3 - Execução",
        "pilares": "ação, movimento, disponibilidade e esforço de execução",
        "temas_compativeis": ["superacao", "psicologia", "conexoes"],
        "direcao_logica": (
            "Quebrar a hesitação e entrar em movimento consistente. Mostrar como vencer o atrito inicial, "
            "manter disponibilidade diária e sustentar o esforço de execução mesmo sem motivação."
        ),
    },
    4: {
        "nome_ciclo": "Semana 4 - Conquista",
        "pilares": "satisfação de objetivo concluído, como a ação traz mudanças e o que você pode fazer hoje",
        "temas_compativeis": ["superacao", "proposito", "liberdade", "financas"],
        "direcao_logica": (
            "Fechar o ciclo com evidência concreta de progresso. Celebrar a satisfação de concluir um objetivo, "
            "provar como a ação gera mudança real e entregar um passo imediato que o leitor pode fazer HOJE."
        ),
    },
}


def obter_semana_do_mes(data_ref=None) -> int:
    """
    Retorna a semana do mês (1 a 4):
    dias 1-7 -> 1 | dias 8-14 -> 2 | dias 15-21 -> 3 | dias 22-31 -> 4
    Funciona igual tanto no cron de domingo quanto em gerações manuais.
    """
    dt = data_ref or datetime.now(timezone.utc)
    dia = dt.day
    if dia <= 7:
        return 1
    if dia <= 14:
        return 2
    if dia <= 21:
        return 3
    return 4


def decidir_tema_da_semana(temas_recentes=None, semana_ciclo=None):
    """
    Escolhe o tema compatível com a semana do ciclo mensal (1 a 4).
    Aplica anti-repetição entre meses e usa o Analytics para priorizar a variação dentro do pilar da semana.
    """
    semana = semana_ciclo or obter_semana_do_mes()
    info_ciclo = CICLO_MENSAL_SEMANAS[semana]
    candidatos = list(info_ciclo["temas_compativeis"])
    temas_recentes = temas_recentes or []

    print(f"🧠 [Decisor] {info_ciclo['nome_ciclo']} — pilares: {info_ciclo['pilares']}")

    # Evita repetir o último tema usado na mesma faixa sempre que houver outra opção no pilar
    temas_disponiveis = [t for t in candidatos if t not in temas_recentes] or candidatos

    try:
        with open(RECOMENDACOES_PATH, "r", encoding="utf-8") as f:
            recomendacoes = json.load(f)

        distribuicao_temas = recomendacoes.get("peso_final_temas", {})
        pesos = [max(distribuicao_temas.get(t, 0.25), 0.05) for t in temas_disponiveis]
        tema_escolhido = random.choices(temas_disponiveis, weights=pesos, k=1)[0]
        print(f"✅ [Decisor] Tema escolhido para a {info_ciclo['nome_ciclo']}: {tema_escolhido} (candidatos: {temas_disponiveis})")

    except Exception as e:
        print(f"⚠️ Erro ao ler analytics: {e}. Escolhendo entre os temas da semana.")
        tema_escolhido = random.choice(temas_disponiveis)

    return tema_escolhido


def montar_briefing_completo():
    """
    Monta o briefing completo para o gerador de conteúdo:
    - Semana do mês (1 a 4) com arco lógico mensal
    - Tema e livro base compatíveis com anti-repetição entre meses
    - Contexto de tendências em tempo real (Olhos da Rede)
    - Dados de performance/interação do perfil (o que mais chamou atenção recentemente)
    """
    historico = buscar_historico_pdfs_recentes(limite=6)
    temas_recentes = [h.get("tema") or h.get("tema_chave") for h in historico if h.get("tema") or h.get("tema_chave")]
    livros_recentes = [h.get("livro_base") for h in historico if h.get("livro_base")]

    semana_ciclo = obter_semana_do_mes()
    info_ciclo = CICLO_MENSAL_SEMANAS[semana_ciclo]

    tema = decidir_tema_da_semana(temas_recentes=temas_recentes, semana_ciclo=semana_ciclo)
    dados_tema = LIVROS_POR_TEMA[tema]
    
    # Filtra os livros que não foram usados recentemente
    livros_disponiveis = [l for l in dados_tema["livros"] if l not in livros_recentes]
    if not livros_disponiveis:
        livros_disponiveis = dados_tema["livros"]

    livro_escolhido = random.choice(livros_disponiveis)

    print(f"📚 [Decisor] Livro base escolhido (anti-repetição aplicada): '{livro_escolhido}'")

    # Busca contexto de tendências nos Olhos da Rede
    contexto_mundo = ""
    try:
        from core.ai.olhos_da_rede import gerar_contexto_mundo_real
        contexto_mundo = gerar_contexto_mundo_real(dias=7, tema_especifico=dados_tema["nome_display"])
        print("🌍 [Decisor] Contexto da semana capturado com sucesso nos Olhos da Rede.")
    except Exception as e:
        print(f"⚠️ Não foi possível buscar tendências: {e}")
        contexto_mundo = "Sem contexto externo disponível nesta semana."

    # Extrai o que mais chamou atenção no perfil recentemente
    dados_performance_perfil = "Sem dados de performance recentes do perfil."
    try:
        if os.path.exists(RECOMENDACOES_PATH):
            with open(RECOMENDACOES_PATH, "r", encoding="utf-8") as f:
                recs = json.load(f)
            
            # Pega os ganchos com maior growth score
            ganchos = recs.get("ganchos_growth_score", {})
            ganchos_ordenados = sorted(ganchos.items(), key=lambda x: x[1], reverse=True)
            ganchos_str = "\n".join([f"  - {g[0]} (Score: {g[1]})" for g in ganchos_ordenados[:2]])
            
            # Pega os estilos/tons com melhor performance de retenção
            estilos = recs.get("peso_final_estilos", {})
            estilos_ordenados = sorted(estilos.items(), key=lambda x: x[1], reverse=True)
            estilos_str = "\n".join([f"  - {e[0][:120]}... (Peso: {e[1]})" for e in estilos_ordenados[:2]])
            
            dados_performance_perfil = (
                f"ESTILOS DE MAIOR RETENÇÃO NO PERFIL:\n{estilos_str}\n\n"
                f"GATILHOS DE MAIOR ENGAJAMENTO (GANCHOS):\n{ganchos_str}"
            )
    except Exception as e:
        print(f"⚠️ Erro ao extrair dados de performance para briefing do PDF: {e}")

    # Busca sinais reais das mensagens livres no chat do site (caminho_do_visitante)
    sinais_chat_visitantes = buscar_sinais_chat_visitantes(dias=14, max_mensagens=20)
    print("💬 [Decisor] Sinais do chat do site capturados para o briefing.")

    briefing = {
        "semana_ciclo": semana_ciclo,
        "nome_ciclo": info_ciclo["nome_ciclo"],
        "pilares_ciclo": info_ciclo["pilares"],
        "direcao_logica": info_ciclo["direcao_logica"],
        "tema_chave": tema,
        "nome_display": dados_tema["nome_display"],
        "livro_base": livro_escolhido,
        "dor_central": dados_tema["dor_central"],
        "contexto_semana": contexto_mundo,
        "dados_performance_perfil": dados_performance_perfil,
        "sinais_chat_visitantes": sinais_chat_visitantes,
    }

    print(f"\n📋 BRIEFING DA SEMANA:")
    print(f"   Ciclo: {briefing['nome_ciclo']} ({semana_ciclo}/4)")
    print(f"   Foco:  {briefing['pilares_ciclo']}")
    print(f"   Tema:  {briefing['nome_display']}")
    print(f"   Livro: {briefing['livro_base']}")
    print(f"   Dor:   {briefing['dor_central']}")

    return briefing
