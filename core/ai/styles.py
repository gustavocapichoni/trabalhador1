import random

# ==========================================
# ESTILOS DE COPY (abordagem narrativa / tons)
# ==========================================
ESTILOS_COPY = [
    "Fazer uma pergunta: crie curiosidade abrindo uma lacuna na mente do leitor (ex: 'Você acredita que controla sua própria mente?')",
    "Criar um conflito interno: exponha uma contradição de comportamento cotidiana (ex: 'Você quer mudar de vida, mas repete os mesmos hábitos.')",
    "Quebrar uma crença: vá contra o senso comum imediatamente (ex: 'O maior erro é achar que falta tempo.')",
    "Prometer revelar algo: instigue o leitor com um segredo ou mecânica oculta (ex: 'Existe uma mentira silenciosa que está destruindo sua paz.')",
]

# ==========================================
# GANCHOS ORGANIZADOS POR CATEGORIA (GUIA 50 GANCHOS VIRAIS 2026 + CLÁSSICOS)
# Frases autorais, no singular direto, de alta retenção e impacto emocional.
# ==========================================
GANCHOS_POR_CATEGORIA = {
    # 01. Leitura de Sinais / Curiosidade Relacional
    "curiosidade": [
        "O sinal silencioso de que alguém perdeu o respeito por você.",
        "Por que certas amizades somem quando você começa a crescer.",
        "O que uma pessoa revela nos primeiros 5 minutos de conversa.",
        "Existe um detalhe que mostra quem realmente está do seu lado.",
        "Por que quem você mais ama às vezes não se sente amado.",
        "O que acontece dentro de casa quando você para de reagir na raiva.",
    ],
    # 02. Quebra de Padrão / Limites
    "negacao": [
        "Amar alguém não significa aceitar tudo em silêncio.",
        "Parar de agradar todo mundo é o único jeito de ser respeitado.",
        "Não é falta de amor no casal — é erro de linguagem.",
        "Nem todo mundo que senta à sua mesa torce pela sua paz.",
        "Evitar conversa difícil não preserva a relação; só adia o desgaste.",
        "Família não é desculpa para invadir seus limites.",
    ],
    # 03. Alerta / Desgaste Silencioso
    "medo_urgencia": [
        "Esse hábito pequeno está esfriando seu relacionamento todo dia.",
        "Se você precisa implorar por atenção, já passou da hora de parar.",
        "3 sinais de que você está carregando uma amizade sozinho.",
        "O erro na comunicação que transforma qualquer conversa em briga.",
        "Quando o silêncio vira punição, o vínculo começa a morrer.",
        "O preço de engolir tudo para manter uma falsa paz em casa.",
    ],
    # 04. Prática / Autoridade em Relacionamentos
    "prova_social": [
        "A regra simples que mudou o clima dentro da minha casa.",
        "Como dizer não para alguém próximo sem gerar guerra.",
        "O jeito certo de falar o que incomoda sem atacar o outro.",
        "Como filtrar quem merece acesso à sua vida e à sua família.",
        "O hábito de 10 minutos que evita o distanciamento do casal.",
    ],
    # 05. Pergunta Direta
    "pergunta_direta": [
        "Você confia nas pessoas que chama de amigos quando não está por perto?",
        "Sua família conhece você de verdade ou só a sua versão ocupada?",
        "No seu relacionamento, vocês conversam para resolver ou para vencer a briga?",
        "Quem esteve ao seu lado quando você não tinha nada para oferecer?",
        "Até quando você vai aceitar migalhas de atenção por medo de ficar só?",
    ],
    # 06. Identificação / Espelhamento
    "identificacao": [
        "Você cuida de todo mundo, mas ninguém pergunta como você está.",
        "Dói perceber que uma amizade antiga só existe quando você procura.",
        "A solidão mais pesada é estar acompanhado e não se sentir ouvido.",
        "Você evita falar o que sente só para não começar outra discussão.",
    ],
    # 07. Passos Práticos / Listas
    "lista_passo": [
        "3 sinais claros de respeito genuíno em qualquer relacionamento.",
        "4 frases que desarmam uma briga antes dela sair do controle.",
        "3 limites saudáveis que todo casal precisa combinar cedo.",
        "3 filtros simples para saber quem merece sua confiança.",
    ],
    # 08. Aberturas para a IA completar
    "completar_ia": [
        "Se você precisa pisar em ovos perto de alguém, perceba que...",
        "Numa discussão de casal, o erro não é discordar — é...",
        "Amizade verdadeira não se mede na festa, se mede quando...",
        "Quando você começa a colocar limites na família, descobre que...",
        "A maioria dos casais não termina por falta de amor, mas porque...",
        "Antes de confiar um segredo a alguém, observe como essa pessoa...",
    ],
}

