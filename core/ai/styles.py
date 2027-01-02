import random

# ==========================================
# ESTILOS DE COPY (abordagem narrativa / tons)
# ==========================================
ESTILOS_COPY = [
    "Identificar e explicar: apresente uma situação real do cotidiano e mostre o mecanismo psicológico por trás dela.",
    "Quebrar um padrão: desfaça um mito comum nos relacionamentos e mostre a atitude prática que resolve.",
    "Passo a passo direto: ensine uma mudança simples de comportamento com exemplo real de como aplicar hoje.",
    "Causa e transformação: mostre como um pequeno ajuste na comunicação ou nos limites muda o clima da relação.",
]

# ==========================================
# GANCHOS ORGANIZADOS POR CATEGORIA (RELACIONAMENTOS: AMOR, FAMÍLIA, AMIZADES)
# Foco construtivo: identificar situações reais, explicar o porquê e ensinar como agir.
# ==========================================
GANCHOS_POR_CATEGORIA = {
    # 01. Compreensão / Psicologia dos Vínculos
    "curiosidade": [
        "Por que duas pessoas que se amam entram na mesma discussão toda semana.",
        "O que realmente faz alguém se sentir ouvido em uma conversa difícil.",
        "Por que certos conflitos em família se repetem mesmo quando há boa intenção.",
        "O detalhe na forma de falar que muda a reação do outro na hora.",
        "Por que confiar não é esperar perfeição, mas observar consistência.",
        "O que acontece na relação quando você troca acusação por clareza.",
    ],
    # 02. Quebra de Mito / Construção Saudável
    "negacao": [
        "Amar alguém não é adivinhar o que o outro sente — é aprender a perguntar.",
        "Colocar limite não é falta de afeto; é o que permite a relação continuar saudável.",
        "Evitar conversa difícil não protege o vínculo; só impede a solução.",
        "Não é falta de amor no casal — muitas vezes é falta de alinhamento.",
        "Amizade saudável não exige disponibilidade total, exige reciprocidade.",
        "Respeito em família se constrói com diálogo claro, não com silêncio forçado.",
    ],
    # 03. Alerta Construtivo / Prevenção de Desgaste
    "medo_urgencia": [
        "O hábito na comunicação que afasta casais sem que nenhum dos dois perceba.",
        "Por que responder no calor da raiva custa caro para qualquer vínculo.",
        "3 sinais de que uma amizade precisa de conversa franca e novos limites.",
        "Quando o silêncio vira distância, é hora de mudar a forma de conversar.",
        "O erro ao tentar agradar todo mundo na família que gera desgaste silencioso.",
        "Como diferenciar um conflito comum de um padrão que exige proteção.",
    ],
    # 04. Prática / Ferramentas Cotidianas
    "prova_social": [
        "A regra simples de escuta que reduz brigas dentro de casa.",
        "Como dizer não para alguém próximo mantendo firmeza e respeito.",
        "O jeito prático de falar o que incomoda sem colocar o outro na defesa.",
        "O hábito de 10 minutos que fortalece a conexão e a confiança do casal.",
        "Como reconstruir a confiança com atitudes pequenas e consistentes.",
    ],
    # 05. Pergunta Reflexiva Direta
    "pergunta_direta": [
        "Na última discussão, você falou para resolver o problema ou para provar seu ponto?",
        "Você tem expressado o que precisa com clareza ou esperado que adivinhem?",
        "Nas suas amizades, existe espaço para conversa honesta sem medo de atrito?",
        "Como você costuma reagir quando alguém próximo coloca um limite em você?",
        "Qual pequena atitude sua poderia melhorar o clima em casa ainda hoje?",
    ],
    # 06. Identificação / Situação Real + Direção
    "identificacao": [
        "Você quer resolver a situação, mas na hora da conversa trava ou se fecha.",
        "Às vezes você cuida de todos ao redor e esquece de comunicar o que precisa.",
        "Dói tentar conversar com boa intenção e sentir que o outro não entendeu.",
        "É possível amar sua família e ainda assim precisar de limites claros.",
    ],
    # 07. Passos Práticos / Guias Diretos
    "lista_passo": [
        "3 passos para ter uma conversa difícil sem transformar em briga.",
        "4 atitudes práticas que fortalecem a confiança no dia a dia.",
        "3 limites saudáveis que todo relacionamento precisa combinar cedo.",
        "3 hábitos simples para manter amizades leais e recíprocas.",
    ],
    # 08. Aberturas para a IA completar
    "completar_ia": [
        "Quando uma conversa começa a virar briga, o passo mais maduro é...",
        "Em um relacionamento saudável, discordar não significa falta de amor, mas...",
        "Para construir confiança em uma amizade, a atitude mais importante é...",
        "Quando você aprende a colocar limites com respeito em casa, percebe que...",
        "A maioria dos casais melhora a convivência no dia em que aprende a...",
        "Antes de tirar conclusões sobre o silêncio de alguém, vale observar se...",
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
# GANCHOS CONQUISTADOR — princípios diretos de maturidade e construção de vínculos
# ==========================================
LISTA_GANCHOS_CONQUISTADOR = [
    "Respeito dentro de casa se constrói com escuta e coerência diária.",
    "Maturidade emocional é responder com clareza em vez de reagir na raiva.",
    "Limites claros protegem o vínculo e evitam ressentimentos futuros.",
    "Confiança se reconstrói quando palavras e atitudes caminham juntas.",
    "Ouvir para compreender muda o rumo de qualquer conversa difícil.",
    "Reciprocidade é o sinal mais honesto de uma amizade saudável.",
    "Amor saudável cresce onde existe diálogo, respeito e segurança.",
    "Pedir o que você precisa com calma é melhor do que cobrar no silêncio.",
    "Educação emocional em casa começa pelo exemplo de quem lidera o diálogo.",
    "Saber dizer não com respeito fortalece todas as relações verdadeiras.",
    "Construa uma relação onde os dois possam descansar, não competir.",
    "Pequenas mudanças na forma de falar transformam a convivência diária.",
    "Falar a verdade com calma resolve o que o orgulho só adia.",
    "Relacionamento abusivo não se conserta com paciência — exige proteção e ajuda.",
    "Amizades duradouras nascem da lealdade, da presença e do respeito mútuo.",
]


# ==========================================
# ARQUITETURAS NARRATIVAS (5 formatos educativos rotativos)
# Baseados na jornada: Problema -> Compreensão -> Orientação -> Passo a passo -> Resultado esperado
# ==========================================
ARQUITETURAS_NARRATIVAS = [
    {
        "nome": "Jornada Completa de Resolução",
        "descricao": "Apresente uma situação real (Problema), explique a raiz psicológica do comportamento (Compreensão), ensine a atitude prática (Orientação + Passo a passo) e mostre a melhoria concreta no vínculo (Resultado esperado)."
    },
    {
        "nome": "Psicologia do Comportamento",
        "descricao": "Mostre por que reagimos assim em conflitos de casal, família ou amizade (defesa, medo, expectativa não dita), desfaça o mal-entendido e dê um passo prático para mudar a resposta hoje."
    },
    {
        "nome": "Guia Prático de Comunicação",
        "descricao": "Compare uma fala que gera atrito com uma fala clara e respeitosa. Mostre o passo a passo de como conduzir a conversa no cotidiano e o ganho real na convivência."
    },
    {
        "nome": "Construção de Limites Saudáveis",
        "descricao": "Identifique uma situação de invasão ou desgaste, explique por que ceder por culpa piora a relação, ensine como posicionar limites com firmeza e calma e mostre como isso fortalece o respeito."
    },
    {
        "nome": "Pequena Mudança, Grande Impacto",
        "descricao": "Pegue um hábito pequeno do dia a dia (escuta, presença, validação, pedido claro), explique seu efeito psicológico no outro e mostre como aplicá-lo imediatamente para transformar o clima da relação."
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

🧭 MISSÃO EDITORIAL DO CÓDIGO DA SABEDORIA:
- Não somos apenas uma página que aponta problemas. Somos um espaço educativo para compreender, desenvolver e construir relacionamentos melhores em 3 pilares:
  1. AMOR: comunicação, confiança, reciprocidade, intimidade, maturidade e resolução de conflitos.
  2. FAMÍLIA: convivência, educação emocional, respeito, diálogo e fortalecimento dos vínculos familiares.
  3. AMIZADES: lealdade, reciprocidade, limites, confiança e construção de relações saudáveis.

🪜 ESTRUTURA OBRIGATÓRIA DA MENSAGEM (adaptada ao tamanho de cada formato):
Problema -> Compreensão (psicologia/comportamento humano) -> Orientação (atitude prática) -> Passo a passo (como fazer no cotidiano) -> Resultado esperado.
- O leitor deve terminar cada publicação sabendo algo novo e tendo pelo menos uma atitude prática que possa colocar em ação hoje.

🎯 CAPAS E TÍTULOS DE IMPACTO (REGRA DA CAPA LIMPA):
- O gancho ou primeiro slide deve ser curto, direto e claro para parar o scroll, conectando com uma situação real de relacionamento.

💬 PALAVRA-CHAVE DE ENGAJAMENTO ÚNICA:
- Quando houver chamada para receber o guia semanal no Direct/e-mail, a palavra-chave é EXCLUSIVAMENTE 'SABEDORIA' (destacada em aspas simples). É PROIBIDO inventar outras palavras (como FOCO, MAPA, ROTINA, MENTE, CLAREZA ou CONEXAO) e PROIBIDO mencionar "Coletânea VIP" ou qualquer produto pago.

🛡️ DIRETRIZ ÉTICA E DE SEGURANÇA (INEGOCIÁVEL):
- Nunca incentive a permanência em relacionamentos abusivos; saiba diferenciar conflitos comuns de convivência de situações de abuso, violência ou desrespeito grave que exigem proteção, afastamento e ajuda especializada.
- Evite fórmulas mágicas, promessas milagrosas de transformação e generalizações sobre comportamento humano ("todo homem...", "toda mulher...", "sempre acontece...").

❌ PROIBIDO — NUNCA use estas frases de autoajuda vazia:
- "Acredite em você", "Você é capaz", "Nunca desista", "Foco e determinação"
- "Seja a melhor versão de si mesmo", "Saia da zona de conforto"
- "O sucesso é para quem corre atrás", "A vida é uma jornada"
- "Faça acontecer", "Você tem o poder", "Hoje é o dia"
- NUNCA use tom professoral, arrogante ou palavras artificiais de auto-promoção (ex: "Poucos sabem disso..."). Fale de igual para igual.
- PROIBIDO "filosofês" ou palavras rebuscadas que ninguém fala no dia a dia (ex: "arquitetura interna", "ruído público", "terreno invisível", "estagnação espiritual", "ritmo hipnótico", "estruturas opressivas"). Escreva simples e direto, como "A consistência bate o talento todos os dias".
- Você tem total liberdade para citar livros, filósofos, teorias e autores para dar peso de autoridade à mensagem.

✅ OBRIGATÓRIO — LINGUAGEM HUMANA E DIDÁTICA:
- Use linguagem direta, falada e respeitosa (português do Brasil).
- Sempre que apresentar um problema, ofereça compreensão psicológica e uma direção prática para solucioná-lo.
- Use exemplos concretos do cotidiano (uma conversa em casa, um pedido ao parceiro, um limite com amigo ou familiar).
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


