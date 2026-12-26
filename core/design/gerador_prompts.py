import random

# =====================================================================
# BIBLIOTECA DE ELEMENTOS CINEMATOGRÁFICOS (Baseada na sua sugestão)
# =====================================================================


CLIMAS = [
    "glowing neon reflections in rain", "dramatic cyberpunk night lights", "warm golden ambient illumination",
    "light mist with neon beam rays", "falling snow flakes with glowing city lights", "starry night sky over futuristic skyline"
]

ENQUADRAMENTOS = [
    "Close-up shot of", "Medium shot of", "Wide angle shot of", "Aerial view of",
    "Low angle view of", "High angle view of", "Macro shot of", "Silhouette shot of"
]

ESTILOS = [
    "cinematic photograph, high contrast, dark gold lighting", "candid cyberpunk photography",
    "shot on 35mm lens with vivid neon highlights", "natural skin texture with futuristic ambient glow",
    "dark luxury aesthetic with gold and cyan neon accents", "authentic night documentary style"
]

# =====================================================================
# MAPEAMENTO DE SÍMBOLOS POR TEMA
# =====================================================================
TEMAS_SIMBOLOS = {
    "casais": {
        "personagens": ["couple having an intimate deep conversation", "husband and wife holding hands", "couple sitting close together"],
        "objetos": ["two warm coffee cups on a wooden table", "warm table lamp casting soft golden light", "intertwined hands"],
        "cenarios": ["cozy dimly lit living room at night", "quiet evening cafe with warm bokeh lights", "rainy city street under warm streetlamps"]
    },
    "familia": {
        "personagens": ["family gathered talking around a table", "parents and children sharing a warm moment", "relatives having an honest conversation"],
        "objetos": ["warm dinner table with soft candlelight", "open family photo album", "warm glowing lamp"],
        "cenarios": ["warm cozy home dining room at night", "intimate living room with golden evening light", "quiet porch at dusk"]
    },
    "amigos": {
        "personagens": ["two close friends talking seriously", "two friends walking side by side at dusk", "friends sharing an honest laugh"],
        "objetos": ["two coffee mugs at an evening table", "warm ambient cafe lantern", "open notebook between two chairs"],
        "cenarios": ["quiet evening coffee shop with warm amber lights", "calm city park bench at dusk", "urban street with warm golden evening lights"]
    },
    "comunicacao": {
        "personagens": ["two people looking eye to eye while talking", "couple listening attentively to each other", "two people resolving a disagreement calmly"],
        "objetos": ["two chairs facing each other in warm light", "warm amber glass", "soft evening window light"],
        "cenarios": ["intimate quiet lounge at night", "rainy window living room with warm lamp", "calm evening terrace"]
    },
    "leitura_sinais": {
        "personagens": ["thoughtful person observing body language across a table", "two people in subtle emotional tension", "person noticing small details in a conversation"],
        "objetos": ["warm coffee cup in foreground", "soft shadows on a wooden table", "reflections on evening glass"],
        "cenarios": ["moody evening cafe with warm golden shadows", "quiet lounge at night", "dimly lit restaurant corner"]
    },
    "limites": {
        "personagens": ["calm assertive person setting a respectful boundary", "two people having a firm honest talk", "person protecting their home peace"],
        "objetos": ["closed wooden door with warm interior light", "warm desk lamp", "calm evening cup of tea"],
        "cenarios": ["quiet home entryway at dusk", "warm minimalist living room at night", "calm evening balcony"]
    },
}

def gerar_prompt_cinematografico(tema: str) -> str:
    """
    Gera um prompt de imagem em inglês combinando proceduralmente enquadramento,
    personagem, cenário, objeto, clima e estilo visual baseados no tema.
    """
    tema = tema.lower()
    
    # Fallback se o tema não estiver mapeado
    if tema not in TEMAS_SIMBOLOS:
        tema = "casais"
        
    simbolos = TEMAS_SIMBOLOS[tema]
    
    # Sorteio dos elementos correspondentes ao tema
    personagem = random.choice(simbolos["personagens"])
    objeto = random.choice(simbolos["objetos"])
    cenario = random.choice(simbolos["cenarios"])
    
    # Sorteio dos elementos gerais para mistura
    enquadramento = random.choice(ENQUADRAMENTOS)
    clima = random.choice(CLIMAS)
    
    # Sorteia 2 a 3 estilos para riqueza de detalhes
    estilos_escolhidos = random.sample(ESTILOS, k=random.randint(2, 3))
    estilo_str = ", ".join(estilos_escolhidos)
    
    # Ajuste de pré-posição para o enquadramento fluir melhor em inglês
    art_pers = "an" if personagem[0] in "aeiou" else "a"
    art_obj = "an" if objeto[0] in "aeiou" else "a"
    
    prompt = (
        f"An authentic realistic photograph, {enquadramento} {art_pers} {personagem} interacting with {art_obj} {objeto}, "
        f"inside {cenario}, {clima}, {estilo_str}. Real life, photojournalism, realistic skin texture. Avoid digital art, 3d render, painting, CGI, illustration, cartoon, drawing, vector, anime, artwork."
    )
    
    return prompt

if __name__ == "__main__":
    # Teste rápido de geração
    for t in TEMAS_SIMBOLOS.keys():
        print(f"[{t.upper()}]: {gerar_prompt_cinematografico(t)}\n")