def eh_gancho_completar(gancho):
    """Retorna True se o gancho for uma abertura para a IA completar."""
    return gancho in GANCHOS_POR_CATEGORIA.get("completar_ia", [])

# ─────────────────────────────────────────────────────────────────────
# LISTA SEQUENCIAL MESTRA — todos os ganchos na ordem de cadastro.
# ─────────────────────────────────────────────────────────────────────
LISTA_GANCHOS_SEQUENCIAL = [
    gancho for categoria in GANCHOS_POR_CATEGORIA.values() for gancho in categoria
]


# ==========================================
# GANCHOS CONQUISTADOR — ganchos diretos de altíssimo impacto visual e emocional
# ==========================================
LISTA_GANCHOS_CONQUISTADOR = [
    "Nunca se esqueça de quem esteve lá nos seus piores dias.",
    "Respeito dentro de casa vale mais do que aplauso na rua.",
    "Não prolongue ciclos falidos por causa de boas memórias passadas.",
    "A resposta mais elegante para quem te desrespeita é o limite firme.",
    "Se você não é prioridade na relação, pare de se tratar como opção.",
    "Honre a sua palavra e cuide de quem caminha ao seu lado no silêncio.",
    "Proteja seu lar e sua família de conversas e pessoas tóxicas.",
    "A maturidade chega quando você aprende a ouvir sem atacar.",
    "Quem te respeita na sua ausência é quem merece ficar na sua mesa.",
    "Limites claros não afastam quem te ama — só filtram quem te usava.",
    "Construa uma relação onde os dois possam descansar, não competir.",
    "Não confunda paciência com aceitar desrespeito repetido.",
    "Falar a verdade com calma vale mais do que mil discursos na raiva.",
    "Valorize quem permanece presente quando você não tem nada a oferecer.",
    "O tempo revela quem é leal de verdade e quem só estava por conveniência.",
]


# ==========================================
# ARQUITETURAS NARRATIVAS (6 formatos rotativos)
# Garante que o fluxo de entrega da mensagem mude a cada postagem,
# quebrando a mesmice do clássico "Problema-Solução".
# ==========================================
ARQUITETURAS_NARRATIVAS = [
    {
        "nome": "Visão de Grandeza",
        "descricao": "Identifique uma ambição ardente do leitor logo após o gancho, eleve o estado de espírito (mostre o topo) e então entregue o princípio prático para chegar lá."
    },
    {
        "nome": "O Ponto de Virada",
        "descricao": "Fale como se estivesse compartilhando o momento exato em que a sua vida mudou ('O dia em que a chave virou para mim...'). Use a primeira pessoa do plural ('nós') para criar aliança de poder com o ouvinte."
    },
    {
        "nome": "Pergunta & Investigação Magnética",
        "descricao": "Faça uma série de perguntas e vá guiando o leitor passo a passo para desmascarar as próprias desculpas, revelando que ele já tem o poder que procura."
    },
    {
        "nome": "Verdade Direta",
        "descricao": "Frases curtas e sem rodeios sobre disciplina, consistência e escolhas reais do dia a dia. Nada de metáforas complicadas."
    },
    {
        "nome": "Confronto de Autoridade",
        "descricao": "Abordagem crua, direta e magnética. Quebre a ilusão da mediocridade e chame o leitor para assumir o controle absoluto da própria vida agora mesmo, com energia de líder."
    },
    {
        "nome": "A Cena do Triunfo",
        "descricao": "Crie uma cena curta INÉDITA com um personagem sem nome em um cenário de sucesso (NÃO copie o exemplo antigo das 23h). Narre o momento da vitória silenciosa e deixe que a lição prática surja da atitude dele."
    }
]


