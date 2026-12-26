import os
import sys
import json
import requests
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

# Garante que importações da raiz do projeto funcionem
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(ROOT_DIR)

from core.publisher.email_notifier import enviar_email_notificacao

try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

load_dotenv()

IG_ACCESS_TOKEN = os.getenv("IG_ACCESS_TOKEN")
IG_ACCOUNT_ID = os.getenv("IG_ACCOUNT_ID")
METRICAS_CONSOLIDADAS_FILE = "core/analytics/dados/metricas_consolidadas.json"
RECOMENDACOES_FILE = "core/analytics/dados/recomendacoes.json"


def obter_id_conta_instagram():
    """Tenta descobrir o ID da conta do Instagram se não estiver configurado."""
    global IG_ACCOUNT_ID
    if IG_ACCOUNT_ID:
        return IG_ACCOUNT_ID
    if not IG_ACCESS_TOKEN:
        return None
    try:
        url_pages = f"https://graph.facebook.com/v19.0/me/accounts?access_token={IG_ACCESS_TOKEN}"
        res = requests.get(url_pages, timeout=15)
        if res.status_code == 200:
            for page in res.json().get("data", []):
                url_ig = f"https://graph.facebook.com/v19.0/{page.get('id')}?fields=instagram_business_account&access_token={IG_ACCESS_TOKEN}"
                res_ig = requests.get(url_ig, timeout=15)
                if res_ig.status_code == 200:
                    ig_id = res_ig.json().get("instagram_business_account", {}).get("id")
                    if ig_id:
                        IG_ACCOUNT_ID = ig_id
                        return ig_id
    except Exception as e:
        print(f"⚠️ Erro ao descobrir conta do Instagram: {e}")
    return None


def obter_metricas_instagram(ig_id):
    if not ig_id or not IG_ACCESS_TOKEN:
        return None
    try:
        url = f"https://graph.facebook.com/v19.0/{ig_id}?fields=followers_count,media_count,name,username&access_token={IG_ACCESS_TOKEN}"
        res = requests.get(url, timeout=15)
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print(f"⚠️ Erro ao buscar métricas da Meta API: {e}")
    return None


def _carregar_leads_semana():
    """Lê leads capturados nos últimos 7 dias e total acumulado com segmentação."""
    resumo = {"total_geral": 0, "na_semana": 0, "areas": {}, "dores": {}}
    try:
        from core.analytics.db import get_db
        db = get_db()
        if not db:
            return resumo

        agora = datetime.now(timezone.utc)
        limite = agora - timedelta(days=7)

        for doc in db.collection("leads").stream():
            d = doc.to_dict() or {}
            resumo["total_geral"] += 1

            ts = d.get("data_captura") or d.get("timestamp") or d.get("created_at")
            dt = None
            if hasattr(ts, "timestamp"):
                dt = datetime.fromtimestamp(ts.timestamp(), tz=timezone.utc)
            elif isinstance(ts, str):
                try:
                    dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=timezone.utc)
                except Exception:
                    dt = None

            if dt and dt >= limite:
                resumo["na_semana"] += 1

            area = d.get("area_relacionamento")
            if area:
                resumo["areas"][area] = resumo["areas"].get(area, 0) + 1
            dor = d.get("dor_label") or d.get("dor_principal")
            if dor:
                resumo["dores"][dor] = resumo["dores"].get(dor, 0) + 1
    except Exception as e:
        print(f"⚠️ Erro ao ler leads no Firestore: {e}")
    return resumo


