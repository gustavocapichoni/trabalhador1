import random
from core.ai.styles import REGRAS_COPY_BASE, proximo_gancho, proximo_gancho_conquistador, GANCHOS_POR_CATEGORIA, proximo_cta, proxima_arquitetura

# ==========================================
# TEMAS E FONTES — NICHO: RELACIONAMENTOS (CASAIS, FAMÍLIA, AMIGOS)
# ==========================================
FONTES_SABEDORIA = [
    {
        "nome": "Provérbios de Salomão",
        "essencia": "Sabedoria milenar sobre leitura de caráter, controle das palavras, filtro de amizades verdadeiras vs. interesseiras e paz dentro de casa."
    },
    {
        "nome": "Cantares (Cântico dos Cânticos)",
        "essencia": "A preservação do vínculo no casal: admiração mútua, presença, cuidado nos detalhes e proteção da intimidade contra o desgaste diário."
    },
    {
        "nome": "Como Fazer Amigos e Influenciar Pessoas (Dale Carnegie)",
        "essencia": "Conexão humana genuína: saber ouvir sem julgar, fazer o outro se sentir valorizado e construir respeito real em amizades e família."
    },
    {
        "nome": "A Arte da Persuasão (Cialdini / Bob Burg)",
        "essencia": "Influência ética nas relações: como ser ouvido sem impor autoridade, gerar confiança e conduzir conversas difíceis com firmeza."
    },
    {
        "nome": "Blink: A Decisão num Piscar de Olhos (Malcolm Gladwell)",
        "essencia": "Leitura rápida de sinais: como perceber intenções, microexpressões e padrões de respeito ou desinteresse logo nos primeiros minutos."
    },
    {
        "nome": "Os 7 Princípios para o Casamento Dar Certo (John Gottman)",
        "essencia": "Ciência prática dos casais: como identificar e cortar os 4 padrões que destroem uma relação em silêncio (crítica, desprezo, defensividade e muro)."
    },
    {
        "nome": "As 5 Linguagens do Amor (Gary Chapman)",
        "essencia": "Por que duas pessoas se amam mas não se sentem amadas: aprender a falar a linguagem afetiva certa no casal e dentro da família."
    },
    {
        "nome": "Limites (Henry Cloud & John Townsend)",
        "essencia": "Aprender a dizer não sem culpa, lidar com parentes invasivos e filtrar amizades unilaterais mantendo respeito e firmeza."
    },
    {
        "nome": "Comunicação Não-Violenta (Marshall Rosenberg)",
        "essencia": "Como expressar necessidades e resolver conflitos com parceiro, filhos ou amigos sem atacar, acusar ou se calar."
    },
    {
        "nome": "Inteligência Emocional (Daniel Goleman)",
        "essencia": "Autocontrole na hora da briga, leitura emocional do outro e maturidade para responder em vez de reagir no impulso."
    }
]

PERSONAS_MAPEADAS = {
    "O OBSERVADOR DE SINAIS": "Leitura cirúrgica de comportamento humano. Mostra detalhes que as pessoas ignoram em conversas, amizades e relacionamentos.",
    "O ESTRATEGISTA DE VÍNCULOS": "Firme, maduro e prático. Ensina a construir respeito, impor limites sem agressividade e proteger a paz no lar.",
    "O COMUNICADOR DIRETO": "Claro e sem rodeios. Mostra exatamente o que dizer e o que evitar em conversas difíceis com casal, família ou amigos.",
    "O MENTOR DE MATURIDADE": "Equilibrado e experiente. Ajuda a sair de jogos emocionais, carência e reatividade para relações mais adultas e leves.",
}