# ─────────────────────────────────────────────────────────────────────
# FUNÇÕES DE CICLO SEQUENCIAL
# ─────────────────────────────────────────────────────────────────────

def proximo_gancho(indice_atual=0):
    """Retorna o próximo gancho da sequência linear, reiniciando após o último.

    Returns:
        gancho (str): Texto do gancho a ser usado.
        novo_indice (int): Próximo índice a ser salvo no estado.
        categoria_gancho (str): Categoria do gancho (usada para orientar a IA).
    """
    indice_atual = indice_atual % len(LISTA_GANCHOS_SEQUENCIAL)
    gancho = LISTA_GANCHOS_SEQUENCIAL[indice_atual]
    novo_indice = (indice_atual + 1) % len(LISTA_GANCHOS_SEQUENCIAL)

    # Identifica a categoria para orientar a IA sobre o formato correto
    categoria_gancho = "afirmacao_que_choca"  # fallback
    for cat, ganchos in GANCHOS_POR_CATEGORIA.items():
        if gancho in ganchos:
            categoria_gancho = cat
            break

    return gancho, novo_indice, categoria_gancho


def proximo_gancho_conquistador(indice_atual=0):
    """Retorna o próximo gancho conquistador na sequência linear.

    Returns:
        gancho (str): Texto do gancho conquistador.
        novo_indice (int): Próximo índice a ser salvo no estado.
    """
    indice_atual = indice_atual % len(LISTA_GANCHOS_CONQUISTADOR)
    gancho = LISTA_GANCHOS_CONQUISTADOR[indice_atual]
    novo_indice = (indice_atual + 1) % len(LISTA_GANCHOS_CONQUISTADOR)
    return gancho, novo_indice


def proxima_arquitetura(indice_atual=0):
    """Retorna a próxima arquitetura narrativa da sequência linear, reiniciando após a última."""
    indice_atual = indice_atual % len(ARQUITETURAS_NARRATIVAS)
    arquitetura = ARQUITETURAS_NARRATIVAS[indice_atual]
    novo_indice = (indice_atual + 1) % len(ARQUITETURAS_NARRATIVAS)
    return arquitetura, novo_indice