def _carregar_posts_semana():
    """Carrega posts dos últimos 7 dias de metricas_consolidadas.json (ou Firestore)."""
    dados = {}
    if os.path.exists(METRICAS_CONSOLIDADAS_FILE):
        try:
            with open(METRICAS_CONSOLIDADAS_FILE, "r", encoding="utf-8") as f:
                dados = json.load(f)
        except Exception:
            dados = {}

    if not dados.get("posts"):
        try:
            from core.analytics.db import get_db
            db = get_db()
            if db:
                posts_fb = {}
                for doc in db.collection("metricas_posts").stream():
                    posts_fb[doc.id] = doc.to_dict()
                dados = {"posts": posts_fb}
        except Exception:
            pass

    posts_semana = []
    limite = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=7)
    for pid, item in (dados.get("posts") or {}).items():
        info = item.get("info_post", {})
        mets = item.get("metricas", {})
        data_str = info.get("data", "")
        if not data_str:
            continue
        try:
            dt = datetime.strptime(data_str[:19], "%Y-%m-%d %H:%M:%S")
        except Exception:
            continue
        if dt < limite:
            continue

        posts_semana.append({
            "post_id": pid,
            "data": data_str,
            "tipo": info.get("tipo", "post"),
            "tema": info.get("tema", "—"),
            "views": mets.get("views", mets.get("plays", mets.get("reach", 0))) or 0,
            "likes": mets.get("likes", 0) or 0,
            "comments": mets.get("comments", 0) or 0,
            "shares": mets.get("shares", 0) or 0,
            "saved": mets.get("saved", 0) or 0,
            "profile_visits": mets.get("profile_visits", 0) or 0,
            "permalink": mets.get("permalink", ""),
        })
    return posts_semana


