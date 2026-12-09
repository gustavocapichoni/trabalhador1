import random
from core.ai.styles import REGRAS_COPY_BASE, proximo_gancho, proximo_gancho_conquistador, GANCHOS_POR_CATEGORIA, proximo_cta, proxima_arquitetura

# ==========================================
# TEMAS E SUB-ÂNGULOS APROFUNDADOS
# ==========================================
FONTES_SABEDORIA = [
    {
        "nome": "O Poder do Hábito (Charles Duhigg)",
        "essencia": "A quebra de padrões automáticos. Como criar rotinas de campeões e dominar a execução impecável no dia a dia."
    },
    {
        "nome": "Blink (Malcolm Gladwell)",
        "essencia": "O poder do instinto e da decisão rápida. Como pessoas de alto nível tomam decisões precisas em milissegundos confiando na própria mente."
    },
    {
        "nome": "Pai Rico, Pai Pobre (Robert Kiyosaki)",
        "essencia": "A mentalidade de dono e investidor. Como o dinheiro trabalha para quem tem coragem e visão, e como a maioria foge do risco para viver no aperto."
    },
    {
        "nome": "Mais Esperto que o Diabo (Napoleon Hill)",
        "essencia": "A fuga do ritmo hipnótico e da alienação. Como assumir o controle absoluto do próprio destino e rejeitar a mediocridade das massas."
    },
    {
        "nome": "O Poder da Ação (Paulo Vieira)",
        "essencia": "Acorda para a vida que você merece. A responsabilidade inegociável de sair da passividade e executar com intensidade agora."
    },
    {
        "nome": "Provérbios de Salomão",
        "essencia": "A sabedoria milenar do homem mais rico e sábio. Princípios eternos de riqueza, prudência, domínio próprio e excelência."
    },
    {
        "nome": "Malcolm X / Nelson Mandela",
        "essencia": "O poder da autodeterminação, liderança implacável e a coragem de não aceitar a realidade imposta pelo sistema."
    },
    {
        "nome": "Marianne Williamson",
        "essencia": "Nosso maior medo é a nossa própria luz. O poder brilhante e magnífico que existe dentro de nós. Parar de se encolher para agradar os outros."
    },
    {
        "nome": "A Arte da Guerra (Sun Tzu)",
        "essencia": "O planejamento frio e a execução tática cirúrgica. Vencer antes mesmo de entrar no campo de batalha."
    },
    {
        "nome": "Meditações (Marco Aurélio)",
        "essencia": "O estoicismo dos imperadores. Imunidade emocional inabalável diante do caos, paz de espírito e domínio absoluto da mente."
    },
    {
        "nome": "Hábitos Atômicos (James Clear)",
        "essencia": "A ciência dos micro-avanços. Como melhorar 1% todos os dias cria um abismo intransponível entre você e a concorrência."
    },
    {
        "nome": "Trabalho Focado (Cal Newport)",
        "essencia": "O hiperfoco estratégico. Como produzir resultados extraordinários em um mundo viciado em distrações e superficialidade."
    },
    {
        "nome": "Essencialismo (Greg McKeown)",
        "essencia": "A busca disciplinada por menos. Eliminar o desnecessário para investir energia máxima apenas no que realmente move a agulha."
    },
    {
        "nome": "Princípios (Ray Dalio)",
        "essencia": "Tomada de decisão fria e hiper-realista. Aceitar a realidade como ela é e construir sistemas infalíveis de execução."
    },
    {
        "nome": "Os Segredos da Mente Milionária (T. Harv Eker)",
        "essencia": "A reprogramação dos arquivos mentais sobre riqueza. Como quebrar crenças limitantes sobre dinheiro e faturamento."
    },
    {
        "nome": "Consistência Diária",
        "essencia": "A consistência bate o talento todos os dias. Fazer o básico bem feito mesmo sem vontade, sem esperar condições perfeitas."
    },
    {
        "nome": "Disciplina Silenciosa",
        "essencia": "Fazer no escuro o que vai te destacar no claro. Construir resultado em silêncio sem buscar aplauso imediato."
    },
    {
        "nome": "Foco e Corte de Distrações",
        "essencia": "Cortar o que rouba sua atenção para proteger o que realmente importa na sua rotina e nos seus objetivos."
    },
    {
        "nome": "Liberdade com Responsabilidade",
        "essencia": "Liberdade real não é fazer tudo o que dá na telha — é ter controle das próprias escolhas e assumir o preço delas."
    },
    {
        "nome": "Coragem para Começar Imperfeito",
        "essencia": "Quem espera a hora certa nunca sai do lugar. A clareza só vem depois que você dá o primeiro passo."
    },
    {
        "nome": "Família e Legado",
        "essencia": "O sucesso só tem valor quando protege e honra quem caminha com você. Construir com raiz, lealdade e presença."
    },
    {
        "nome": "Princípio da Ação Real",
        "essencia": "Ideia sem execução não muda nada. O que separa quem avança de quem só planeja é o que você faz hoje."
    }
]