# ==========================================
# REGRAS DE COPY (compartilhadas por todos os prompts)
# ==========================================
REGRAS_COPY_BASE = """
REGRAS ABSOLUTAS DE COPY (violá-las é inaceitável):

🎯 CAPAS E TÍTULOS DE IMPACTO (REGRA DA CAPA LIMPA):
- A frase da capa ou primeiro slide DEVE ter no MÁXIMO 5 PALAVRAS. Proibido colocar parágrafos ou frases longas cobrindo a tela do vídeo. Use um gancho curto, provocador e cortante.

🔥 DORES REAIS E CONCRETAS (CHEGA DE ABSTRAÇÃO):
- Proibido usar frases poéticas abstratas e vazias que não dizem nada ao leitor. Foque em conflitos e dores reais da rotina: dinheiro, procrastinação, falta de foco, ansiedade com o futuro, decisões difíceis, acordar sem propósito.

💬 PALAVRA-CHAVE DE ENGAJAMENTO ÚNICA:
- Para posts de atração, conversão e entrega de e-books/materiais, a palavra-chave é EXCLUSIVAMENTE 'SABEDORIA' (destacada em aspas simples). É PROIBIDO inventar ou usar qualquer outra palavra (como FOCO, MAPA, ROTINA, MENTE, CLAREZA ou CONEXAO).

❌ PROIBIDO — NUNCA use estas frases de autoajuda vazia:
- "Acredite em você", "Você é capaz", "Nunca desista", "Foco e determinação"
- "Seja a melhor versão de si mesmo", "Saia da zona de conforto"
- "O sucesso é para quem corre atrás", "A vida é uma jornada"
- "Faça acontecer", "Você tem o poder", "Hoje é o dia"
- NUNCA use tom professoral, arrogante ou palavras artificiais de auto-promoção (ex: "Poucos sabem disso..."). Fale de igual para igual.
- PROIBIDO "filosofês" ou palavras rebuscadas que ninguém fala no dia a dia (ex: "arquitetura interna", "ruído público", "terreno invisível", "estagnação espiritual", "ritmo hipnótico", "estruturas opressivas"). Escreva simples e direto, como "A consistência bate o talento todos os dias".
- Você tem total liberdade para citar livros, filósofos, teorias e autores para dar peso de autoridade à mensagem.

✅ OBRIGATÓRIO — o tom cirúrgico e atraente:
- O primeiro slide deve ser um gancho cliffhanger curto e cortante. Ele DEVE quebrar o padrão e parar o scroll.
- Use linguagem direta, falada e visceral (coloquial do Brasil).
- Use sentenças curtas e parágrafos de uma linha. Textos longos matam a retenção.

🧠 PERCEPÇÃO DE VALOR (DO INÍCIO AO FIM DA MENSAGEM):
Todo conteúdo deve fazer o leitor sentir que acabou de receber um insight difícil de encontrar.
- Evite frases motivacionais genéricas, conselhos óbvios, listas superficiais e clichês.
- Prefira: revelar o mecanismo psicológico por trás do comportamento, explicar o motivo invisível que gera o problema, apresentar uma mudança de perspectiva que aumente a clareza do leitor, entregar um princípio aplicável imediatamente.

🛡️ AUTORIDADE MORAL:
Nunca tente convencer o leitor de que você tem autoridade. Faça com que ele conclua isso sozinho pela qualidade da explicação:
- Explique causas antes de soluções.
- Revele mecanismos antes de recomendações.
- Mostre princípios antes de técnicas.

🎯 O CONCEITO CENTRAL (Filtro de Qualidade):
Toda postagem gerada deve aumentar ativamente uma destas três percepções no leitor:
1. "Nunca tinha pensado por esse ângulo."
2. "Agora entendi por que isso acontece."
3. "Isso vale muito mais do que o tempo que levei para consumir."
Se nenhuma dessas sensações estiver presente do início ao fim, a postagem está superficial e deve ser reescrita.
"""


def sortear_estilo(historico_estilos=None):
    if historico_estilos is None:
        historico_estilos = []
    opcoes = [e for e in ESTILOS_COPY if e not in historico_estilos]
    if not opcoes:
        opcoes = ESTILOS_COPY
    return random.choice(opcoes)



