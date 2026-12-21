"""
disparar_email_semanal.py — Disparo semanal automático do e-book para os leads inscritos.

Reutiliza as mesmas URLs ativas do Google Apps Script usadas no cadastro da landing page.
Evita duplicidade gravando `ultimo_pdf_enviado` em cada documento da coleção `leads`.

Uso:
    python gerador_pdf/disparar_email_semanal.py
    python gerador_pdf/disparar_email_semanal.py --dry-run
    python gerador_pdf/disparar_email_semanal.py --dry-run --limit 5
"""

import os
import sys
import time
import io
import requests
from datetime import datetime, timezone

# Garante UTF-8 no Windows
if hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BOT_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BOT_PATH)

from dotenv import load_dotenv
load_dotenv(os.path.join(BOT_PATH, ".env"))

from firebase_admin import firestore
from core.analytics.db import get_db

# Mesmas URLs ativas do Google Apps Script usadas em codigodasabedoria-master/js/script.js
GAS_URLS = [
    "https://script.google.com/macros/s/AKfycbzOGmpcuiiQHBlwHkj4wYokY_QTgaEIt5DrbjXZORAWSs42leAt3IyEtjCT0WHKuwhu/exec",
    "https://script.google.com/macros/s/AKfycbyulwxIa_84L6_0QKGWO3-JJofa_JWVAiSlk1TVle56ZzgWgSSWw49pqGh_X-TZp4CY/exec",
]

DELAY_ENTRE_ENVIOS_SEG = 1.2


def obter_campanha_ativa(db) -> tuple[str | None, dict | None]:
    """Retorna (doc_id, dados) da campanha mais recente em `campanhas`."""
    docs = (
        db.collection("campanhas")
        .order_by("criada_em", direction=firestore.Query.DESCENDING)
        .limit(1)
        .stream()
    )
    for doc in docs:
        return doc.id, doc.to_dict()
    return None, None


def enviar_via_gas(email: str, nome: str, link_pdf: str) -> bool:
    """Envia o e-mail usando as URLs ativas do Google Apps Script com retry e fallback."""
    payload = {
        "email": email,
        "name": nome or "Leitor",
        "link": link_pdf,
    }
    for url in GAS_URLS:
        for tentativa in range(1, 3):
            try:
                resp = requests.post(url, json=payload, timeout=20, allow_redirects=True)
                if 200 <= resp.status_code < 400:
                    return True
                print(f"   ⚠️ GAS HTTP {resp.status_code} (tentativa {tentativa}) para {email}")
            except Exception as exc:
                print(f"   ⚠️ Erro ao chamar GAS (tentativa {tentativa}) para {email}: {exc}")
            if tentativa < 2:
                time.sleep(1.5)
    return False


def disparar_para_inscritos(dry_run: bool = False, limite: int | None = None) -> dict:
    stats = {
        "campanha_id": None,
        "total_lidos": 0,
        "elegiveis": 0,
        "enviados": 0,
        "pulados_duplicado": 0,
        "pulados_inativo": 0,
        "falhas": 0,
    }

    db = get_db()
    if db is None:
        print("❌ [Email Semanal] Firestore indisponível. Abortando.")
        return stats

    campanha_id, campanha = obter_campanha_ativa(db)
    if not campanha_id or not campanha:
        print("❌ [Email Semanal] Nenhuma campanha ativa encontrada em `campanhas`. Abortando.")
        return stats

    titulo = campanha.get("titulo", "Edição da Semana")
    pdf_url = campanha.get("pdf_url", "")
    if not pdf_url or pdf_url == "#":
        print(f"❌ [Email Semanal] Campanha '{titulo}' ({campanha_id}) sem pdf_url válido. Abortando.")
        return stats

    stats["campanha_id"] = campanha_id
    print(f"📬 [Email Semanal] Campanha ativa: '{titulo}' (id={campanha_id})")
    if dry_run:
        print("   ⚠️ MODO DRY-RUN: nenhum e-mail real será disparado e nenhum lead será atualizado.")

    leads_docs = list(db.collection("leads").stream())
    stats["total_lidos"] = len(leads_docs)
    emails_vistos = set()

    for lead_doc in leads_docs:
        dados = lead_doc.to_dict() or {}
        email = (dados.get("email") or "").strip().lower()
        nome = (dados.get("nome") or "Leitor").strip()

        if not email or "@" not in email:
            continue

        # Evita mandar duas vezes se o mesmo e-mail tiver doc duplicado na coleção
        if email in emails_vistos:
            stats["pulados_duplicado"] += 1
            continue
        emails_vistos.add(email)

        if dados.get("assinante_semanal") is False:
            stats["pulados_inativo"] += 1
            continue

        if dados.get("ultimo_pdf_enviado") == campanha_id:
            stats["pulados_duplicado"] += 1
            continue

        if limite is not None and stats["elegiveis"] >= limite:
            break

        stats["elegiveis"] += 1

        if dry_run:
            print(f"   [DRY-RUN] Enviaria '{titulo}' -> {email} ({nome})")
            stats["enviados"] += 1
            continue

        ok = enviar_via_gas(email, nome, pdf_url)
        if ok:
            stats["enviados"] += 1
            lead_doc.reference.set(
                {
                    "ultimo_pdf_enviado": campanha_id,
                    "ultimo_envio_em": datetime.now(timezone.utc).isoformat(),
                    "assinante_semanal": True,
                },
                merge=True,
            )
            print(f"   ✅ Enviado: {email}")
        else:
            stats["falhas"] += 1
            print(f"   ❌ Falha: {email}")

        time.sleep(DELAY_ENTRE_ENVIOS_SEG)

    if not dry_run and stats["enviados"] > 0:
        try:
            agora_iso = datetime.now(timezone.utc).isoformat()
            db.collection("campanhas").document(campanha_id).set(
                {
                    "ultimo_disparo_em": agora_iso,
                    "total_enviados_disparo": firestore.Increment(stats["enviados"]),
                },
                merge=True,
            )
            print(f"📝 [Email Semanal] Registro de disparo salvo na campanha '{campanha_id}'.")
        except Exception as exc:
            print(f"⚠️ [Email Semanal] Não foi possível salvar data do disparo na campanha: {exc}")

    print(
        f"\n📊 [Email Semanal] Resumo: lidos={stats['total_lidos']} | "
        f"elegiveis={stats['elegiveis']} | enviados={stats['enviados']} | "
        f"pulados_dup={stats['pulados_duplicado']} | inativos={stats['pulados_inativo']} | "
        f"falhas={stats['falhas']}"
    )
    return stats


def _extrair_limite(argv: list[str]) -> int | None:
    if "--limit" in argv:
        idx = argv.index("--limit")
        if idx + 1 < len(argv):
            try:
                return max(1, int(argv[idx + 1]))
            except ValueError:
                pass
    return None


if __name__ == "__main__":
    is_dry_run = "--dry-run" in sys.argv
    max_envios = _extrair_limite(sys.argv)
    disparar_para_inscritos(dry_run=is_dry_run, limite=max_envios)