PERSONAS_MAPEADAS = {
    "O LÍDER CARISMÁTICO": "Tom de quem puxa a multidão. Fala sobre ambição, aproveitar a vida como se não houvesse amanhã, viver em êxtase e conquistar o topo. Eletrizante, apaixonado, contagiante.",
    "O VISIONÁRIO": "Comunicações que inspiram ação e grandeza. Estilo magnético de quem constrói o futuro, desafia o status quo e recusa o básico.",
    "O SÁBIO REI": "Traz verdades atemporais sobre riqueza, prosperidade e como governar a própria vida com majestade e domínio emocional inabalável.",
    "A ESTRELA (O ÍMÃ)": "Foca em autoconfiança absurda, luz própria brilhante e atração magnética. Tem a certeza absoluta do próprio valor e convida os outros a brilharem também.",
    "O ESTRATEGISTA FRIO": "Focado em paciência tática, observação silenciosa e planejamento sem alarde. Fala sobre vencer sem precisar fazer barulho.",
    "O MESTRE ESTOICO": "Sereno e inabalável. Ensina imunidade emocional absoluta contra críticas, inveja ou julgamentos do mundo.",
    "O EXECUTIVO DE ELITE": "Comunicação cirúrgica focada em alta performance, gestão impecável de tempo e eliminação total de distrações."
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
        "curiosidade":    "CURIOSIDADE — Crie uma lacuna irresistível de informação. O leitor deve sentir que está prestes a descobrir algo que a elite sabe.",
        "medo":           "OUSADIA — Provoque a fome de arriscar alto. O leitor precisa sentir a urgência de viver algo épico.",
        "identidade":     "IDENTIDADE — Force o leitor a se perguntar 'Em qual grupo de alta performance estou?'. Provoque ambição.",
        "pertencimento":  "PERTENCIMENTO — Faça o leitor sentir a energia de uma tribo vencedora. A frase soa como um aliado inabalável.",
        "contradicao":    "CONTRADIÇÃO — Apresente uma verdade que contraria o conformismo. O leitor espera o senso comum e recebe pura visão.",
        "autoridade":     "AUTORIDADE — Abra com uma máxima incontestável. Domínio e certeza absolutos.",
        "esperanca":      "GRANDEZA — Fale com quem quer chegar no topo. A frase deve soar como um chamado à glória.",
        "escassez":       "ESCASSEZ — Gere urgência para o sucesso. O leitor deve sentir que a vida é curta demais para não ser incrível.",
        "narrativa":      "NARRATIVA — Abra uma cena magnética. A história começa e instiga curiosidade e poder.",
        "culpa":          "DESAFIO — Espelhe a estagnação do leitor sem ser clínico. Provoque-o a se levantar e agir com força.",
        "completar_ia":   "ABERTURA PARA COMPLETAR — Comece a frase com o prefixo exato sorteado e complete-a de forma curta, direta e cortante (mais 3 a 6 palavras) conectada ao tema do dia.",
        # Fallbacks
        "conflito":       "CONFLITO — Tome uma posição ousada e polarizadora. Provoque reacão magnética.",
        "afirmacao_que_choca": "AFIRMAÇÃO — Abra com uma visão grandiosa que quebre a crença limitante do leitor.",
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
        "REFLEXÃO — Focar na diferença entre viver de forma reativa e construir algo duradouro.",
        "INSPIRAÇÃO — Comunicar que a mudança de rumo é possível a qualquer momento.",
        "MUDANÇA DE PERSPECTIVA — Fazer o leitor questionar as velhas convicções (ex: o problema não é falta de tempo, é de foco).",
        "FILOSOFIA DA FELICIDADE — Uma máxima sobre como governar as próprias escolhas e buscar plenitude.",
        "ENSINO PRÁTICO — Uma regra de ouro ou princípio da genialidade para aplicar hoje.",
        "HISTÓRIA/RELATO — Narrar uma mudança interna, um bastidor de vitória ou um preço pago pelo sucesso.",
        "EXERCÍCIO DE PODER — Propor uma única ação simples que altera o estado do leitor imediatamente."
    ]
    
    FLUXOS_NARRATIVOS = [
        "CURIOSIDADE → CONTEXTO → EXEMPLO PRÁTICO → QUEBRA DE EXPECTATIVA → SOLUÇÃO → CTA",
        "REFLEXÃO → IDENTIFICAÇÃO (SITUAÇÃO CONCRETA) → EXPLICAÇÃO DO MECANISMO → INSIGHT CHOCANTE → AÇÃO → CTA",
        "CONCEITO FORTE → BASTIDORES / VERDADE OCULTA → CONFLITO INTERNO → A VIRADA → DIRETRIZ DE PODER → CTA",
        "MITO COMUM → A REALIDADE NUA E CRUA → O PREÇO DE MANTER O MITO → A NOVA PERSPECTIVA → COMO EXECUTAR → CTA"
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

    2. MANTER A PERSONA DE SABEDORIA PRÁTICA & AUTORIDADE (DNA DO CONQUISTADOR):
    NOME DA PERSONA: {nome_persona}
    DIRETRIZ DA PERSONA: {desc_persona}
    Você é a voz do @codigodasabedoria.8. Você NÃO é um poeta abstrato e NÃO é um coach de autoajuda vazio.
    ESSÊNCIA INEGOCIÁVEL: Fé profunda como âncora, foco inabalável, disciplina silenciosa, valores familiares, coragem para construir e sabedoria prática que gera ação hoje.
    PROIBIDO: Frases vagas, rebuscadas ou poéticas sem chão (ex: "o ritmo hipnótico do mundo tenta anestesiar sua grandeza", "sua alma clama por outro rumo"). Fale como quem vive o que diz — direto, íntimo e real.
    OBRIGATÓRIO: Toda sequência deve entregar um choque de clareza ou princípio aplicável que faça o leitor pensar: "Isso sou eu", "Preciso SALVAR isso" ou "Vou mandar isso pra alguém".
    EXTENSÃO DOS SLIDES: Use entre 5 e 10 palavras por slide. Frases cortantes, fáceis de ler em 1,5 segundo.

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
    1. PALAVRA-CHAVE OFICIAL ÚNICA DO PERFIL: Sempre que houver chamada para comentários/e-book/Direct, a palavra-chave é EXCLUSIVAMENTE 'SABEDORIA'. Use o padrão de micro-compromisso adaptado ao tema do post: "Se você curtiu, comenta 'SABEDORIA' — toda semana um novo e-book para [benefício conectado à mensagem, ex: blindar sua mente / seu crescimento / sua disciplina]." É TERMINANTEMENTE PROIBIDO inventar outras palavras como FOCO, MAPA, ROTINA, MENTE ou CONEXAO.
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