# ==========================================
# CTAs ORGANIZADOS POR CATEGORIA (52 itens)
# Referências de tom e intenção — a IA adapta ao contexto de cada post.
# Estruturas variadas: pergunta, observação, desafio, convite, consequência.
# O CTA deve nascer como extensão natural do conteúdo — nunca como comando seco.
# ==========================================
CTAS_POR_CATEGORIA = {
    "seguir": [
        "Se você reconheceu esse padrão em você, cada post aqui vai aprofundar o que você acabou de entender.",
        "O raciocínio continua — e o próximo post vai mais fundo. Quem acompanha desde o início vê os padrões se conectando.",
        "Isso não é conteúdo isolado. É uma construção diária. Cada post aprofunda o anterior.",
        "Aqui a gente vai mais fundo do que o óbvio — todos os dias. Fique por aqui se quer continuar nesse nível.",
        "Você reconheceu esse padrão. O próximo vai te surpreender mais.",
        "Poucos lugares na internet falam sobre isso com essa profundidade. Esse é um deles.",
        "Se isso abriu uma pergunta que você não consegue parar de pensar, ela será respondida nos próximos posts.",
        "O que você viu aqui é apenas a entrada. Acompanhe para não perder o que vem depois.",
        "Mente que para de questionar para de crescer. Esse perfil é pra quem não para.",
        "Cada post aqui é um tijolo numa construção maior. Quem acompanha desde o início enxerga a obra completa.",
        "Se você quer entender o comportamento humano no nível que poucos chegam, está no lugar certo.",
        "Esse tipo de conteúdo não aparece no feed de quem não procura. Fique por aqui — vale.",
        "Esses padrões mudam a forma como você lê as situações. E isso não tem volta."
    ],
    "comentario": [
        "Você concorda ou discorda disso? Comenta aqui.",
        "Sim ou não: você já passou por isso?",
        "De 0 a 10, o quanto isso te define hoje?",
        "Qual você escolhe: conforto agora ou resultado depois?",
        "Se pudesse resumir isso em 1 palavra, qual seria?",
        "Já viveu isso na pele? Responde com 'SIM' ou 'NÃO'.",
        "Isso faz sentido pra você ou é exagero? Opina aí.",
        "Em qual fase você está hoje: começando (1) ou recomeçando (2)?",
        "Qual parte bateu mais forte: a 1ª ou a última?",
        "Você já aplica isso ou ainda trava nessa parte?",
        "Fala a verdade: você já caiu nessa armadilha? Sim ou não?",
        "1 (faço todo dia) ou 2 (ainda tô lutando com isso)?",
        "Qual é a 1 coisa que você precisa cortar hoje pra avançar?"
    ],
    "compartilhamento": [
        "Você já pensou numa pessoa específica enquanto lia isso. Manda pra ela.",
        "Tem alguém na sua vida que está no meio desse ciclo agora — e que precisa ver isso.",
        "A mensagem certa no momento certo muda uma decisão. Envia para quem precisa dessa mudança.",
        "Esse tipo de conversa precisa acontecer mais. Compartilha com alguém com quem você quer ter ela.",
        "Conhecimento parado em você não multiplica. Espalha.",
        "Quem você conhece que responderia diferente a essa pergunta? Manda pra ela e descobre.",
        "Às vezes a pessoa que está do seu lado não sabe que está nesse padrão. Compartilha silenciosamente.",
        "Se isso foi útil pra você, provavelmente vai ser útil pra alguém do seu círculo também.",
        "Pensa no seu grupo de pessoas mais próximas — quantas precisavam ouvir exatamente isso hoje?",
        "Tem conteúdo que é bom guardar pra si. Esse não é um deles — é melhor dividir.",
        "A diferença entre quem cresce e quem estagna muitas vezes é o conteúdo que eles consomem. Compartilha.",
        "Se você faz parte de um grupo, leva esse raciocínio pra ele. Vale uma conversa.",
        "Você vai querer que a pessoa certa veja isso. Manda agora enquanto ainda está fresco."
    ],
    "salvamento": [
        "Guarda isso. Você vai lembrar desse post num momento específico da sua vida.",
        "Tem conteúdo que faz sentido na primeira leitura. Esse vai fazer mais sentido na segunda — quando você estiver no meio de uma decisão.",
        "Essa ideia cresce com o tempo. Salva e volta aqui em 30 dias.",
        "Você não vai querer buscar isso de novo quando precisar. Salva agora.",
        "Na primeira vez você entende. Na segunda você aplica. Na terceira, você ensina alguém.",
        "Esse princípio não é pra usar só hoje. Guarda para quando o momento chegar.",
        "Salva antes de esquecer. O feed engole tudo — menos o que você decidiu manter.",
        "Esse checklist mental vai ser útil na próxima vez que você enfrentar essa situação.",
        "Quando a mente estiver agitada, você vai querer ter isso à mão. Salva.",
        "Informação que não é revisitada vira ruído. Salva e revisa quando precisar.",
        "Essa é uma daquelas reflexões que amadurecem. Salva para ler de novo depois.",
        "O que parece óbvio hoje pode ser exatamente o que você precisa ouvir amanhã. Guarda.",
        "Salva e compartilha depois — quando você tiver vivido isso e quiser mostrar que entendeu."
    ]
}