def _carregar_recomendacoes():
    if os.path.exists(RECOMENDACOES_FILE):
        try:
            with open(RECOMENDACOES_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def gerar_e_enviar_relatorio():
    print("📋 Gerando relatório semanal executivo (@codigodasabedoria.8)...")
    ig_id = obter_id_conta_instagram()
    ig_info = obter_metricas_instagram(ig_id)
    leads = _carregar_leads_semana()
    posts = _carregar_posts_semana()
    recs = _carregar_recomendacoes()

    from core.analytics.decisor_aprendizado import verificar_trava_15_dias
    ap = recs.get("aprendizado_autonomo", {})
    trava = ap.get("trava_15d") or verificar_trava_15_dias()

    corpo = []
    corpo.append("📊 RELATÓRIO SEMANAL EXECUTIVO — CÓDIGO DA SABEDORIA")
    corpo.append("=" * 52)

    # ── BLOCO 1: FUNIL E LEADS ──────────────────────────────────────────
    corpo.append("\n1) FUNIL & LEADS DA SEMANA")
    corpo.append("-" * 52)
    if ig_info:
        corpo.append(f"• Conta: @{ig_info.get('username')} | Seguidores atuais: {ig_info.get('followers_count', 0):,}")

    total_views = sum(p["views"] for p in posts)
    total_comments = sum(p["comments"] for p in posts)
    total_visitas = sum(p["profile_visits"] for p in posts)
    total_shares = sum(p["shares"] for p in posts)
    corpo.append(f"• Posts analisados (7d): {len(posts)} | Views: {total_views:,} | Visitas perfil: {total_visitas:,}")
    corpo.append(f"• Comentários (7d): {total_comments:,} | Compartilhamentos (7d): {total_shares:,}")
    corpo.append(f"• Leads capturados (7d): {leads['na_semana']} | Total acumulado no banco: {leads['total_geral']}")

    if leads["areas"]:
        soma_a = sum(leads["areas"].values())
        dist_a = " | ".join(
            f"{k.upper()}: {round(v / soma_a * 100)}%"
            for k, v in sorted(leads["areas"].items(), key=lambda x: x[1], reverse=True)
        )
        corpo.append(f"• Área escolhida no site: {dist_a}")
    if leads["dores"]:
        top_dor = max(leads["dores"].items(), key=lambda x: x[1])
        corpo.append(f"• Dor #1 relatada pelos leads: {top_dor[0]} ({top_dor[1]}x)")

    # ── BLOCO 2: CÉREBRO AUTÔNOMO (TRAVA 15D + 70/20/10) ────────────────
    corpo.append("\n2) STATUS DO CÉREBRO AUTÔNOMO")
    corpo.append("-" * 52)
    if trava.get("destravado_efetivo"):
        corpo.append(f"• Modo: ATIVO 70/20/10 ({trava.get('posts_maturados_janela', 0)} posts maturados na janela)")
    else:
        corpo.append(
            f"• Modo: COLETA PURA (Trava 15 dias — Dia {trava.get('dias_passados', 0)}/15, "
            f"faltam {trava.get('dias_restantes', 15)}d | Maturados: {trava.get('posts_maturados_janela', 0)})"
        )

    rankings = ap.get("rankings_genoma", {})
    labels_dim = [
        ("temas", "Melhor Tema"),
        ("musicas", "Melhor Música"),
        ("queries_video", "Melhor Cena/Query"),
        ("animacoes", "Melhor Animação"),
    ]
    for dim, label in labels_dim:
        rank_dim = rankings.get(dim, {})
        if rank_dim:
            campeao = next(iter(rank_dim.items()))
            corpo.append(f"• {label}: {campeao[0]} (score {campeao[1]['score']:.4f} em {campeao[1]['count']}x)")

    quarentenas = [f"{dim}: {', '.join(itens)}" for dim, itens in ap.get("quarentena", {}).items() if itens]
    if quarentenas:
        corpo.append(f"• Em quarentena automática: {' | '.join(quarentenas)}")

    # ── BLOCO 3: O QUE FUNCIONOU VS. O QUE FALHOU ──────────────────────
    corpo.append("\n3) O QUE FUNCIONOU VS. O QUE FALHOU (IA ESTRATEGISTA)")
    corpo.append("-" * 52)
    if recs.get("padroes_campeoes"):
        corpo.append(f"• Padrões campeões: {recs['padroes_campeoes']}")
    if recs.get("regras_evitar"):
        corpo.append("• Erros a evitar (baseados nos 3 piores posts):")
        for r in recs["regras_evitar"][:3]:
            corpo.append(f"   - {r}")
    if recs.get("aviso_estrategico"):
        corpo.append(f"• Aviso estratégico: {recs['aviso_estrategico']}")
    if not (recs.get("padroes_campeoes") or recs.get("regras_evitar") or recs.get("aviso_estrategico")):
        corpo.append("• Aguardando fechamento semanal com dados do novo nicho.")

    # ── BLOCO 4: TOP 3 POSTS POR FUNÇÃO REAL ────────────────────────────
    corpo.append("\n4) TOP 3 POSTS DA SEMANA POR RESULTADO")
    corpo.append("-" * 52)
    if posts:
        top_visita = max(posts, key=lambda x: x["profile_visits"])
        top_coment = max(posts, key=lambda x: x["comments"])
        top_vinculo = max(posts, key=lambda x: x["shares"] + x["saved"])

        destaques = [
            ("Descoberta (Visitas ao Perfil)", top_visita, f"{top_visita['profile_visits']} visitas | {top_visita['views']} views"),
            ("Captura (Comentários)", top_coment, f"{top_coment['comments']} comentários | {top_coment['views']} views"),
            ("Vínculo (Shares + Saves)", top_vinculo, f"{top_vinculo['shares']} shares + {top_vinculo['saved']} saves"),
        ]
        for titulo, p, resumo_m in destaques:
            corpo.append(f"• {titulo}: [{p['tipo']}] {p['tema']} — {resumo_m}")
            if p.get("permalink"):
                corpo.append(f"  Link: {p['permalink']}")
    else:
        corpo.append("• Nenhum post com métricas nos últimos 7 dias.")

    corpo.append("\n" + "=" * 52)
    mensagem_final = "\n".join(corpo)
    print(mensagem_final)

    enviar_email_notificacao(
        assunto="📊 Relatório Semanal — Funil, Leads e Cérebro (@codigodasabedoria.8)",
        mensagem=mensagem_final,
    )


if __name__ == "__main__":
    gerar_e_enviar_relatorio()