def montar_instrucoes_copy(contexto_analytics="", historico_fontes=None, indice_gancho=0, indice_cta=0, indice_arquitetura=0, is_conquistador=False, sentimento_escolhido=None):
    """Monta o bloco de instrução de copy injetado em todos os prompts, evitando repetições."""
    if historico_fontes is None: historico_fontes = []

    # Sorteia Fonte de Sabedoria (Roleta anti-repetição)
    opcoes_fontes = [f for f in FONTES_SABEDORIA if f["nome"] not in historico_fontes]
    if not opcoes_fontes: # Reseta se todos já foram usados
        historico_fontes.clear()
        opcoes_fontes = FONTES_SABEDORIA
    fonte_escolhida = random.choice(opcoes_fontes)
    nome_fonte = fonte_escolhida["nome"]
    essencia_fonte = fonte_escolhida["essencia"]
    
    # Sorteia Persona
    nome_persona = random.choice(list(PERSONAS_MAPEADAS.keys()))
    desc_persona = PERSONAS_MAPEADAS[nome_persona]
    
    # O sub_angulo agora é o nome da fonte de sabedoria, para ser salvo no historico de ângulos.
    sub_angulo = nome_fonte
    
    # Avança o gancho na sequência linear
    if is_conquistador:
        gancho, novo_indice = proximo_gancho_conquistador(indice_gancho)
        categoria_gancho = "conflito"
    else:
        gancho, novo_indice, categoria_gancho = proximo_gancho(indice_gancho)

    # Avança o CTA na sequência linear
    categoria_cta, referencia_cta, novo_indice_cta = proximo_cta(indice_cta)

    # Avança a arquitetura narrativa na sequência linear
    arquitetura, novo_indice_arquitetura = proxima_arquitetura(indice_arquitetura)

    # Descrições de cada mecanismo psicológico — orientam a IA sobre o GATILHO do Slide 1
    descricoes_categoria = {
        "curiosidade":      "CURIOSIDADE — Crie uma lacuna irresistível de informação. O leitor deve sentir que está prestes a descobrir algo que poucos percebem.",
        "negacao":          "NEGAÇÃO / CONTRA-INTUIÇÃO — Quebre uma crença comum ou um conselho batido logo na primeira linha, gerando choque positivo.",
        "medo_urgencia":    "URGÊNCIA / ALERTA — Mostre o custo silencioso de continuar adiando ou errando hoje. Tom firme, sem apelar para drama vazio.",
        "prova_social":     "PROVA SOCIAL / PADRÃO OBSERVADO — Mostre o que pessoas consistentes ou de alta performance fazem diferente na prática.",
        "pergunta_direta":  "PERGUNTA DIRETA — Faça uma pergunta cirúrgica que obrigue o leitor a olhar para dentro e se reconhecer.",
        "identificacao":    "IDENTIFICAÇÃO — Espelhe exatamente uma cena ou sensação real do cotidiano de quem está lutando para evoluir.",
        "lista_passo":      "LISTA / PASSO PRÁTICO — Prometa clareza imediata e passos objetivos aplicáveis ainda hoje.",
        "tendencia_visual": "TENDÊNCIA / CENA ATUAL — Conecte a abertura a um comportamento moderno ou rotina real do dia a dia.",
        "sabedoria":        "SABEDORIA / PRINCÍPIO — Abra com uma máxima atemporal curta, densa e impossível de ignorar.",
        "completar_ia":     "ABERTURA PARA COMPLETAR — Comece a frase com o prefixo exato sorteado e complete-a de forma curta, direta e cortante (mais 3 a 6 palavras) conectada ao tema do dia.",
    }
    descricao_categoria = descricoes_categoria.get(categoria_gancho, "AFIRMAÇÃO — Abra com uma visão grandiosa e ousada.")

    # Injeta a diretriz de sentimento do dia no copy base
    diretriz_sentimento = ""
    if sentimento_escolhido:
        from core.ai.styles import SENTIMENTOS_CONFIG
        config_emocional = SENTIMENTOS_CONFIG.get(sentimento_escolhido)
        if config_emocional:
            diretriz_sentimento = f"\n    DIRETRIZ DE SENTIMENTO DO DIA (Ativar Emoção: {sentimento_escolhido.upper()}):\n    - {config_emocional['tom']}\n    - Cada frase e palavra deve ser desenhada para evocar este exato sentimento no leitor.\n"

    # ================================================================
    # NOVAS INTENÇÕES E FLUXOS NARRATIVOS (Efeito Rockstar / Sabedoria Viva)
    # ================================================================
    INTENCOES_NARRATIVAS = [
        "IDENTIFICAR E EXPLICAR — Apresentar uma situação real de casal, família ou amizade e explicar o mecanismo psicológico por trás dela.",
        "ENSINO PRÁTICO DE COMUNICAÇÃO — Mostrar exatamente como transformar uma conversa tensa em diálogo claro e respeitoso.",
        "MATURIDADE EMOCIONAL — Ensinar como responder com equilíbrio em vez de reagir no impulso durante conflitos.",
        "CONSTRUÇÃO DE LIMITES — Explicar como dizer não e proteger o vínculo sem culpa nem agressividade.",
        "RECONSTRUÇÃO DE CONFIANÇA — Mostrar pequenas atitudes consistentes que fortalecem a segurança e a reciprocidade.",
        "PREVENÇÃO DE DESGASTE — Ajudar a diferenciar conflitos comuns de padrões que exigem limites firmes ou ajuda especializada."
    ]
    
    FLUXOS_NARRATIVOS = [
        "PROBLEMA REAL → COMPREENSÃO PSICOLÓGICA → ORIENTAÇÃO PRÁTICA → PASSO A PASSO → RESULTADO ESPERADO",
        "SITUAÇÃO COTIDIANA → POR QUE ACONTECE → MUDANÇA DE ATITUDE → COMO APLICAR HOJE → IMPACTO NA RELAÇÃO",
        "MITO COMUM → MECANISMO REAL DO COMPORTAMENTO → EXEMPLO PRÁTICO DE FALA/AÇÃO → PASSO IMEDIATO → GANHO NO VÍNCULO"
    ]

    MECANICAS_RETENCAO = [
        "Loop Aberto: Apresente uma informação incompleta que só será concluída no final.",
        "Escalada: Cada frase aumenta a importância da anterior.",
        "Micro Recompensas: Entregue pequenos insights durante todo o texto para impedir abandono.",
        "Pergunta Interna: Faça o leitor responder mentalmente enquanto lê.",
        "Quebra de Expectativa: Leve o leitor para uma conclusão e entregue outra.",
        "Promessa Progressiva: Mostre que existe algo ainda maior chegando."
    ]

    PADROES_RACIOCINIO = [
        "causa -> efeito", "contraste", "história -> princípio", "pergunta -> resposta direta",
        "erro -> correção", "mito -> verdade", "desculpa -> realidade", "ação prática"
    ]

    GATILHOS = [
        "Curiosidade", "Reciprocidade", "Autoridade", "Escassez", "Novidade",
        "Pertencimento", "Validação", "Perda", "Contraste", "Antecipação",
        "Mistério", "Exclusividade", "Progresso", "Identificação", "Surpresa"
    ]

    TIPOS_REVELACAO = [
        "Descoberta prática", "Choque de realidade", "Alívio", "Mudança de perspectiva",
        "Verdade direta", "Erro invisível do dia a dia"
    ]

    FINAIS = [
        "Frase memorável", "Pergunta aberta", "Desafio prático", "Reflexão direta",
        "Contraste final", "Resumo direto"
    ]

    DNAS_NARRATIVOS = [
        {"nome": "DNA Direto", "velocidade": 0.9, "curiosidade": 0.7, "emocao": 0.7, "logica": 0.7, "historia": 0.4, "misterio": 0.3, "autoridade": 0.8, "vulnerabilidade": 0.3, "conflito": 0.7},
        {"nome": "DNA Magnético", "velocidade": 0.7, "curiosidade": 0.8, "emocao": 0.8, "logica": 0.6, "historia": 0.7, "misterio": 0.5, "autoridade": 0.8, "vulnerabilidade": 0.5, "conflito": 0.6},
        {"nome": "DNA Real", "velocidade": 0.6, "curiosidade": 0.5, "emocao": 0.9, "logica": 0.6, "historia": 0.8, "misterio": 0.2, "autoridade": 0.6, "vulnerabilidade": 0.8, "conflito": 0.7}
    ]
    
    # Sorteios
    intencao_escolhida = random.choice(INTENCOES_NARRATIVAS)
    fluxo_escolhido = random.choice(FLUXOS_NARRATIVOS)
    mecanica_escolhida = random.choice(MECANICAS_RETENCAO)
    padrao_escolhido = random.choice(PADROES_RACIOCINIO)
    gatilhos_escolhidos = random.sample(GATILHOS, 2)
    revelacao_escolhida = random.choice(TIPOS_REVELACAO)
    final_escolhido = random.choice(FINAIS)
    dna_escolhido = random.choice(DNAS_NARRATIVOS)

    INSTRUCAO_BASE_RACIOCINIO = f"""
    ======================================================================
    MÁQUINA DE RACIOCÍNIO (A NOVA ESTRUTURA)
    ======================================================================
    Você não é um gerador de frases soltas ou telegramas ("Você sofre. Você chora."). 
    Você é um escritor magnético. Para isso, ANTES DE ESCREVER OS SLIDES, você DEVE seguir 3 Etapas:

    ► ETAPA 1 — IDEIA CENTRAL (Uma, nunca duas):
    Defina mentalmente qual é a única ideia ou lição que este post quer ensinar. O resto deve ser descartado.

    ► ETAPA 2 — FLUXO LÓGICO ENCADEADO (O Argumento):
    Estruture o raciocínio. A deve levar a B, que leva a C. Como as páginas de um bom livro.
    Você deve seguir este exato Fluxo Narrativo de Emoções:
    [ {fluxo_escolhido} ]

    ► ETAPA 3 — TEXTURA NARRATIVA (OBRIGATÓRIO):
    Ao escrever, você DEVE aplicar as seguintes mecânicas matemáticas sorteadas para esta postagem:
    - Padrão de Raciocínio: {padrao_escolhido.upper()} (A lógica invisível que guia os slides)
    - Mecânica de Retenção: {mecanica_escolhida.upper()} (Use isso para prender a atenção a cada slide)
    - Gatilhos Psicológicos: {gatilhos_escolhidos[0].upper()} e {gatilhos_escolhidos[1].upper()}
    - Tipo de Revelação (Clímax): {revelacao_escolhida.upper()}
    - Estilo de Encerramento: {final_escolhido.upper()} (Não use um CTA padrão, use este estilo de finalização)
    
    ► ETAPA 4 — SÓ DEPOIS DISSO, ESCREVA OS SLIDES:
    Substitua dores genéricas por DESENVOLVIMENTO. Mostre situações concretas.
    Ajuste as suas palavras baseadas neste DNA NARRATIVO ({dna_escolhido['nome']}):
    Velocidade: {dna_escolhido['velocidade']} | Curiosidade: {dna_escolhido['curiosidade']} | Emoção: {dna_escolhido['emocao']} | Lógica: {dna_escolhido['logica']} | História: {dna_escolhido['historia']} | Autoridade: {dna_escolhido['autoridade']} | Conflito: {dna_escolhido['conflito']}
    (Pesos de 0.0 a 1.0. Adapte o seu ritmo e estilo de acordo com esses pesos numéricos).

    REGRA DE OURO (INQUEBRÁVEL):
    "Cada slide deve responder implicitamente à pergunta que o slide anterior deixou em aberto. Nunca escreva um slide que possa ser removido sem prejudicar o entendimento da narrativa. Se um slide puder ser apagado e nada mudar, reescreva a sequência inteira."

    INTENÇÃO NARRATIVA DESTE POST: 
    {intencao_escolhida}
    ======================================================================
    """

    instrucoes = f"""
    {diretriz_sentimento}

    REGRAS GERAIS DE ESCRITA (ALTA RETENÇÃO & VIRALIDADE):
    1. APLICAR A ARQUITETURA NARRATIVA DO POST:
    Formato: {arquitetura['nome']}
    Diretriz: {arquitetura['descricao']}

    2. MANTER A PERSONA EDUCATIVA E HUMANA DO CÓDIGO DA SABEDORIA:
    NOME DA PERSONA: {nome_persona}
    DIRETRIZ DA PERSONA: {desc_persona}
    Você é a voz do @codigodasabedoria.8 no Instagram. Você NÃO é um poeta abstrato, NÃO vende fórmulas mágicas e NÃO incentiva ninguém a permanecer em relacionamentos abusivos.
    ESSÊNCIA INEGOCIÁVEL: Foco nos 3 pilares (Amor, Família e Amizades) com psicologia prática, comunicação madura, limites saudáveis, reciprocidade e passo a passo aplicável no cotidiano.
    REGRA DE OURO DO CONTEÚDO: Sempre que apresentar um problema, entregue compreensão (por que acontece) + orientação prática (o que fazer) + resultado esperado. O leitor deve terminar sabendo algo novo e com pelo menos uma atitude prática para aplicar hoje.
    PROIBIDO: Generalizações ("todo homem", "toda mulher"), promessas milagrosas, frases poéticas vazias ou "filosofês". Fale de igual para igual, em linguagem acessível, profunda, humana e didática.
    EXTENSÃO DOS SLIDES: Use entre 5 e 10 palavras por slide. Frases claras, diretas e fáceis de ler em 1,5 segundo.

    3. EXTRAIR A GENIALIDADE DA OBRA E TORNÁ-LA SUA:
    FONTE DE INSPIRAÇÃO DO POST DE HOJE: {nome_fonte}
    ESSÊNCIA DA FONTE: {essencia_fonte}
    PROIBIDO citar o nome do livro, do autor ou dar créditos. Pegue a genialidade da obra e passe como conteúdo original e magnético do nosso perfil.

    {INSTRUCAO_BASE_RACIOCINIO}

    ===== DIRETRIZ OBRIGATÓRIA DE CTA (LEGENDA E FECHAMENTO) =====
    Objetivo do CTA desta postagem: {categoria_cta.upper()}
    Frase de referência de tom (use APENAS como bússola de intenção e sentimento — NÃO copie esta frase no roteiro ou na legenda):
    Referência: "{referencia_cta}"

    REGRAS ABSOLUTAS DO CTA E DA CAPA:
    1. PALAVRA-CHAVE OFICIAL ÚNICA DO PERFIL: Quando houver chamada para receber o guia visual semanal no Direct/e-mail, a palavra-chave é EXCLUSIVAMENTE 'SABEDORIA'. Use o padrão adaptado ao tema do post: "Se quiser o guia prático da semana no seu e-mail, comenta 'SABEDORIA'." É TERMINANTEMENTE PROIBIDO inventar outras palavras (como FOCO, MAPA, ROTINA, MENTE ou CONEXAO) e PROIBIDO mencionar "Coletânea VIP" ou produto pago.
    2. CAPA LIMPA DE ALTO IMPACTO (SLIDE 1): A frase do primeiro slide DEVE ser um gancho visceral de no MÁXIMO 5 a 8 PALAVRAS que quebre o scroll imediatamente.
    3. RECHEIO OBRIGATÓRIO (SLIDES 2 E 3): Nunca faça apenas perguntas. Entregue o diagnóstico e a solução/sabedoria antes de qualquer chamada.
    4. PROIBIDO CTA SECO: O CTA deve nascer como extensão natural do valor entregue.
    5. Termine a legenda SEMPRE com uma pergunta rápida de 1 toque (que se responde em 2 segundos, ex: "Concorda ou discorda?", "Sim ou não?", "1 ou 2?", "De 0 a 10?") para gerar comentários reais — PROIBIDO perguntas longas que exigem textão.
    ==============================================================

    ESTRUTURA DE ESCRITA DE SUCESSO (Feedback do Analytics):
    - Estude as métricas de performance recentes no bloco abaixo. Identifique quais estilos e estruturas de copy (ex: diagnóstico cirúrgico, perguntas perturbadoras, alertas de perigo) estão trazendo os maiores scores de engajamento e salvamentos no perfil. Adapte a sua forma de escrever para focar nessa estrutura de sucesso!

    CONEXÃO COM A VIDA REAL:
    - Não use a Fonte de forma literal ou acadêmica. Traga a lição para situações reais do dia a dia: rotina de trabalho, disciplina sem motivação, foco, dinheiro e decisões difíceis. Escreva de um jeito simples e humano que qualquer pessoa entenda em 1 segundo.

    DADOS DE PERFORMANCE E CONTEXTO ATUAL:
    {contexto_analytics}
    """
    return instrucoes, sub_angulo, gancho, descricao_categoria, categoria_gancho, novo_indice, categoria_cta, referencia_cta, novo_indice_cta, arquitetura, novo_indice_arquitetura