# ─────────────────────────────────────────────────────────────────────
# LISTA INTERCALADA DE CTAs — Garante que o objetivo de engajamento
# (seguir, comentar, compartilhar, salvar) mude a cada postagem de forma
# alternada e balanceada, passando por cada uma das 52 referências.
# ─────────────────────────────────────────────────────────────────────
LISTA_CTAS_SEQUENCIAL = []
for i in range(13):
    LISTA_CTAS_SEQUENCIAL.append(("seguir", CTAS_POR_CATEGORIA["seguir"][i]))
    LISTA_CTAS_SEQUENCIAL.append(("comentario", CTAS_POR_CATEGORIA["comentario"][i]))
    LISTA_CTAS_SEQUENCIAL.append(("compartilhamento", CTAS_POR_CATEGORIA["compartilhamento"][i]))
    LISTA_CTAS_SEQUENCIAL.append(("salvamento", CTAS_POR_CATEGORIA["salvamento"][i]))

def proximo_cta(indice_atual=0):
    """Retorna o próximo CTA da sequência intercalada, reiniciando após o último.

    Returns:
        categoria (str): O objetivo do CTA (seguir, comentario, compartilhamento, salvamento)
        referencia (str): Frase base a ser adaptada pela IA.
        novo_indice (int): Próximo índice para salvar no estado.
    """
    indice_atual = indice_atual % len(LISTA_CTAS_SEQUENCIAL)
    categoria, referencia = LISTA_CTAS_SEQUENCIAL[indice_atual]
    novo_indice = (indice_atual + 1) % len(LISTA_CTAS_SEQUENCIAL)
    return categoria, referencia, novo_indice


# =====================================================================
# CAIXA DE SENTIMENTOS (15 emoções)
# Mapeia cada sentimento para diretrizes de copy, termos de busca de imagem,
# e subpasta de áudio para criar sinestesia pura de alta classe.
# =====================================================================
SENTIMENTOS_CONFIG = {
    # ── Família 1: Desejo & Aspiração (Inspirador, nobre, alta classe)
    "poder": {
        "tom": "Transmita autoridade incansável, magnetismo e domínio. Use frases firmes. Fale de auto-maestria e de viver no topo.",
        "busca_imagem": ["exclusive luxury gala evening event elegant man in suit 4k", "determined male leader walking night city lights power cinematic", "luxury sports car driving night city golden lighting", "confident leader standing modern skyscraper penthouse balcony city night view"],
        "pasta_audio": "desejo_poder"
    },
    "luxuria": {
        "tom": "Desperte o desejo pelo extraordinário, pelo acesso restrito e pela vida que a maioria apenas sonha em ter.",
        "busca_imagem": ["luxury lifestyle elegant person night city lights golden bokeh", "high end luxury gala event chic woman in dress 35mm", "exclusive penthouse balcony city night view 4k", "exclusive VIP luxury event warm lighting cinematic"],
        "pasta_audio": "desejo_poder"
    },
    "sensualidade": {
        "tom": "Trabalhe com o magnetismo do mistério, da autoconfiança inabalável e da atração fatal que a clareza gera.",
        "busca_imagem": ["charismatic leader speaking on stage golden lights 35mm", "confident elegant person smiling bright city lights night", "magnetic portrait warm evening lighting cinematic", "stylish couple walking city night golden lighting architecture"],
        "pasta_audio": "desejo_poder"
    },
    "prazer": {
        "tom": "Conecte com a satisfação genuína da vitória, o êxtase de viver nos seus próprios termos. Celebração nobre.",
        "busca_imagem": ["stylish couple celebrating victory luxury penthouse night 35mm", "person celebrating victory looking at epic sunrise mountain", "exclusive group of friends laughing luxury rooftop night", "triumph celebration golden lights cinematic"],
        "pasta_audio": "desejo_poder"
    },
    "plenitude": {
        "tom": "Foque na sensação de governo absoluto sobre a própria vida. O alívio poderoso de saber exatamente quem você é.",
        "busca_imagem": ["majestic sunrise over ocean person looking far 35mm", "peaceful but powerful stance grand canyon morning light", "serene leader looking over bright city skyline", "calm confidence person bright morning sunlight cinematic"],
        "pasta_audio": "conexao_lealdade"
    },

    # ── Família 2: Tensão & Ação (Foco, despertar, virada de jogo)
    "escassez": {
        "tom": "Gere senso de urgência para a grandeza. O tempo não está acabando para sofrer, está passando enquanto o topo te espera.",
        "busca_imagem": ["luxury car driving night city golden lights cinematic", "stylish person walking fast city lights evening 35mm", "dynamic movement illuminated modern city architecture", "urgent action fast pace city life golden blur"],
        "pasta_audio": "tensao_acao"
    },
    "raiva": {
        "tom": "Manifeste uma indignação eletrizante contra a mediocridade. Uma energia de revolta que impulsiona para a ação extrema.",
        "busca_imagem": ["determined leader walking fast night city lights 35mm", "focused person looking at city skyline intense lighting", "powerful dynamic stance modern architecture bright lights cinematic", "fierce determined look person walking evening city"],
        "pasta_audio": "tensao_acao"
    },
    "ousadia": {
        "tom": "Toque no perigo de viver uma vida morna e esquecível. Provoque a coragem e a fome de arriscar alto.",
        "busca_imagem": ["person standing edge of cliff looking at sunrise cinematic", "confident leader standing modern skyscraper penthouse balcony 35mm", "daring person walking golden hour city skyline", "fearless leader looking at city night lights"],
        "pasta_audio": "tensao_acao"
    },
    "desafio": {
        "tom": "Faça perguntas provocadoras de alto nível. Desafie o leitor a subir o próprio sarrafo e parar de aceitar o básico.",
        "busca_imagem": ["elegant man in suit staring direct camera cinematic lighting 35mm", "confident smile looking directly at camera golden light", "challenging confident posture city skyline background", "leader standing tall modern architecture cinematic"],
        "pasta_audio": "tensao_acao"
    },
    "curiosidade": {
        "tom": "Abra loops mentais com o 'segredo dos que chegam lá'. O magnetismo do que a elite sabe e a massa ignora.",
        "busca_imagem": ["exclusive luxury event doorway glowing golden light 35mm", "mystery silhouette walking night city golden lights", "illuminated book glowing magical light knowledge", "discover hidden luxury architecture glowing golden light cinematic"],
        "pasta_audio": "tensao_acao"
    },

    # ── Família 3: Conexão & Lealdade (Elegância, valores e autoridade)
    "amor": {
        "tom": "Aborde a força imbatível de quem constrói algo para quem ama. A paixão que levanta impérios.",
        "busca_imagem": ["stylish couple walking city night golden lighting 35mm", "joyful family walking golden hour beach cinematic", "warm powerful embrace golden hour sunlight", "loyal team celebrating luxury penthouse lights"],
        "pasta_audio": "conexao_lealdade"
    },
    "carinho": {
        "tom": "Fale com o magnetismo de um líder que cuida da sua tribo. Uma voz forte, mas que eleva quem está perto.",
        "busca_imagem": ["leader shaking hands elegant event 35mm", "mentor talking with student bright stage", "warm genuine smile connection bright sunlight", "loyal team walking together city night cinematic"],
        "pasta_audio": "conexao_lealdade"
    },
    "afeto": {
        "tom": "Celebre a irmandade de quem corre pelo mesmo objetivo. A energia de um time imbatível.",
        "busca_imagem": ["elegant team huddle modern architecture 35mm", "friends laughing sunset rooftop luxury event", "people celebrating around golden hour sunset", "loyal crew walking together confident slow motion"],
        "pasta_audio": "conexao_lealdade"
    },
    "alegria": {
        "tom": "Celebre vitórias de forma nobre e eufórica. A felicidade extrema de viver no pico de performance.",
        "busca_imagem": ["exclusive luxury party celebrating golden lights 35mm", "champagne pop celebration luxury yacht sunny day", "radiant laughter group of winners penthouse lights", "pure joy celebrating elegant event cinematic"],
        "pasta_audio": "conexao_lealdade"
    },
    "esperanca": {
        "tom": "Mostre que a glória é inevitável para quem não para. Uma visão épica e grandiosa do futuro.",
        "busca_imagem": ["epic sunrise over futuristic city bright golden light 35mm", "person looking at mountain peak sun shining", "triumphant leader on stage golden lights", "soaring eagle flying into bright sun cinematic"],
        "pasta_audio": "conexao_lealdade"
    }
}


